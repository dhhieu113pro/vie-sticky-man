"""Original, articulated 2D character presets for the renderer and catalogue."""

import argparse
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INK = "#24283b"
SKIN = "#ffd5b8"
HAIR = "#302a3f"
SIZE = (256, 320)
FONT_PATHS = (
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)


def find_font(path=None):
    if path is not None:
        return Path(path)
    for candidate in map(Path, FONT_PATHS):
        if candidate.is_file():
            return candidate
    raise ValueError("Install Noto Sans or supply --font.")


@dataclass(frozen=True)
class Design:
    label: str
    group: str
    top: str
    bottom: str
    trim: str
    hair: str = "short"
    hat: str = ""
    coat: str = ""
    prop: str = ""
    glasses: bool = False


DESIGNS = {
    "hoc-sinh": Design("Học sinh", "Đời thường", "#68babb", "#3a526a", "#fff0b6",
                       prop="book"),
    "ban-di-mua": Design("Bạn đi mưa", "Đời thường", "#e4a345", "#4a476d", "#fff2c3",
                         hat="beanie", prop="umbrella"),
    "ong": Design("Ông", "Gia đình", "#6d737c", "#4c4357", "#e3be87", hair="gray",
                  prop="cane", glasses=True),
    "ba": Design("Bà", "Gia đình", "#a76379", "#4a3b56", "#fbe1ac", hair="bun",
                 coat="long", prop="basket", glasses=True),
    "bao-ve": Design("Bảo vệ", "Nghề nghiệp", "#568873", "#3b5e57", "#e4d69b", hat="cap",
                     prop="radio"),
    "linh-cuu-hoa": Design("Lính cứu hỏa", "Nghề nghiệp", "#3c566e", "#334456", "#ffd16b",
                           hat="helmet", prop="radio"),
    "bac-si": Design("Bác sĩ", "Nghề nghiệp", "#fff4e5", "#426b74", "#7db0ac",
                     coat="lab", glasses=True, prop="clipboard"),
    "tho-xay": Design("Thợ xây", "Nghề nghiệp", "#dd8455", "#4d5667", "#ffe282",
                      hat="helmet", prop="tool"),
    "co-dau": Design("Cô dâu", "Lễ hội", "#bd5264", "#8c3d58", "#ffe2a4", hair="long",
                     hat="headband", coat="long", prop="bouquet"),
    "quan-ho": Design("Liền chị", "Lễ hội", "#82558c", "#4e4260", "#eac88d", hair="long",
                      hat="flat", coat="long", prop="fan"),
    "nong-dan": Design("Nông dân", "Làng quê", "#7b624f", "#475853", "#f3c571", hat="conical",
                       prop="rice"),
    "ngu-dan": Design("Ngư dân", "Làng quê", "#658ba1", "#425a70", "#d2eee5",
                      hat="scarf", prop="net"),
}


def line(draw, points, fill=INK, width=4):
    draw.line(points, fill=fill, width=width, joint="curve")


def clothing(draw, design):
    if design.coat:
        draw.polygon([(103, 144), (152, 144), (170, 251), (86, 251)],
                     fill=design.top, outline=INK, width=4)
        line(draw, [(126, 156), (126, 247)], design.trim, 3)
        if design.coat == "lab":
            line(draw, [(113, 151), (121, 176), (109, 187), (120, 205)], "#77a39b", 3)
            line(draw, [(144, 151), (135, 176), (146, 187), (137, 205)], "#77a39b", 3)
            draw.rounded_rectangle((140, 212, 158, 231), 4, outline="#b7a594", width=2)
        else:
            for y in (184, 201, 218, 235):
                for x in (109, 144):
                    draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=design.trim)
    else:
        draw.rounded_rectangle((94, 145, 162, 226), 13, fill=design.top, outline=INK, width=4)
        line(draw, [(101, 149), (128, 170), (155, 149)], design.trim, 4)
        line(draw, [(128, 171), (128, 218)], INK, 2)
        if design.hat in {"cap", "helmet"}:
            draw.rounded_rectangle((104, 187, 121, 199), 3, fill=design.trim, outline=INK, width=2)
            draw.rounded_rectangle((98, 204, 158, 212), 3, fill=design.trim)


def headwear(draw, design):
    hat = design.hat
    if hat == "conical":
        draw.polygon([(57, 96), (129, 37), (200, 96)], fill="#f0d084", outline=INK, width=4)
        for x in (79, 102, 154, 178):
            line(draw, [(129, 42), (x, 94)], "#c69a59", 2)
    elif hat in {"flat", "headband"}:
        width = 72 if hat == "flat" else 55
        draw.ellipse((128 - width, 54, 128 + width, 95), fill=design.trim, outline=INK, width=4)
        draw.ellipse((128 - width + 9, 60, 128 + width - 9, 88),
                     fill=design.top, outline=INK, width=2)
    elif hat in {"cap", "helmet", "beanie", "scarf"}:
        draw.pieslice((78, 46, 178, 136), 180, 360, fill=design.top, outline=INK, width=4)
        draw.rounded_rectangle((75, 83, 181, 101), 7, fill=design.trim, outline=INK, width=3)
        if hat == "cap":
            draw.ellipse((122, 66, 134, 78), fill=design.trim)
        elif hat == "helmet":
            line(draw, [(128, 53), (128, 79)], design.trim, 5)
        elif hat == "beanie":
            draw.ellipse((120, 37, 136, 53), fill=design.trim, outline=INK, width=2)
        else:
            draw.polygon([(172, 87), (192, 78), (185, 101)], fill=design.trim, outline=INK, width=2)
            for x in range(85, 175, 12):
                draw.rectangle((x, 86, x + 5, 92), fill=design.bottom)


def object_in_hand(draw, prop, x, y):
    if prop in {"book", "clipboard", "radio"}:
        fill = {"book": "#db816d", "clipboard": "#bd9265", "radio": "#46535f"}[prop]
        draw.rounded_rectangle((x - 6, y - 28, x + 22, y + 15), 5,
                               fill=fill, outline=INK, width=3)
        if prop == "radio":
            line(draw, [(x + 16, y - 26), (x + 19, y - 43)])
            draw.rectangle((x + 1, y - 18, x + 14, y - 13), fill="#b4d4ad")
        else:
            line(draw, [(x, y - 11), (x + 14, y - 11)], "#fff6de", 3)
            line(draw, [(x, y - 4), (x + 10, y - 4)], "#fff6de", 2)
    elif prop in {"cane", "umbrella", "rice", "tool"}:
        line(draw, [(x + 4, y - 33), (x + 4, min(y + 96, 304))], "#76503f", 5)
        if prop == "cane":
            draw.arc((x - 13, y - 40, x + 5, y - 19), 180, 360, fill=INK, width=4)
        elif prop == "umbrella":
            draw.polygon([(x + 4, y - 55), (x - 10, y - 4), (x + 16, y - 4)],
                         fill="#727db4", outline=INK, width=3)
        elif prop == "tool":
            draw.polygon([(x - 12, y - 25), (x + 20, y - 33), (x + 17, y - 10)],
                         fill="#cad4d9", outline=INK, width=3)
        else:
            for offset in (-9, 0, 9):
                line(draw, [(x + 4, y + 12), (x + offset, y - 38)], "#d9aa55", 3)
                draw.ellipse((x + offset - 5, y - 47, x + offset + 5, y - 32), fill="#e5be69")
    elif prop in {"basket", "net"}:
        fill = "#dbad71" if prop == "basket" else "#a4c4b1"
        draw.arc((x - 9, y - 12, x + 18, y + 19), 180, 360, fill=INK, width=3)
        draw.rounded_rectangle((x - 13, y + 5, x + 24, y + 38), 8, fill=fill,
                               outline=INK, width=3)
        for dy in (13, 21, 29):
            line(draw, [(x - 6, y + dy), (x + 17, y + dy)], "#786c57", 2)
    elif prop == "fan":
        draw.pieslice((x - 32, y - 57, x + 39, y + 13), 205, 337, fill="#e9a3a9",
                      outline=INK, width=3)
        for dx in (-15, 0, 15):
            line(draw, [(x + 3, y - 22), (x + dx, y - 48)], "#9e526d", 2)
    elif prop == "bouquet":
        line(draw, [(x + 1, y + 9), (x + 8, y - 24)], "#519071", 6)
        for dx, dy, fill in ((-5, -25, "#e78d90"), (8, -32, "#ffe3ae"), (17, -20, "#f1918c")):
            draw.ellipse((x + dx - 8, y + dy - 8, x + dx + 8, y + dy + 8),
                         fill=fill, outline=INK, width=2)


@lru_cache(maxsize=192)
def sprite(preset, arm, mouth):
    design = DESIGNS[preset]
    image = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(image)
    draw.ellipse((77, 289, 180, 315), fill=(19, 24, 39, 78))
    for x, ankle in ((113, 104), (144, 152)):
        line(draw, [(x, 209), (ankle, 283)], INK, 23)
        line(draw, [(x, 209), (ankle, 283)], design.bottom, 15)
        draw.rounded_rectangle((ankle - 13, 279, ankle + 15, 300), 8,
                               fill=design.bottom, outline=INK, width=4)
    for shoulder, elbow, hand in ((102, 80, (68, 201)), (155, 178, (193, 198 + arm))):
        points = [(shoulder, 160), (elbow, 185), hand]
        line(draw, points, INK, 19)
        line(draw, points, design.top, 12)
        x, y = hand
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=SKIN, outline=INK, width=3)
    object_in_hand(draw, design.prop, 194, 198 + arm)
    clothing(draw, design)
    draw.rounded_rectangle((119, 130, 139, 156), 6, fill=SKIN, outline=INK, width=3)
    hair = "#e1dfe2" if design.hair in {"gray", "bun"} else HAIR
    if design.hair == "long":
        for bounds in ((75, 69, 102, 169), (155, 69, 181, 169)):
            draw.rounded_rectangle(bounds, 13, fill=hair, outline=INK, width=4)
    elif design.hair == "bun":
        draw.ellipse((113, 42, 151, 76), fill=hair, outline=INK, width=4)
    draw.ellipse((79, 59, 178, 148), fill=SKIN, outline=INK, width=4)
    draw.pieslice((79, 54, 178, 122), 180, 352, fill=hair, outline=INK, width=3)
    for x in (111, 147):
        draw.ellipse((x - 5, 103, x + 5, 114), fill=INK)
        draw.ellipse((x - 2, 104, x + 1, 107), fill="#fff4e7")
    for x in (102, 156):
        draw.ellipse((x - 5, 119, x + 5, 124), fill="#e9a199")
    if design.glasses:
        for x in (111, 147):
            draw.rounded_rectangle((x - 13, 97, x + 13, 118), 7, outline=INK, width=2)
        line(draw, [(124, 106), (134, 106)], INK, 2)
    if mouth:
        draw.ellipse((122, 123, 136, 135), fill=INK)
    else:
        draw.arc((121, 119, 137, 133), 5, 175, fill=INK, width=2)
    headwear(draw, design)
    return image


def catalogue(path, font_path):
    font = ImageFont.truetype(str(font_path), 21)
    small = ImageFont.truetype(str(font_path), 14)
    title = ImageFont.truetype(str(font_path), 35)
    sheet = Image.new("RGB", (864, 1568), "#f3efe9")
    draw = ImageDraw.Draw(sheet)
    draw.text((28, 28), "Vie Sticky Man", font=title, fill=INK)
    draw.text((29, 73), "Thư viện nhân vật", font=small, fill="#4b5362")
    for index, (preset, design) in enumerate(DESIGNS.items()):
        x = 24 + index % 3 * 276
        y = 104 + index // 3 * 359
        draw.rounded_rectangle((x, y, x + 264, y + 341), 21, fill="#fdfbf7",
                               outline="#ddd6cf", width=2)
        draw.ellipse((x + 47, y + 25, x + 217, y + 253), fill="#eee7df")
        figure = sprite(preset, -8, False).resize((216, 270), Image.Resampling.LANCZOS)
        sheet.paste(figure, (x + 24, y - 1), figure)
        draw.text((x + 16, y + 270), design.label, font=font, fill=INK)
        draw.text((x + 16, y + 304), f"{design.group} · {preset}", font=small, fill="#4b5362")
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export the local character catalogue.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path)
    args = parser.parse_args()
    try:
        catalogue(args.output, find_font(args.font))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
