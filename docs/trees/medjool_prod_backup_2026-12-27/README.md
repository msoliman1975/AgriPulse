# Medjool decision trees: production backup, 27 December 2026

All 15 Medjool trees, read from the production API before they are archived and rebuilt.

- `<code>.definition.json`: the published version, the one running in production.
- `<code>.draft_v<N>.definition.json`: a newer unpublished draft (canopy diagnosis, data readiness, heat units, thermal water).
- `findings.json`: the 87 findings these trees use, in English and Arabic.
- `index.json`: names, descriptions, targeting and version history.
- `all_versions.tar.xz`: the full API response for each tree, 59 versions in total.
