"""Generate the packed 30/36 px V100 captions from Noto Sans SC (OFL)."""

from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import sys

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "V100/source/multi-layout02")
)
from packfont import optimal

packed = bytearray()
offset = []


def captions(chars, size):
    face = ImageFont.truetype(sys.argv[1], size - 1)
    face.set_variation_by_axes([750])
    for ch in chars:
        pic = Image.new("L", (size, size))
        d = ImageDraw.Draw(pic)
        x, y, X, Y = d.textbbox((0, 0), ch, font=face)
        d.text(((size - X - x) // 2, (size - Y - y) // 2), ch, font=face, fill=255)
        p = pic.tobytes()
        raw = bytes(
            sum(((p[i + j] + 42) // 85) << (6 - 2 * j) for j in range(4))
            for i in range(0, len(p), 4)
        )
        offset.append(len(packed))
        packed.extend(optimal(raw))


captions("频闪联调返回功率次数焦距", 30)
# Reserve the existing ALL and AUTO indices.
offset.extend([0] * 14)
for word, w, h in [("ALL", 72, 28), ("AUTO", 104, 30)]:
    face = ImageFont.truetype(sys.argv[1], 44)
    face.set_variation_by_axes([900 if word == "AUTO" else 750])
    assert w * h % 8 == 0 and w * h // 8 <= 404
    pic = Image.new("L", (200, 72))
    ImageDraw.Draw(pic).text((0, 0), word, font=face, fill=255)
    bounds = pic.getbbox()
    if word == "AUTO":
        # Ignore fringe pixels that become transparent in the packed 2-bit mask.
        bounds = pic.point(lambda a: 255 if a >= 43 else 0).getbbox()
    p = pic.crop(bounds).resize((w, h)).tobytes()
    raw = bytes(
        sum(((p[i + j] + 42) // 85) << (6 - 2 * j) for j in range(4))
        for i in range(0, len(p), 4)
    )
    for buf in [raw[: len(raw) // 2], raw[len(raw) // 2 :]]:
        offset.append(len(packed))
        packed += optimal(buf)
captions("返回功率次数频率焦距清空选组应用", 36)
with Path(__file__).with_name("vfont.h").open("w") as f:
    f.write(
        "static const unsigned short sc_idx[]={" + ",".join(map(str, offset)) + "};\n"
    )
    f.write(
        "static const unsigned char sc_data[]={" + ",".join(map(str, packed)) + "};\n"
    )
