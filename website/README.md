# Site: held-out soft targets in GLNN on Cora

Static site for this study. `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` builds `public/data.json` from the validated results only; `npm run check` compares every projected field back to `claims.json` and `results/`. `tools/check_export.py <file>` checks a split exported from the bench. Set `SITE_BASE` for a non-root host path.
