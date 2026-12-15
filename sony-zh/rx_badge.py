"""Restore the ordinary iT32 receiver badge's compressed glyph reader."""

import argparse
import hashlib
import struct
from pathlib import Path

PARENT = 'b2d6d4ce458b66235119a8c1ac08d5f8878845fa6efd726bdb1e1cd11b62595e'
RESULT = '35bc20d8e90e7cd7b8229e4d23b106301115bace7f6c6875c7160e8daa42577c'
BASE, SEAL = 0x0800C000, 0xE1000
FONT, BADGE, DIGITS = 0x0807867C, 0x0809EF18, 0x0809EEFC
OFFSET = BADGE + 4 - BASE


def fix(data):
    if len(data) != 0xE1028 or hashlib.sha256(data).hexdigest() != PARENT:
        raise ValueError('Expected the ordinary iT32 V1.18 AuxGuard image')
    if data[SEAL:SEAL + 16] != hashlib.md5(data[:SEAL]).digest():
        raise ValueError('Invalid input checksum')

    def face(addr):
        return struct.unpack_from('<7I', data, addr - BASE)

    # The receiver face shares the compressed letter table with FONT. Keep
    # the receiver-only digit fallback, metrics and glyph indices in place.
    font, badge, digits = map(face, (FONT, BADGE, DIGITS))
    if (struct.unpack_from('<I', data, 0x49FD4)[0] != BADGE
            or badge[0] != font[0] or badge[2:5] != font[2:5]
            or badge[4:6] != (0x08078664, DIGITS) or badge[1] != 0x08047999
            or digits[1] != font[1] or font[1] != 0x08086A85):
        raise ValueError('Unexpected receiver font layout')
    image = bytearray(data)
    struct.pack_into('<I', image, OFFSET, font[1])
    image[SEAL:SEAL + 16] = hashlib.md5(image[:SEAL]).digest()
    if (image[:OFFSET] != data[:OFFSET] or image[OFFSET + 4:SEAL] != data[OFFSET + 4:SEAL]
            or image[SEAL + 16:] != data[SEAL + 16:] or hashlib.sha256(image).hexdigest() != RESULT):
        raise ValueError('Unexpected bytes in the output image')
    return bytes(image)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error('Choose a separate output file')
    image = fix(args.source.read_bytes())
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open('xb') as f:
        f.write(image)
    print(RESULT, args.output)


if __name__ == '__main__':
    main()
