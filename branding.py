"""Apply the Vie identity to the local original-render engine."""

import json
from pathlib import Path


VIE_BRAND = "Vie"
BADGE_COMPONENT = Path(__file__).with_name("vie_badge.js")


def prepare_storyboard(source):
    start = source.find("function anhBac(")
    end = source.find("const NUT_KET", start)
    if start < 0 or end < 0:
        raise ValueError("The original renderer's avatar layout has changed.")
    badge = BADGE_COMPONENT.read_text(encoding="utf-8")
    source = source[:start] + badge + "\n" + source[end:].replace("anhBac(", "anhVie(")
    replacements = (
        ("let CH = 'Bùi Văn Bắc · Chuyện du học', GC = GC0;",
         f"const VIE_BRAND = {json.dumps(VIE_BRAND)}; let CH = VIE_BRAND, GC = GC0;"),
        ("if (!kb.ten) kb.ten = 'Chuyện du học';", "if (!kb.ten) kb.ten = 'Kể chuyện';"),
        ("ten = 'Bắc · Chuyện du học', mo", "ten = VIE_BRAND, mo"),
        ("if (CHE === 'yt' && o.kenh == null && /Bùi Văn Bắc/.test(CH)) CH = 'Chuyện Đời'; ",
         ""),
        ("${ten} | Chuyện du học`", "${ten} | ${VIE_BRAND}`"),
        ("['#ocailangnay', '#chuyenlang', '#chuyendoi']", "['#vie', '#chuyenlang']"),
        ("['#chuyendoi', '#chuyencuocsong']", "['#vie', '#chuyencuocsong']"),
        ("['#chuyenduhoc', '#duhocsinh']", "['#vie', '#duhocsinh']"),
    )
    for original, updated in replacements:
        if original not in source:
            raise ValueError("The original renderer's branding layout has changed.")
        source = source.replace(original, updated, 1)
    return source.replace("MÁY DIỄN NGƯỜI QUE – Chuyện du học", "MÁY DIỄN NGƯỜI QUE")
