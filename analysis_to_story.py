"""Convert an actual S/viral_analysis.py report into a Figma/Card News Studio story.

No API requests or analytics collection. The selected record must contain
source information. Missing metrics are not fabricated.
"""
import argparse
import json
import math
import unittest
from pathlib import Path


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 2**53-1 and math.isfinite(v)


def story_from_report(report, post_id, brand="YOUR BRAND", account=None, platform=None):
    if not isinstance(report, dict):
        raise ValueError("Analysis report must be an object")
    posts = report.get("posts")
    if not isinstance(posts, list) or not all(isinstance(p, dict) for p in posts):
        raise ValueError("Invalid analysis report")
    matches = [p for p in posts if str(p.get("post_id")) == str(post_id)
               and (account is None or p.get("account") == account)
               and (platform is None or p.get("platform") == platform)]
    if len(matches) != 1:
        raise ValueError("Select exactly one record using post ID, account and platform")
    p = matches[0]
    source = p.get("source")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Selected record has no source")
    source = source.strip()
    if source.casefold() == "synthetic_test_only":
        raise ValueError("Synthetic tests cannot be converted into performance claims")
    note = ("입력 출처: " + source + " / " + str(p.get("observed_at", "")))[:150]
    metric = p.get("comparison_metric")
    if metric not in ("views", "reach"):
        raise ValueError("Unknown comparison metric")
    name = "조회수" if metric == "views" else "도달 수"
    value = p.get(metric)
    if not number(value):
        raise ValueError("Selected post has no valid measured metric")
    rates = p.get("rates")
    if rates is None:
        rates = {}
    if not isinstance(rates, dict):
        raise ValueError("Rates must be an object")
    rate_lines = []
    for key, label in (("saves", "저장"), ("shares", "공유")):
        v = rates.get(key)
        rate_lines.append(label + ": " + (f"{v*100:.2f}%" if number(v) else "미확인"))
    multiple = p.get("relative_multiple")
    baseline = p.get("baseline_median")
    peers = p.get("peer_count")
    if number(multiple) and number(baseline) and baseline > 0 and number(peers) and peers >= 1 and peers == int(peers):
        if not math.isclose(multiple, value / baseline, rel_tol=0, abs_tol=0.00000051):
            raise ValueError("Relative multiple does not match measured value and baseline")
        relative = f"{multiple:.2f}배"
        comparison = f"{name} {value:,.0f} / 비교 중앙값 {baseline:,.0f}\n비교 게시물 {peers:.0f}개"
    else:
        relative = "미확인"
        comparison = "비교 자료 부족 또는 중앙값 0.\n상대 성과를 확정할 수 없습니다."
    return {"brand": brand, "theme": "editorial", "slides": [
        {"kind":"hook","headline":"이 콘텐츠의\n실제 성과는?", "body":"제공된 분석 자료를 기준으로 정리합니다.", "source":note},
        {"kind":"context","headline":name+" 확인", "body":f"{name} {value:,.0f}", "highlight":f"{value:,.0f}", "source":note},
        {"kind":"insight","headline":"저장과 공유", "body":"\n".join(rate_lines)+"\n분모: "+str(p.get("rate_denominator") or "미확인"),"source":note},
        {"kind":"example","headline":"평소 대비 성과", "body":comparison,"highlight":relative,"source":note},
        {"kind":"checklist","headline":"다음에 검증할 것", "body":"후킹 문구 · 커버 · CTA\n한 요소씩 바꾸고 비교하세요.", "source":"관찰 결과만으로 원인을 확정하지 않음"},
        {"kind":"cta","headline":"기록하고\n다시 비교하기", "body":"같은 조건의 다음 게시물에서 재검증하세요."}
    ]}


class Tests(unittest.TestCase):
    def test_real_input(self):
        p={"post_id":"a","source":"user export","comparison_metric":"views","views":100,"rates":{}}
        s=story_from_report({"posts":[p]},"a")
        self.assertEqual(len(s["slides"]),6)
        self.assertIn("미확인",s["slides"][3]["highlight"])
    def test_no_source_or_synthetic(self):
        for source in ("","synthetic_test_only"):
            with self.assertRaises(ValueError):
                story_from_report({"posts":[{"post_id":"a","source":source}]},"a")
    def test_ambiguous(self):
        with self.assertRaises(ValueError):
            story_from_report({"posts":[{"post_id":"a"},{"post_id":"a"}]},"a")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",nargs="?")
    p.add_argument("post_id",nargs="?")
    p.add_argument("output",nargs="?")
    p.add_argument("--brand",default="YOUR BRAND")
    p.add_argument("--account")
    p.add_argument("--platform",choices=("instagram","youtube"))
    p.add_argument("--self-test",action="store_true")
    args=p.parse_args()
    if args.self_test:
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
        raise SystemExit(0 if result.wasSuccessful() else 1)
    if not all((args.report,args.post_id,args.output)):
        p.error("report, post_id and new output file required")
    try:
        data=json.loads(Path(args.report).read_text(encoding="utf-8-sig"))
        s=story_from_report(data,args.post_id,args.brand,args.account,args.platform)
        with Path(args.output).open("x",encoding="utf-8") as f:
            json.dump(s,f,ensure_ascii=False,indent=2)
    except (ValueError,TypeError,OSError) as e:
        p.exit(1,f"Error: {e}\n")
