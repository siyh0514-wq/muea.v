# ME= Card News Studio

Standalone Python 3.9+ tool with no third-party dependencies. Convert structured story JSON into 1080×1350 SVG carousel cards and a local HTML preview. Three built-in color themes, hook-to-CTA ordering, text-length checks and optional source notes. No AI image generation or direct Instagram upload. SVG cards need conversion to a supported raster format before uploading; font availability and layout must be visually checked.

```sh
python cardnews.py --self-test
python cardnews.py story.example.json cards
```

The output directory must not already exist. The tool refuses to overwrite content. Edit the sample story to supply your own copy. Theme options: editorial, minimal, soft. Slide kinds: hook, context, insight, example, checklist, cta. First slide is hook; last slide is CTA; 3–10 slides is a tool constraint, not an Instagram rule. Use source fields for factual claims; the tool does not verify sources itself.

## 한국어

카드뉴스 제작용 독립 실행 모듈. 기획한 원고를 입력하면 표지·본문·예시·CTA 카드와 미리보기 파일을 생성합니다. 인물 이미지 생성이나 자동 게시 기능은 포함하지 않습니다. 생성 후 문구·출처·글꼴·레이아웃 검수 필요.

Tests included; actual execution not yet verified. Original source and documentation are available under the [MIT License](LICENSE). Third-party fonts, services, logos and user-provided data are not relicensed.

## Figma + analytics workflow

1. Obtain authorized analytics CSV and run the standalone [viral analysis engine](https://github.com/siyh0514-wq/S).
2. Convert its report into editable card copy: `python analysis_to_story.py report.json POST_ID story.json --brand "YOUR BRAND"`.
3. Generate local SVG cards with `python cardnews.py story.json cards`, or use the [Figma development plugin](figma-plugin/README.md) to generate editable frames with Noonnu-listed fonts. The Figma version supports custom accent colors and highlights.
4. Inspect the frames and export PNGs from Figma. No automatic social posting.

Validation: the exact Figma rendering core was executed against the connected Figma API on six brand-neutral cards; 19 input/contrast/dimension/bounds checks passed. Desktop plugin UI import and Python CLI tests remain unverified. Figma Community publishing requires a Figma-assigned plugin ID and separate publication.

For an existing Figma design, see [public-use master layouts](https://www.figma.com/design/OriCxHC5haC0cvGA9C9lce?node-id=11-74); access depends on the owner's sharing settings. The public GitHub code does not require access to that design.
