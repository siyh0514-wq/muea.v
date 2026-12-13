# ME= Card News Studio

An open-source, local-first toolkit for turning structured editorial stories and authorized social-media analytics into reviewable carousel designs.

**Python 3.9+ · Standard library only · MIT License · No API keys required for local rendering**

[License](LICENSE) · [Figma plugin](figma-plugin/README.md) · [Analytics engine](https://github.com/siyh0514-wq/S) · [CI results](https://github.com/siyh0514-wq/muea.v/actions)

## What problem does this solve?

Creators and developers often repeat the same work when turning analytics and editorial notes into carousel cards. This project separates content, evidence, visual rendering, and publication review into a reproducible local workflow. It can be used without a social-media login or paid AI service.

## Features

| Capability | Implementation |
| --- | --- |
| Story validation | Check slide order, text lengths, theme, accent color and XML-safe text before rendering |
| Carousel rendering | Generate 1080 × 1350 SVG cards and a local HTML preview |
| Visual customization | Three built-in themes, custom accent color, brand label and optional metric highlight |
| Analytics-to-story | Convert a selected record from the companion analytics engine into six editorial slides |
| Evidence handling | Preserve user-supplied source notes; display missing metrics as unconfirmed |
| Figma integration | Development plugin for editable frames |
| Output protection | Refuse to overwrite an existing output directory or generated story file |

## Quick start

Install Python (3.9 or later) and Git, then run:

```sh
git clone https://github.com/siyh0514-wq/muea.v.git
cd muea.v
python cardnews.py story.example.json --validate
python cardnews.py story.example.json cards
```

The validation-only command does not create any files. Open `cards/index.html` in your browser to review the generated cards. Choose a new directory name for each export. If your system uses `python3`, substitute it for `python`. No pip installation is required.

### Story format

Create a UTF-8 JSON file using the following illustrative, non-analytics example:

```json
{
  "brand": "YOUR BRAND",
  "theme": "editorial",
  "accent": "#D82736",
  "slides": [
    {"kind": "hook", "headline": "Build a clearer carousel"},
    {"kind": "insight", "headline": "One idea per slide",
     "body": "Keep the message focused.", "highlight": "ONE IDEA"},
    {"kind": "cta", "headline": "Review before publishing"}
  ]
}
```

| Field | Rule |
| --- | --- |
| brand | Optional; maximum 32 characters |
| theme | editorial, minimal, or soft |
| accent | Optional six-digit hexadecimal color |
| slides | 3–10 slides; first hook, last cta |
| kind | hook, context, insight, example, checklist, or cta |
| headline | Required; maximum 90 characters |
| body | Optional; maximum 280 characters |
| source | Optional; maximum 150 characters |
| highlight | Optional; maximum 24 characters; one line |

The renderer also enforces line-count constraints. Character counts alone do not guarantee a valid layout. These are application constraints, not social-platform rules.

### Generated files

```text
cards/
  card-01.svg
  card-02.svg
  ...
  index.html
  story.json
```

SVG output is editable and scalable, but must be rasterized into an accepted image format before posting to platforms that do not accept SVG. Check actual font rendering and text bounds visually.

## Analytics workflow

```text
Authorized CSV → S analytics engine → report.json
    → analysis_to_story.py → story.json
    → SVG + HTML preview / Figma editable frames
    → Human review → Manual publication
```

1. Obtain your own authorized analytics export. Follow the [S analytics engine documentation](https://github.com/siyh0514-wq/S).
2. Convert one selected observation:

```sh
python analysis_to_story.py report.json POST_ID story.json --brand "YOUR BRAND"
python cardnews.py story.json --validate
python cardnews.py story.json cards
```

Use `--account` and `--platform` if the post ID is ambiguous. The converter requires a source label and a valid measured metric, rejects the upstream synthetic-test marker and inconsistent comparison ratios, and does not fill missing metrics with invented numbers. A source label is not independent proof of authenticity. No reach prediction, causal inference, or guaranteed virality is provided.

3. For editable frames, follow the [Figma development plugin guide](figma-plugin/README.md). Desktop import and Figma Community publication are separate steps. Review cards before exporting PNGs.

## Tests and verification

```sh
python cardnews.py --self-test
python analysis_to_story.py --self-test
python -m unittest discover -s tests -v
python cardnews.py story.example.json --validate
```

The suite contains 5 renderer unit tests, 3 converter unit tests and 8 integration regression tests. Coverage includes SVG XML parsing, report-to-card conversion, missing metrics, invalid reports and numbers, inconsistent comparisons, XML characters, validation-only behavior and overwrite protection. The suite does not need credentials. Test fixtures are synthetic and do not represent real social-media results.

### Verification status (2026-12-13)

- CI is configured for Linux/Python 3.9 and 3.13 and Windows/Python 3.13. Python 3.9 is a legacy compatibility target.
- The initial [CI run](https://github.com/siyh0514-wq/muea.v/actions/runs/49110559954) reported failures in all three jobs without step records. Job-log retrieval returned 404. Root cause is unconfirmed; the new suite has not yet been verified as passing.
- Earlier project documentation records 19 Figma rendering-core checks on six neutral example cards. This is historical documentation, not a fresh test of the present changes.
- Visual rendering, desktop Figma plugin import and cross-platform execution must be checked separately.

## Limitations and privacy

The local Python renderer does not scrape accounts, generate AI photography, send DMs, publish posts, collect analytics or authenticate sources. Figma requires its own environment. Do not commit credentials, private analytics or personal account information. Generated designs require human review.

## Troubleshooting

| Issue | Action |
| --- | --- |
| Output path already exists | Choose an unused output directory or filename |
| Slide text exceeds layout limits | Shorten the headline/body or split content across slides |
| Ambiguous post ID | Specify account and platform |
| Missing or invalid analytics | Correct the source report; do not substitute invented numbers |
| Korean font rendering differs | Install a suitable locally licensed font and inspect the preview |
| CI fails before steps appear | Inspect the run and account/runner settings; do not treat the run as a passed test |

## Contributing

Contributions to parsing, validation, rendering, accessibility, documentation and regression tests are welcome. Open an issue with your OS, Python version, exact command, expected/actual behavior and a minimal anonymized fixture. Submit a focused pull request with relevant tests. Do not include secrets or private data. Review CI results and visually inspect changes before merging.

## 한국어 안내

카드뉴스 원고와 사용자가 직접 확보한 분석 데이터를 검수 가능한 SVG 카드 및 HTML 미리보기로 변환하는 오픈소스 도구입니다. 별도 API 키 없이 로컬에서 실행할 수 있으며, 자동 게시·AI 이미지 생성·성과 보장은 제공하지 않습니다. 실제 데이터와 테스트 기록을 구분하고, 발행 전 문구·출처·글꼴·레이아웃을 직접 확인해야 합니다.

## License

Original source and documentation are available under the [MIT License](LICENSE). Third-party fonts, services, logos and user-provided data are not relicensed.
