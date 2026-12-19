"""アプリのアイコン (image/icon.ico, image/icon.png) を生成するスクリプト。

使い方:
    python make_icon.py

絵柄: 左上の画像が矢印で右下の画像(透過を表す市松模様の背景)に変わる。
32px 以下では細部がつぶれるため、画像 1 枚 + 矢印バッジの簡略版を使う。
必要ライブラリ: Pillow  (pip install pillow)
"""

from pathlib import Path

from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent / "image"
SIZES = [16, 20, 24, 32, 40, 48, 64, 128, 256]
SMALL_MAX = 32
S = 8  # 256 単位の座標に対する描画倍率(縮小してなめらかにする)

WHITE = (255, 255, 255, 255)
TILE_TOP, TILE_BOTTOM = (38, 112, 233), (14, 62, 158)
SKY = (255, 203, 107, 255)
SUN = (240, 84, 60, 255)
HILL_BACK = (76, 190, 140, 255)
HILL_FRONT = (22, 128, 100, 255)
CHECK = (205, 214, 226, 255)
ARROW = (255, 196, 46, 255)


def sc(*values: float) -> list[int]:
    return [round(v * S) for v in values]


def rounded_mask(box, radius: float) -> Image.Image:
    mask = Image.new("L", (256 * S, 256 * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle(sc(*box), radius * S, fill=255)
    return mask


def tile() -> Image.Image:
    """青いグラデーションの角丸タイル。"""
    strip = Image.new("RGBA", (1, 256))
    for y in range(256):
        t = y / 255
        strip.putpixel((0, y), tuple(
            round(a + (b - a) * t) for a, b in zip(TILE_TOP, TILE_BOTTOM)) + (255,))
    img = Image.new("RGBA", (256 * S, 256 * S), (0, 0, 0, 0))
    img.paste(strip.resize(img.size), (0, 0), rounded_mask((4, 4, 252, 252), 52))
    return img


def picture(img: Image.Image, box, frame: float, radius: float,
            checker: bool = False) -> None:
    """白枠の中に、太陽と山の絵を描く。"""
    x0, y0, x1, y1 = box
    ImageDraw.Draw(img).rounded_rectangle(sc(*box), radius * S, fill=WHITE)

    inner = (x0 + frame, y0 + frame, x1 - frame, y1 - frame)
    ix, iy = inner[0], inner[1]
    w, h = inner[2] - ix, inner[3] - iy

    def pt(u: float, v: float) -> tuple[int, int]:
        return round((ix + u * w) * S), round((iy + v * h) * S)

    scene = Image.new("RGBA", img.size, WHITE if checker else SKY)
    d = ImageDraw.Draw(scene)
    if checker:
        n = 6
        for row in range(n):
            for col in range(n):
                if (row + col) % 2:
                    d.rectangle([pt(col / n, row / n),
                                 pt((col + 1) / n, (row + 1) / n)], fill=CHECK)
    d.ellipse([pt(0.14, 0.14), pt(0.42, 0.14 + 0.28 * w / h)], fill=SUN)
    d.polygon([pt(0.30, 1.1), pt(0.70, 0.34), pt(1.12, 1.1)], fill=HILL_BACK)
    d.polygon([pt(-0.15, 1.1), pt(0.32, 0.54), pt(0.78, 1.1)], fill=HILL_FRONT)
    img.paste(scene, (0, 0), rounded_mask(inner, max(radius - frame, 2)))


def draw_large() -> Image.Image:
    img = tile()
    d = ImageDraw.Draw(img)
    picture(img, (26, 30, 134, 138), frame=8, radius=16)
    # 変換後の画像が手前に来るよう、タイル色の縁取りで重なりを分ける
    d.rounded_rectangle(sc(98, 114, 238, 238), 24 * S, fill=(20, 76, 180, 255))
    picture(img, (106, 122, 230, 230), frame=8, radius=16, checker=True)
    # 左上から右下へ向かう矢印
    d.arc(sc(106, 48, 202, 144), 270, 360, fill=ARROW, width=15 * S)
    d.rectangle(sc(146, 48, 155, 63), fill=ARROW)
    d.polygon([tuple(sc(172, 90)), tuple(sc(217, 90)), tuple(sc(194.5, 116))],
              fill=ARROW)
    return img


def draw_small() -> Image.Image:
    img = tile()
    d = ImageDraw.Draw(img)
    picture(img, (30, 30, 194, 194), frame=16, radius=20)
    # 右下の矢印バッジ
    d.ellipse(sc(104, 104, 252, 252), fill=(14, 62, 158, 255))
    d.ellipse(sc(114, 114, 244, 244), fill=ARROW)
    navy = (12, 44, 112, 255)
    d.rectangle(sc(138, 166, 184, 192), fill=navy)
    d.polygon([tuple(sc(176, 140)), tuple(sc(176, 218)), tuple(sc(224, 179))],
              fill=navy)
    return img


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    large, small = draw_large(), draw_small()
    frames = [(small if s <= SMALL_MAX else large).resize((s, s), Image.Resampling.LANCZOS)
              for s in SIZES]
    frames[-1].save(OUT_DIR / "icon.png", optimize=True)
    frames[-1].save(OUT_DIR / "icon.ico", sizes=[(s, s) for s in SIZES],
                    append_images=frames[:-1])
    print(f"生成: {OUT_DIR / 'icon.ico'}")


if __name__ == "__main__":
    main()
