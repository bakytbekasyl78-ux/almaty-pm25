# Air pollution (PM2.5) in Almaty — SDS 311 Final Project

**Website:** https://bakytbekasyl78-ux.github.io/almaty-pm25/

* `notebooks/SDS311_Project_GroupName.ipynb` — the submitted notebook (Restart & Run All, ~10 s). It is built from
  `notebooks/notebook_template.py` by `python scripts/build_notebook.py --execute` and embeds the code of `src/pm25/`.
* `src/pm25/` — cleaning, aggregation, weather, analysis and model code (tested with `pytest`).
* `results.json` — key numbers written by the notebook; the website reads its numbers only from here.
* `web/` — static website (HTML/CSS/JS, ECharts, MapLibre). Data: `python scripts/build_web_data.py`; publish with `scripts/deploy_site.sh` (GitHub Pages, branch `gh-pages`).
  The forecast model runs in the browser from `web/data/model.json`; a test checks it matches scikit-learn.

## Reproduce
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/fetch_weather.py          # only network step (weather); Kaggle data goes to data/raw/
.venv/bin/python scripts/build_notebook.py --execute
.venv/bin/python scripts/build_web_data.py
.venv/bin/python -m pytest
```
Data: Kaggle `fichka/almaty-air-quality-history` (MIT, from OpenAQ) and Open-Meteo.
Built with the help of Claude (Anthropic) as a coding assistant.
