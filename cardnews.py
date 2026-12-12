"""Offline card-news carousel builder. Python 3.9+, standard library.
Usage: python cardnews.py story.json output_directory
       python cardnews.py --self-test
Generates SVG cards and local HTML preview, not AI-generated photography.
"""
import argparse
import html
import json
import re
import unicodedata
import unittest
from pathlib import Path

THEMES = {
    "editorial": {"bg":"#FAF8F4", "fg":"#232323", "accent":"#D82736", "muted":"#555555"},
    "minimal": {"bg":"#FFFFFF", "fg":"#181818", "accent":"#34455B", "muted":"#555555"},
    "soft": {"bg":"#FFF4F5", "fg":"#39242A", "accent":"#B92A4A", "muted":"#69464F"}
}
KINDS = {"hook", "context", "insight", "example", "checklist", "cta"}


def width(text):
    return sum(2 if unicodedata.east_asian_width(c) in ("W","F") else 1 for c in text)


def wrap(text, limit):
    lines = []
    for paragraph in text.splitlines():
        current = ""
        for char in paragraph.strip():
            if width(current + char) > limit:
                lines.append(current.rstrip())
                current = char.lstrip()
            else:
                current += char
        lines.append(current.rstrip())
    return lines


def checked_text(value, name, max_chars, required=True):
    if not isinstance(value, str):
        raise ValueError(name + " must be text")
    value = value.strip()
    if (required and not value) or len(value) > max_chars:
        raise ValueError(name + " length invalid")
    # XML 1.0 excludes most ASCII control characters.
    if any(ord(c) < 32 and c not in "\n\t\r" for c in value):
        raise ValueError(name + " contains invalid control characters")
    return value


def validate(raw):
    if not isinstance(raw, dict):
        raise ValueError("Story must be a JSON object")
    theme = raw.get("theme", "editorial")
    if theme not in THEMES:
        raise ValueError("Unknown theme")
    brand = checked_text(raw.get("brand", "CREATOR"), "brand", 24)
    slides = raw.get("slides")
    if not isinstance(slides, list) or not 3 <= len(slides) <= 10:
        raise ValueError("Provide 3 to 10 slides (tool limit)")
    result = []
    for index, slide in enumerate(slides, 1):
        if not isinstance(slide, dict) or slide.get("kind") not in KINDS:
            raise ValueError(f"Slide {index}: invalid kind")
        headline = checked_text(slide.get("headline"), "headline", 90)
        body = checked_text(slide.get("body", ""), "body", 280, False)
        source = checked_text(slide.get("source", ""), "source", 150, False)
        if len(wrap(headline, 22)) > 4 or len(wrap(body, 34)) > 10 or len(wrap(source, 70)) > 3:
            raise ValueError(f"Slide {index}: shorten text to fit layout")
        result.append({"kind":slide["kind"], "headline":headline,"body":body,"source":source})
    if result[0]["kind"] != "hook" or result[-1]["kind"] != "cta":
        raise ValueError("First slide must be hook and last slide must be cta")
    return {"theme":theme, "brand":brand,"slides":result}


def svg_text(lines, x, y, font_size, spacing, color, weight="normal"):
    items = []
    for i, line in enumerate(lines):
        items.append(f'<text x="{x}" y="{y+i*spacing}" font-size="{font_size}" font-weight="{weight}" fill="{color}">{html.escape(line)}</text>')
    return "".join(items)


def render_slide(story, slide, index):
    t = THEMES[story["theme"]]
    total = len(story["slides"])
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">',
             f'<rect width="1080" height="1350" fill="{t["bg"]}"/>',
             '<g font-family="Noto Sans KR, Apple SD Gothic Neo, Arial, sans-serif">',
             svg_text([story["brand"]], 80, 105, 36, 46, t["fg"], "bold"),
             svg_text([slide["kind"].upper()],80,195,32,42,t["accent"],"bold"),
             svg_text(wrap(slide["headline"],22),80,305,72,86,t["fg"],"bold"),
             svg_text(wrap(slide["body"],34),80,685,43,53,t["fg"]),
             svg_text(wrap(slide["source"],70),80,1220,22,27,t["muted"]),
             f'<rect x="80" y="1310" width="{920*index/total:.1f}" height="6" fill="{t["accent"]}"/>',
             svg_text([f"{index:02d} / {total:02d}"],870,105,26,36,t["muted"]),
             '</g></svg>']
    return "".join(parts)


def build(raw, output):
    story = validate(raw)
    output = Path(output)
    # Refuse to overwrite an existing directory, even if it is empty.
    output.mkdir(parents=False, exist_ok=False)
    images = []
    for i, slide in enumerate(story["slides"], 1):
        name = f"card-{i:02d}.svg"
        (output/name).write_text(render_slide(story,slide,i), encoding="utf-8")
        images.append(f'<img src="{name}" alt="{html.escape(slide["headline"],quote=True)}">')
    preview = '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Card preview</title><style>body{margin:0;background:#eee;padding:16px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;max-width:1280px;margin:auto}img{width:100%;height:auto;display:block}@media print{img{break-inside:avoid}main{display:block}}</style><main>' + "".join(images) + '</main></html>'
    (output/"index.html").write_text(preview,encoding="utf-8")
    (output/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2),encoding="utf-8")
    return {"status":"cards_created","count":len(images),"directory":str(output),"format":"1080x1350 SVG"}


class Tests(unittest.TestCase):
    def sample(self):
        return {"brand":"ME=", "slides":[{"kind":"hook","headline":"<첫 장>"},{"kind":"insight","headline":"핵심","body":"내용"},{"kind":"cta","headline":"저장하기"}]}
    def test_valid_and_escaping(self):
        s = validate(self.sample())
        svg = render_slide(s,s["slides"][0],1)
        self.assertIn("&lt;첫 장&gt;",svg)
        self.assertIn('width="1080"',svg)
    def test_bad_order(self):
        s = self.sample()
        s["slides"][0]["kind"]="insight"
        with self.assertRaises(ValueError):
            validate(s)
    def test_build_and_no_overwrite(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"cards"
            self.assertEqual(build(self.sample(),out)["count"],3)
            self.assertTrue((out/"index.html").is_file())
            with self.assertRaises(FileExistsError):
                build(self.sample(),out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("story",nargs="?")
    p.add_argument("output",nargs="?")
    p.add_argument("--self-test",action="store_true")
    args=p.parse_args()
    if args.self_test:
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
        return 0 if result.wasSuccessful() else 1
    if not args.story or not args.output:
        p.error("Story JSON and new output directory required")
    try:
        raw=json.loads(Path(args.story).read_text(encoding="utf-8-sig"))
        print(json.dumps(build(raw,args.output),ensure_ascii=False))
    except (OSError,ValueError,TypeError) as exc:
        p.exit(1,f"Error: {exc}\n")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
