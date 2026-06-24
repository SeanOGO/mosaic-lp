#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""歴史モザイク — LP 用ホバーデモ資産（要約版 JSON + PNG）"""

from __future__ import annotations

import json
import re
import runpy
import shutil
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent
LP = SCRIPT.parent
OUT = LP / "assets" / "history"
HISTORY = LP.parent.parent / "260614_歴史モザイク"
DIARY_MD = HISTORY / "260615_日本_擬人化年記.md"
MOSAIC_PY = HISTORY / "260614_歴史モザイク_生成.py"
HOVER_EXP = HISTORY / "experiments" / "260618_歴史ホバー_全文"

import importlib.util

_title_mod = importlib.util.spec_from_file_location(
    "title_en_mod", SCRIPT / "260618_歴史_事項英訳.py"
)
_title = importlib.util.module_from_spec(_title_mod)
_title_mod.loader.exec_module(_title)
title_en = _title.title_en
PEACE_JI = _title.PEACE_JI

START_YEAR = 794
END_YEAR = 2026
TILE_PX = 32
UI_SCALE = 2

SECTION_RE = re.compile(
    r"^## (\d+)年｜(.+?)\n\n- \*\*基调\*\*: (.+?)（`([^`]+)`）\n- \*\*年記\*\*: (.+)$",
    re.MULTILINE,
)

MOOD_EN = {
    "静穏": "Calm",
    "動揺": "Turbulence",
    "試練": "Trial",
    "深い試練": "Deep trial",
    "栄光": "Glory",
    "復興": "Recovery",
    "変革": "Transformation",
    "不安": "Anxiety",
    "明るい年": "Brighter year",
}

PEACE_EN = [
    "Quiet on the surface — life went on across the islands.",
    "No headline turning point, yet the land kept breathing.",
    "A year of gentle repetition, easy to overlook in textbooks.",
    "Stillness that mattered, even without a famous event.",
    "The mosaic remembers what chronicles skip.",
]

EXCERPT_EN_BY_MOOD: dict[str, list[str]] = {
    "Calm": [
        "{year} — {title}. The land breathed without fanfare.",
        "{year} — {title}. Chronicles moved on; life did not pause.",
    ],
    "Turbulence": [
        "{year} — {title}. Something shifted beneath the surface.",
        "{year} — {title}. The year left a tremor in the body politic.",
    ],
    "Trial": [
        "{year} — {title}. Pain settled in and would not quickly leave.",
        "{year} — {title}. A wound that textbooks would later name.",
    ],
    "Deep trial": [
        "{year} — {title}. The nation staggered, yet did not stop.",
        "{year} — {title}. A scar burned into memory.",
    ],
    "Glory": [
        "{year} — {title}. Pride warmed the country, if only for a season.",
        "{year} — {title}. Light gathered on the nation's face.",
    ],
    "Recovery": [
        "{year} — {title}. Bandages loosened; steps forward were unsteady but real.",
        "{year} — {title}. Rebuilding began in whispers and work.",
    ],
    "Transformation": [
        "{year} — {title}. Old skin peeled away; the air felt newly sharp.",
        "{year} — {title}. Institutions bent — and would not return unchanged.",
    ],
    "Anxiety": [
        "{year} — {title}. Fear moved under everyday faces.",
        "{year} — {title}. The streets sounded different; hearts beat faster.",
    ],
    "Brighter year": [
        "{year} — {title}. A modest light touched the year's shoulder.",
        "{year} — {title}. Not triumph, but a gentler forward step.",
    ],
}


def parse_diary(path: Path) -> dict[int, dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    out: dict[int, dict[str, str]] = {}
    for year_s, title, mood_ja, mood_key, body in SECTION_RE.findall(text):
        out[int(year_s)] = {
            "title": title.strip(),
            "mood": mood_ja.strip(),
            "mood_key": mood_key.strip(),
            "body": body.strip(),
        }
    return out


def excerpt_jp(body: str, limit: int = 200) -> str:
    text = re.sub(r"^\d+年——", "", body).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1]
    if "。" in cut:
        cut = cut[: cut.rfind("。") + 1]
    else:
        cut += "…"
    return cut


def excerpt_en(year: int, title: str, title_en_text: str, mood: str) -> str:
    if title == PEACE_JI or title.startswith("平穏"):
        return f"{year} — {PEACE_EN[year % len(PEACE_EN)]}"
    mood_label = MOOD_EN.get(mood, "A year in the story")
    pool = EXCERPT_EN_BY_MOOD.get(mood_label, ["{year} — {title}."])
    tpl = pool[year % len(pool)]
    return tpl.format(year=year, title=title_en_text, mood=mood_label)


def main() -> None:
    if not DIARY_MD.is_file():
        raise SystemExit(f"年記がありません: {DIARY_MD}")

    diary = parse_diary(DIARY_MD)
    m = runpy.run_path(str(MOSAIC_PY), run_name="history_lp_export")
    img, _stats = m["render_history_mosaic"](tile_px=TILE_PX, ui_scale=UI_SCALE, metallic=True)

    years = list(range(START_YEAR, END_YEAR + 1))
    n = len(years)
    cols, rows = m["golden_ratio_grid"](n)
    margin_l = 56 * UI_SCALE
    margin_t = 24 * UI_SCALE
    mosaic_w = cols * TILE_PX
    mosaic_h = rows * TILE_PX

    OUT.mkdir(parents=True, exist_ok=True)
    plain_path = OUT / "mosaic_plain.png"
    img.crop((0, 0, margin_l + mosaic_w, margin_t + mosaic_h)).save(plain_path, optimize=True)

    wood_src = HOVER_EXP / "wood_texture.png"
    if wood_src.is_file():
        shutil.copy2(wood_src, OUT / "wood_texture.png")

    framed_src = HISTORY / "out" / "日本モザイク_794-2026_メタリック.png"
    if framed_src.is_file():
        shutil.copy2(framed_src, OUT / "mosaic_hero.png")

    tiles = []
    for i, year in enumerate(years):
        info = diary.get(year, {})
        body = info.get("body", "")
        title = info.get("title", "")
        mood = info.get("mood", "")
        title_en_text = title_en(title)
        tiles.append(
            {
                "i": i,
                "year": year,
                "title": title,
                "title_en": title_en_text,
                "mood": mood,
                "mood_key": info.get("mood_key", ""),
                "jp": f"{year}年",
                "en": str(year),
                "mood_en": MOOD_EN.get(mood, mood),
                "excerpt_jp": excerpt_jp(body) if body else "",
                "excerpt_en": excerpt_en(year, title, title_en_text, mood) if body else "",
                "recorded": bool(body),
            }
        )

    total_cells = cols * rows
    for i in range(n, total_cells):
        tiles.append(
            {
                "i": i,
                "year": None,
                "title": None,
                "title_en": None,
                "mood": None,
                "mood_key": None,
                "jp": None,
                "en": None,
                "mood_en": None,
                "excerpt_jp": "",
                "excerpt_en": "",
                "recorded": False,
            }
        )

    with plain_path.open("rb") as f:
        from PIL import Image
        import io

        pim = Image.open(io.BytesIO(f.read()))
        plain_w, plain_h = pim.size

    meta = {
        "variant": "history-lp-hover",
        "subject": "Japan",
        "start_year": START_YEAR,
        "end_year": END_YEAR,
        "n_years": n,
        "cols": cols,
        "rows": rows,
        "tile_px": TILE_PX,
        "gap": 0,
        "margin_left": margin_l,
        "margin_top": margin_t,
        "mosaic_width": mosaic_w,
        "mosaic_height": mosaic_h,
        "image_width": plain_w,
        "image_height": plain_h,
    }

    json_path = OUT / "tiles_hover.json"
    json_path.write_text(
        json.dumps({"meta": meta, "tiles": tiles}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    kb = json_path.stat().st_size / 1024
    print(f"OK: {plain_path}")
    print(f"OK: {json_path} ({n} 年, {kb:.0f} KB)")


if __name__ == "__main__":
    main()
