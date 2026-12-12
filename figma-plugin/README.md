# Figma Card News Studio / 개발용 플러그인

No external API, packages or network access. In Figma Desktop create a new development plugin (Design). Keep the Figma-assigned ID and replace the manifest fields with those in manifest.example.json, then copy code.js and ui.html into the plugin directory. Import manifest.json in Figma's development plugins menu. Never use the placeholder ID as a real ID. Install the required fonts Black Han Sans, Hahmlet and IBM Plex Sans KR from their official distributions or Noonnu, subject to their licenses. Run the plugin and paste or choose a story JSON file. Export the generated frames to PNG after visual review.

Run `node test.cjs` for input validation tests. The plugin has not been published to Figma Community; development import requires Figma Desktop and an assigned ID. No private EIN character or logo is distributed.

[Official manifest documentation](https://developers.figma.com/docs/plugins/manifest/)
