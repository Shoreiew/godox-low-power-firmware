import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from subset import glyph

with Path(__file__).with_name("subset.hex").open("w") as f:
    for j, row in enumerate(
        (Path(__file__).resolve().parent.parent / "subset.hex").read_text().splitlines()
    ):
        key = row.split(":")[0]
        size = (
            26
            if chr(int(key, 16)) in "选组应用清空位功率次数频焦距返回保存删除取消确认造型灯已当前覆盖完成失败出错"
            else 30
            if j < 8
            else 22
            if j < 43
            else 20
        )
        f.write(key + ":" + glyph(chr(int(key, 16)), size) + "\n")

    from PIL import Image, ImageDraw, ImageFont

    face = ImageFont.truetype(sys.argv[1], 32)
    face.set_variation_by_axes([800])
    for c in "AUTO":
        pic = Image.new("L", (40, 40))
        pen = ImageDraw.Draw(pic)
        pen.text((0, 0), c, font=face, fill=255)
        pic = pic.crop(pic.getbbox()).resize((22, 24))
        bits = "".join(
            "0"
            + "".join("1" if pic.getpixel((x, y)) >= 116 else "0" for x in range(22))
            + "0"
            for y in range(24)
        )
        f.write(f"{ord(c):04X}:" + int(bits, 2).to_bytes(72, "big").hex() + "\n")
