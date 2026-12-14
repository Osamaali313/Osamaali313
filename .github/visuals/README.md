# Profile visuals

Source for the SVGs in `assets/`. Two sets are shipped, `assets/dark` and `assets/light`, and the README swaps them with `<picture>`.

| What | Source | Build |
| --- | --- | --- |
| Hero, section headers, diagrams, badges, buttons, footer | `templates/*.html` | `node .github/visuals/build.mjs` (needs Chrome, Chromium or Edge; set `BROWSER` to override) |
| Stats strip, languages, contribution heatmap | `../scripts/generate_assets.py` | Runs daily in `.github/workflows/refresh-assets.yml` |

`themes.json` holds the Phosphor colour and font tokens shared by both builders. All motion is CSS keyframes, so it stops under `prefers-reduced-motion`.

`logos.json` holds brand marks from [Simple Icons](https://simpleicons.org) (CC0 data). The logos remain trademarks of their respective owners.

The fine-tuning curve and eval bars and the agent trace are illustrative shapes, labelled as such in the README. Replace them with real results when you have them.
