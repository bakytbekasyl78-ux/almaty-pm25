# SDS 311 — Almaty PM2.5: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Сдать финальный проект SDS 311: воспроизводимый ноутбук по PM2.5 в Алматы (75 баллов) + сайт, QR, видео и презентацию, которые усиливают критерии C и D.

**Architecture:** Вся логика очистки, агрегации, анализа и модели лежит в небольшом пакете `src/pm25/` (тестируется pytest). Ноутбук (`.py` в формате percent → `.ipynb`) вызывает эти функции, показывает графики и пишет ключевые числа в `results.json`. Сайт, слайды и видео читают числа только из `results.json` и из маленьких файлов `site/data/`, которые собирает один скрипт.

**Tech Stack:** Python 3.13, pandas, scipy, scikit-learn (`GradientBoostingRegressor`), SHAP, matplotlib/plotly, Streamlit (+ Community Cloud), segno (QR), Remotion/HyperFrames/ffmpeg (видео), python-pptx (слайды), pytest, jupytext + nbconvert.

**Spec:** `PLAN.docx` (корень проекта). В нём нет разделов 1 и 9 и оборвана фраза про модель. Решения команды (2026-12-05): порядок этапов 1→5 из документа; модель — gradient boosting; дедлайн «больше месяца» (режем только если сорвёмся); язык всего — английский; Claude действует самостоятельно и отчитывается после каждой задачи.

## Поправка по итогам Task 1 (2026-12-05, см. `docs/data-notes.md`)

Данные показали: до апреля 2024 в датасете **одна** станция (AirNow id 8876, непрерывно 2020-04 … 2025-11), а многостанционная сеть (Clarity 38 + AirGradient 107) есть только с 2024 года. Поэтому:
- **Прогноз (Task 8) и многолетний анализ Q1 строятся на референсной станции AirNow 8876** (≈ 2000 суток, разбиение train 2020–2023 / val 2024 / test 2025). Городское среднее по станциям (`MIN_STATIONS_PER_DAY = 3`) считается только с 2024-04 и идёт во вторичный ряд, карту, Q2 и календарь за 2024–2025.
- В Task 2 к чистке добавляется отдельное правило для датчиков Clarity со значениями около 1000 (залипание/насыщение) и проверка нулей; `pm25 > pm10` применимо лишь к малой доле строк (pm10 заполнен у ~2%).
- Различие уровней между провайдерами (медиана: AirGradient 53.7, AirNow 15.5, Clarity 14.5) показывается в ноутбуке и Методологии как ограничение, а не скрывается.
- Районов в `locations_*.csv` нет: Q2 делается по станциям и сетке координат.
- **Итог Task 2 (реальные данные):** правило `pm25 > pm10` не применяется (оно затронуло бы 33% строк с pm10: калибровки AirGradient разные). Порядок чистки: пустые → дубликаты → залипание (≥ 12 одинаковых значений подряд, `FLATLINE_HOURS`) → нули/отрицательные → выше `PM25_MAX = 500`. 544 943 → 441 697 строк, станций 146 → 145. У AirNow 8876 после чистки остаётся ≈ 3,6 тыс. часов в 2021 и 2022 (остальное было заполненными пропусками), 7–8 тыс. в 2023–2025. `load_raw(measurements: Path)` читает только `air_quality_data.csv` (имя, координаты и провайдер уже в нём); сигнатура в Task 2 выше устарела.
- **Из grading guide (`SDS311_Final_Project_Grading_Guide`):** сдаётся ровно **один** ноутбук в zip с данными; обязательны разделы questions, data description, cleaning, analysis, charts, **conclusions, sources**; в sources указать все источники данных, внешний код и **использованные AI-инструменты** (Claude). Поэтому: (1) в Task 6–7 добавить разделы «Conclusions» и «Sources & AI disclosure»; (2) итоговый ноутбук должен быть самодостаточным: `scripts/build_notebook.py` встраивает исходный код функций из `src/pm25/` прямо в ячейки, чтобы проверяющий видел код очистки в самом файле и не зависел от папки `src/`.
- Погода запрашивается у Open-Meteo в UTC и переводится в Asia/Almaty на нашей стороне (иначе на переходе UTC+6 → UTC+5 появляется неоднозначный час и теряется строка). Итог: 50 664 часа, пропусков нет.

- **Итог Phase A (2026-12-05):** ноутбук собран и выполняется целиком (≈ 10 с) через `scripts/build_notebook.py --execute`; 46 тестов проходят. Модель (Task 8): тест 2025-01-01 … 2025-11-12 (311 дней); MAE 8.76 у persistence, 7.23 у модели A (−17.5%), 6.53 у модели B (−25.5%). Реализация отличается от плана: вход `make_features` — `ref_daily` со столбцом `pm25`; дополнительно `tune_gbm`, `exceedance_scores`; `FEATURE_LABELS` лежат в `constants.py`; SHAP-таблица и прогнозы теста сохраняются в `data/processed/` самим ноутбуком.

- **Phase B пересобрана (2026-12-05, по просьбе команды «сделать намного красивее»):** Streamlit заменён статическим сайтом `web/` (HTML/CSS/JS, ECharts, MapLibre), тёмная тема «ночной смог»: canvas-hero с симулятором дымки над горами, счётчики, полярная диаграмма года, календарь, 3D-карта станций с проигрыванием по месяцам, лучшие часы, SHAP, сигареты, прогноз в браузере (экспорт деревьев GBM в JSON; тест сверяет с sklearn) с живой погодой Open-Meteo. Данные: `scripts/build_web_data.py`. Деплой: GitHub Pages, ветка `gh-pages` (`scripts/deploy_site.sh`), так как у токена gh нет права `workflow`. Живой адрес: https://bakytbekasyl78-ux.github.io/almaty-pm25/ (записан в `results.json` → `site.url`). Tasks 10–18 в прежнем виде (Streamlit, AppTest, Streamlit secrets) больше не актуальны; ключ OpenAQ не используется (ключ в браузере был бы публичным), сегодняшний PM2.5 задаётся ползунком — честно подписано на странице.

## Global Constraints

- Ноутбук называется ровно `SDS311_Project_GroupName.ipynb` (`GroupName` заменить на реальное имя группы, см. «Открытые вопросы»); проходит Restart & Run All без ошибок; сдаётся одним zip вместе с данными.
- Только относительные пути; `SEED = 42`; `requirements.txt`; никаких запросов к живым API из ноутбука. Всё из интернета сначала сохраняется в `data/`, потом читается оттуда.
- Время UTC → `Asia/Almaty`. Погода: Open-Meteo Historical Weather API, почасово, центр Алматы, сохраняется в `data/raw/weather_almaty.csv`. Параметры API сверять по документации (Context7), не по памяти.
- Нормы ВОЗ 2021: годовая 5 µg/m³, суточная 15 µg/m³ (подтвердить по источнику и сослаться).
- Модель работает на наших данных, без сторонних платных сервисов, бесплатная.
- Единый источник чисел — `results.json`; сайт, слайды, видео и QA числа не набирают вручную.
- Корреляция ≠ причинность (оговорка на графиках погоды). Сайт: «по историческим данным», не медицинский совет; сигарета — «приблизительная оценка, не медицинская» (правило Berkeley Earth ≈ 22 µg/m³ за сутки ≈ 1 сигарета, источник проверить и сослаться).
- Ключи и секреты не попадают в репозиторий и ноутбук: OpenAQ-ключ только в Streamlit secrets. Интерфейс сайта английский и удобный на телефоне.
- QR: библиотека `segno`, коррекция ошибок H, высокий контраст, SVG и PNG, короткая ссылка текстом под кодом; делаем только когда URL сайта окончательный.
- Видео: сначала черновик 30 fps на низком качестве; 60 fps / 2K только после подтверждения пользователем в чате.
- Презентация: 10 слайдов, 10 мин + 2 мин вопросов, говорят все; `slides/QA.md` с 15 вопросами.
- Пользователям команды: после каждой задачи короткое объяснение «что и зачем» по-русски; код простой, с комментариями.

## Review Focus

Входы и условия, которые план и спека прямо не называют, но которые вероятнее всего сломают результат (тест каждой строки добавлен в задачу-владельца):

1. **Переход Казахстана на единый пояс UTC+5 (1 марта 2024) и неполные сутки.** Один локальный день может иметь 23 или 25 часов, а сутки с дырами не должны давать среднее. Ожидание: среднее считается только при `n_hours >= MIN_HOURS_PER_DAY`. → Task 3.
2. **Станции с короткой историей или дырами искажают городское среднее.** Ожидание: городской день считается только при `n_stations >= 3`; станция с малым покрытием не тянет среднее. → Task 3.
3. **Сбойные показания датчика:** отрицательные, нереально большие, залипшие (одно и то же значение много часов), `pm25 > pm10`. Ожидание: удаляются и попадают в cleaning log с причиной. → Task 2.
4. **Недоступный или пустой ответ API на странице онлайн-прогноза.** Ожидание: баннер + последние доступные данные, страница не падает, ключ не светится. → Task 17.
5. **Пустой выбор на сайте** (станция без данных в выбранном сезоне, день без замеров в календаре). Ожидание: понятное сообщение, а в календаре пропуск, а не нулевой цвет. → Tasks 13, 14.

---

## Структура файлов

```
src/pm25/constants.py    константы (часовой пояс, seed, нормы ВОЗ, пороги)
src/pm25/cleaning.py     load_raw, clean_hourly (+ cleaning log)
src/pm25/aggregate.py    часовые → суточные по станции → городские сутки
src/pm25/weather.py      разбор ответа Open-Meteo, часовая → суточная погода
src/pm25/analysis.py     профили, доля превышений, Spearman, сезоны
src/pm25/model.py        признаки, разбиение по времени, baseline, GBM, метрики
src/pm25/results.py      чтение/запись results.json
scripts/fetch_weather.py          единственный сетевой скрипт для погоды → data/raw
scripts/build_site_data.py        data/processed → site/data/ (маленькие файлы, SHAP)
scripts/make_qr.py                QR (SVG+PNG)
scripts/check_release.py          финальные проверки
scripts/make_submission.py        сборка zip
notebooks/SDS311_Project_GroupName.py   исходник ноутбука (percent), ipynb собирается из него
site/app.py, site/pages/*.py, site/lib/*.py, site/data/
video/  slides/  tests/  docs/
```

---

## Phase A — Ноутбук (75 баллов)

### Task 0: Каркас проекта

**Files:**
- Create: `requirements.txt`, `requirements-dev.txt`, `.gitignore`, `README.md`, `pytest.ini`, `src/pm25/__init__.py`, `src/pm25/constants.py`, `tests/test_constants.py`
- Create dirs: `data/raw`, `data/processed`, `notebooks`, `site`, `video`, `slides`, `scripts`

**Interfaces:**
- Produces (`constants.py`): `TZ="Asia/Almaty"`, `SEED=42`, `WHO_ANNUAL=5.0`, `WHO_DAILY=15.0`, `UG_PER_CIGARETTE_DAY=22.0`, `HEATING_MONTHS=(10,11,12,1,2,3)`, `MIN_HOURS_PER_DAY=18`, `MIN_STATIONS_PER_DAY=3`, `PM25_MAX=1000.0` (уточняется в Task 2), `LAT=43.238`, `LON=76.945`, `TRAIN_END="2023-12-31"`, `VAL_END="2024-12-31"` (уточняются в Task 8 после просмотра покрытия).

- [ ] **Step 1: Тест** `test_constants_values`: утверждает `WHO_DAILY == 15.0`, `WHO_ANNUAL == 5.0`, `TZ == "Asia/Almaty"`, `SEED == 42`.
- [ ] **Step 2:** `python3 -m pytest tests/test_constants.py -v` → FAIL (нет модуля).
- [ ] **Step 3:** Создать venv `.venv` (Python 3.13; если `shap`/`numba` не ставятся, взять 3.12), написать `constants.py`, `requirements.txt` (pandas, numpy, scipy, scikit-learn, matplotlib, plotly, shap, joblib, pyarrow, requests, streamlit, ipykernel), `requirements-dev.txt` (pytest, jupytext, nbconvert, segno, opencv-python-headless, python-pptx, playwright), `pytest.ini` (`pythonpath = src`, маркер `slow`), `.gitignore` (`.venv`, `data/raw/`, `dist/`, `*.mp4`, `.streamlit/secrets.toml`). Установить, затем заморозить версии в `requirements.txt`.
- [ ] **Step 4:** `python3 -m pytest -v` → PASS; `python3 -c "import shap, sklearn, streamlit"` без ошибок.
- [ ] **Step 5: Commit** (`git init` локально, `git add -A`, `chore: project scaffold`). Push на GitHub не делать (см. Task 18).

### Task 1: Данные: сырой датасет и погода

**Files:**
- Create: `scripts/fetch_weather.py`, `src/pm25/weather.py` (только `parse_open_meteo`), `tests/test_weather_parse.py`, `docs/data-notes.md`
- Data: `data/raw/air_quality_data.csv`, `data/raw/locations_air_gradient.csv`, `data/raw/locations_else.csv`, `data/raw/weather_almaty.csv`

**Interfaces:**
- Produces: `parse_open_meteo(payload: dict) -> pd.DataFrame` со столбцами `ts` (tz-aware `Asia/Almaty`), `w_temp_c`, `w_rh`, `w_wind_ms`, `w_wind_dir`, `w_precip_mm`, `w_pressure_hpa`.

- [ ] **Step 1: Тест** `test_parse_open_meteo_columns_and_tz`: на мини-словаре из 3 часов (в формате `{"hourly": {"time": [...], "temperature_2m": [...], ...}}`) проверяет имена столбцов, 3 строки, tz `Asia/Almaty`.
- [ ] **Step 2:** запустить → FAIL.
- [ ] **Step 3:** Сверить параметры архивного API Open-Meteo (переменные, `timezone`, единицы ветра в м/с, лимиты и условия использования) через Context7, затем реализовать `parse_open_meteo` и `scripts/fetch_weather.py` (запрос 2020-04-09 … 2026-01-10 по `LAT/LON`, при необходимости кусками по году, запись `data/raw/weather_almaty.csv`).
- [ ] **Step 4:** тест PASS; запустить скрипт; проверить число строк (≈ 24 × число дней) и отсутствие дыр.
- [ ] **Step 5: Датасет Kaggle `fichka/almaty-air-quality-history`.** Скачивание требует аккаунта Kaggle (токен или ручная загрузка). **Блокер: нужно действие пользователя**, Claude сам не создаёт аккаунт и не вводит токен; файлы кладутся в `data/raw/` либо пользователь даёт явное разрешение на скачивание через его токен (названия файлов и источник указать в запросе).
- [ ] **Step 6:** Изучить файлы (столбцы, типы, диапазон времени, число станций, доля пропусков, колонка типа станции/источника) и записать в `docs/data-notes.md`: реальные имена столбцов, соответствие каноническим именам (Task 2), что нашлось про районы в `locations_*.csv`.
- [ ] **Step 7: Commit** (`data/raw` в git не идёт).

### Task 2: Загрузка и очистка с cleaning log

**Files:**
- Create: `src/pm25/cleaning.py`, `tests/test_cleaning.py`
- Modify: `src/pm25/constants.py` (финальный `PM25_MAX`, `FLATLINE_HOURS`)

**Interfaces:**
- Consumes: реальные имена столбцов из `docs/data-notes.md`.
- Produces:
  - `load_raw(measurements: Path, locations: list[Path]) -> pd.DataFrame` со столбцами `station_id:str, ts (tz Asia/Almaty), pm25, pm10, pm1, temp_c, rh, source ("airgradient"|"other"), lat, lon, name`.
  - `clean_hourly(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]`: очищенная таблица и `cleaning_log` со столбцами `step, reason, rows_removed, stations_removed, rows_after, stations_after`.

- [ ] **Step 1: Тесты** на синтетических данных: `test_load_converts_utc_to_almaty` (UTC 00:00 → +06:00 до 2024-03-01 и +05:00 после, проверка обеих сторон границы); `test_negative_pm25_removed`; `test_above_pm25_max_removed`; `test_flatline_removed` (≥ `FLATLINE_HOURS` одинаковых ненулевых значений подряд у станции); `test_pm25_above_pm10_removed`; `test_duplicates_removed`; `test_log_rows_add_up` (`rows_after` предыдущего шага − `rows_removed` = `rows_after` шага).
- [ ] **Step 2:** запустить → FAIL.
- [ ] **Step 3:** Реализовать обе функции. Порядок шагов: дубликаты → пустой PM2.5 → отрицательные → выше `PM25_MAX` → залипшие → `pm25 > pm10`. Пороги выбрать по распределениям из Task 1 и обосновать в `docs/data-notes.md`. Станции AirGradient и остальные разделить столбцом `source`; решение, использовать ли обе группы вместе, принять по сравнению их распределений и записать там же.
- [ ] **Step 4:** `python3 -m pytest tests/test_cleaning.py -v` → PASS; прогнать на реальных данных, посмотреть cleaning log глазами.
- [ ] **Step 5: Commit** `feat: load and clean hourly data with cleaning log`.

### Task 3: Суточная агрегация и городской ряд

**Files:**
- Create: `src/pm25/aggregate.py`, `tests/test_aggregate.py`

**Interfaces:**
- Consumes: очищенный `df` из Task 2.
- Produces:
  - `hourly_to_station_daily(df: pd.DataFrame, min_hours: int = MIN_HOURS_PER_DAY) -> pd.DataFrame[station_id, date, pm25_mean, n_hours]`
  - `station_daily_to_city_daily(sd: pd.DataFrame, min_stations: int = MIN_STATIONS_PER_DAY) -> pd.DataFrame[date, pm25_city, n_stations]`

- [ ] **Step 1: Тесты:** `test_day_with_17_hours_dropped_18_kept`; `test_local_day_boundary_uses_almaty_time` (замер в 23:30 локального времени относится к своему локальному дню, а не к дню UTC); `test_day_across_utc5_shift_has_correct_hours` (сутки 2024-03-01 не ломают расчёт); `test_city_day_needs_three_stations`; `test_city_mean_is_mean_of_station_means` (станция с 24 часами и станция с 18 весят одинаково).
- [ ] **Step 2:** → FAIL. **Step 3:** реализовать (`date` — локальная календарная дата). **Step 4:** → PASS; сохранить `data/processed/station_daily.parquet` и `city_daily.parquet` из ноутбука позже (Task 6). **Step 5: Commit** `feat: daily aggregation`.

### Task 4: Погода по суткам и results.json

**Files:**
- Modify: `src/pm25/weather.py` (добавить `weather_hourly_to_daily`)
- Create: `src/pm25/results.py`, `tests/test_weather_daily.py`, `tests/test_results.py`

**Interfaces:**
- Produces:
  - `weather_hourly_to_daily(w: pd.DataFrame) -> pd.DataFrame[date, w_temp_c, w_rh, w_wind_ms, w_wind_sin, w_wind_cos, w_precip_mm (сумма), w_pressure_hpa]`
  - `update_results(path: Path, section: str, values: dict) -> None` (сливает в существующий json, другие секции не трогает), `load_results(path: Path) -> dict`

- [ ] **Step 1: Тесты:** `test_wind_dir_becomes_sin_cos` (север и юг дают противоположные `cos`); `test_precip_is_summed_not_averaged`; `test_join_keeps_row_count` (merge с городским рядом по `date` не меняет число строк, а пропуски погоды выявляются); `test_update_results_merges_sections`; `test_update_results_creates_file`.
- [ ] **Step 2:** → FAIL. **Step 3:** реализовать (направление ветра усреднять через sin/cos, не как угол). **Step 4:** → PASS. **Step 5: Commit** `feat: daily weather and results.json helpers`.

Разделы `results.json` (на них опираются Tasks 10–23): `data` (`n_stations_raw`, `n_stations_used`, `n_rows_raw`, `n_rows_clean`, `period_start`, `period_end`), `exceedance` (`share_days_above_who_daily`, `annual_mean_by_year`, `heating_mean`, `nonheating_mean`), `hours` (`worst_hour`, `best_hour`), `stations` (`worst`, `best`), `weather` (`spearman` словарь признак → rho), `model` (`baseline_mae`, `model_mae`, `model_rmse`, `r2`, `skill`, `test_start`, `test_end`, `n_test_days`, то же для варианта без погоды на завтра, `variant_no_future_weather`), `site` (`url`).

### Task 5: Аналитические функции

**Files:**
- Create: `src/pm25/analysis.py`, `tests/test_analysis.py`

**Interfaces:**
- Produces:
  - `exceedance_share(values: pd.Series, threshold: float) -> float` (доля наблюдений строго выше порога, NaN игнорируются)
  - `season_of(month: int) -> str` (`"heating"` если месяц в `HEATING_MONTHS`, иначе `"non-heating"`)
  - `profile(df: pd.DataFrame, ts_col: str, value_col: str, by: str) -> pd.DataFrame[by, mean, median, n]`, `by ∈ {"hour","dow","month","season"}`
  - `spearman_table(df: pd.DataFrame, target: str, cols: list[str]) -> pd.DataFrame[feature, rho, p, n]` (пары с NaN отбрасываются попарно)

- [ ] **Step 1: Тесты:** `test_exceedance_share_known_values` (`[10,20,30]`, порог 15 → 2/3); `test_exceedance_ignores_nan`; `test_season_of_boundaries` (месяц 10 → heating, 4 → non-heating); `test_profile_by_hour_has_24_rows`; `test_spearman_perfect_monotone_gives_one`; `test_spearman_nan_pairs_dropped`.
- [ ] **Step 2:** → FAIL. **Step 3:** реализовать. Границы отопительного сезона подтвердить источником (для Методологии), пока месяцы из `constants.py`. **Step 4:** → PASS. **Step 5: Commit** `feat: analysis helpers`.

### Task 6: Ноутбук, часть 1: вопросы, данные, очистка

**Files:**
- Create: `notebooks/SDS311_Project_GroupName.py` (percent-формат), `scripts/run_notebook.sh` (jupytext → ipynb → `nbconvert --execute`, пишет время выполнения)
- Create: `tests/test_notebook_runs.py` (маркер `slow`)

- [ ] **Step 1: Тест** `test_notebook_executes_cleanly` (`@pytest.mark.slow`): запускает `scripts/run_notebook.sh`, проверяет код возврата 0 и что в ipynb нет ячеек с `output_type == "error"`.
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** Написать разделы: название и команда; Q1–Q4 из PLAN.docx (формулировки уточнить с командой); описание данных (источник, период, станции, столбцы, лицензия MIT); очистка с выводом `cleaning_log`; график «до и после» одним рисунком; сохранение `data/processed/*.parquet`; запись `data`-секции в `results.json`. Каждый блок: markdown «что и зачем», затем код. Пути относительные.
- [ ] **Step 4:** `python3 -m pytest tests/test_notebook_runs.py -m slow -v` → PASS; открыть графики глазами, сверить числа cleaning log с Task 2.
- [ ] **Step 5: Commit** `feat: notebook part 1`.

### Task 7: Ноутбук, часть 2: анализ Q1–Q3

**Files:**
- Modify: `notebooks/SDS311_Project_GroupName.py`

- [ ] **Step 1:** Тест уже есть (Task 6): расширенный ноутбук обязан проходить. Добавить в `tests/test_notebook_runs.py` проверку `test_results_json_has_analysis_sections`: после запуска в `results.json` есть `exceedance`, `hours`, `stations`, `weather` со всеми ключами из Task 4.
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** Q1: сезонность (по месяцам и отопительному сезону), часы суток, дни недели, доля дней выше 15 µg/m³, сравнение годового среднего с 5 µg/m³; календарь «день × год». Q2: средние по станциям и карта (районы, только если в `locations_*.csv` есть поле района, иначе сетка по координатам; решить по `docs/data-notes.md`). Q3: Spearman PM2.5 с погодой, график, оговорка «корреляция не причинность». Каждый график: заголовок, подписи осей с единицами, линия нормы ВОЗ, вывод одной фразой под графиком. Числа писать через `update_results`.
- [ ] **Step 4:** тест PASS; просмотреть все графики; проверить, что ось Y не обрезана и пропуски не показаны как нули.
- [ ] **Step 5: Commit** `feat: notebook analysis Q1-Q3`.

### Task 8: Модель прогноза и ноутбук, часть 3 (Q4)

**Files:**
- Create: `src/pm25/model.py`, `tests/test_model.py`
- Modify: `notebooks/SDS311_Project_GroupName.py`

**Interfaces:**
- Consumes: `city_daily` + суточная погода (Tasks 3–4).
- Produces:
  - `make_features(city: pd.DataFrame, next_day_weather: bool) -> tuple[pd.DataFrame, pd.Series]`: индекс `date` = день `t`; признаки `pm25_lag0`, `pm25_lag1`, `pm25_lag2`, `pm25_lag6`, `pm25_roll7`, погода дня `t`, при `next_day_weather=True` ещё погода дня `t+1` с префиксом `next_`, `month_sin`, `month_cos`, `is_heating`; цель `y` = `pm25_city` дня `t+1`
  - `temporal_split(X, y) -> dict[str, tuple[pd.DataFrame, pd.Series]]` с ключами `train`/`val`/`test` по `TRAIN_END`/`VAL_END`
  - `persistence_forecast(X: pd.DataFrame) -> pd.Series` (= `pm25_lag0`)
  - `fit_gbm(X_train, y_train, seed: int = SEED) -> GradientBoostingRegressor`
  - `evaluate(y_true, y_pred) -> dict` с ключами `mae`, `rmse`, `r2`
  - `skill_vs_baseline(model_mae: float, baseline_mae: float) -> float` (= `1 − model_mae / baseline_mae`)
  - `save_model(model, feature_names, path: Path)`, `load_model(path: Path)`

- [ ] **Step 1: Тесты:** `test_features_do_not_use_future_target` (изменение `pm25_city` за день `t+2` и позже не меняет признаки строки `t`); `test_target_is_next_day` ; `test_split_is_chronological_and_disjoint` (max даты train < min даты val < min даты test); `test_persistence_equals_lag0`; `test_skill_zero_when_equal`; `test_fit_gbm_is_deterministic_with_seed` (два обучения дают одинаковые прогнозы); `test_features_without_next_weather_have_no_next_columns`.
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** Реализовать. Перед фиксацией `TRAIN_END`/`VAL_END` посмотреть покрытие по годам; тестовый период должен включать полный отопительный сезон. Настройку гиперпараметров делать только на `val`; `test` трогать один раз. Считать два варианта: A без погоды на завтра (честный по данным) и B с погодой на завтра (на сайте её даёт прогноз Open-Meteo; в Методологии оговорить, что в обучении там реанализ, а не прогноз).
- [ ] **Step 4:** Ноутбук: раздел Q4 с таблицей MAE/RMSE/R² для baseline, варианта A и B, графиком «факт vs прогноз» на тесте, важностью признаков и SHAP summary; запись секции `model` в `results.json`; сохранение модели в `data/processed/model_B.joblib`. Тесты → PASS, ноутбук проходит.
- [ ] **Step 5: Commit** `feat: forecast model and notebook Q4`.

### Task 9: Финальная вычитка ноутбука

- [ ] **Step 1:** Чистое окружение: новый venv из `requirements.txt`, `scripts/run_notebook.sh`, записать время выполнения в `README.md`.
- [ ] **Step 2:** Проверить по списку из PLAN.docx раздел 8: подписи и единицы на всех графиках, интерпретации, относительные пути (`grep -n "/Users" notebooks/*.py` пусто), seed, нет секретов.
- [ ] **Step 3:** Переименовать `GroupName` на реальное название группы (когда пользователь назовёт). **Commit** `docs: notebook final pass`.

---

## Phase B — Сайт (Streamlit)

### Task 10: Сборка данных для сайта

**Files:**
- Create: `scripts/build_site_data.py`, `tests/test_build_site_data.py`
- Output: `site/data/stations.parquet`, `hourly_profile.parquet`, `monthly_station.parquet`, `calendar_daily.parquet`, `advice_profiles.parquet`, `shap_summary.csv`, `model_metrics.json`, `model_B.joblib`

**Interfaces:**
- Consumes: `data/processed/*`, `results.json`, модель из Task 8.
- Produces (схемы): `stations` = `station_id, name, lat, lon`; `monthly_station` = `station_id, month (YYYY-MM), hour, pm25_mean`; `calendar_daily` = `date, pm25_city, n_stations`; `advice_profiles` = `station_id, season, hour, pm25_mean, n`; `shap_summary` = `feature, mean_abs_shap`.

- [ ] **Step 1: Тесты:** `test_site_data_total_size_under_limit` (сумма файлов < 15 MB); `test_expected_files_and_columns_exist`; `test_no_nan_in_station_coordinates`.
- [ ] **Step 2:** → FAIL. **Step 3:** реализовать скрипт (детерминированный, без сети). **Step 4:** запустить, тесты PASS. **Step 5: Commit** `feat: site data build`.

### Task 11: Каркас сайта, `lib` и страница Methodology

**Files:**
- Create: `site/app.py`, `site/lib/who.py`, `site/lib/cigarette.py`, `site/lib/data.py`, `site/pages/7_Methodology.py`, `tests/test_site_lib.py`, `tests/test_site_smoke.py`, `.streamlit/config.toml`

**Interfaces:**
- Produces:
  - `who.level(pm25: float) -> str` (`"Within WHO daily guideline"` если ≤ 15, иначе выше), `who.color(pm25: float) -> str` (единая шкала для всех страниц)
  - `cigarette.equivalent(pm25_daily: float) -> float` (`pm25_daily / UG_PER_CIGARETTE_DAY`)
  - `data.load(name: str) -> pd.DataFrame` (читает из `site/data/`, кэшируется `st.cache_data`)

- [ ] **Step 1: Тесты:** `test_cigarette_22_is_one`; `test_cigarette_zero_is_zero`; `test_who_level_at_threshold` (15.0 в норме, 15.1 выше); `test_app_starts_without_exception` (Streamlit `AppTest` из `site/app.py`; точный API проверить по документации через Context7).
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать; главная страница с ключевыми числами из `results.json`; Methodology: источники, ограничения, ссылка на ноутбук и состав команды. Определиться со структурой страниц (`pages/` или `st.navigation`) по актуальной документации.
- [ ] **Step 4:** PASS; `streamlit run site/app.py`, скриншот в мобильной ширине 375 px (resize браузерной панели) и десктопе.
- [ ] **Step 5: Commit** `feat: site shell and methodology`.

### Task 12: Карта с ползунком времени

**Files:** Create `site/pages/1_Map.py`, `site/lib/maps.py`; tests in `tests/test_site_lib.py`.

**Interfaces:**
- Produces: `maps.filter_map(df: pd.DataFrame, month: str, hour: int | None) -> pd.DataFrame` (hour `None` — среднее по всем часам).

- [ ] **Step 1: Тесты:** `test_filter_map_by_month_and_hour`; `test_filter_map_hour_none_averages_hours`; `test_filter_map_unknown_month_returns_empty`.
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать; страница: ползунок по месяцам (`select_slider`), переключатель часа суток, цвет по `who.color`, единая шкала, подпись отметки ВОЗ 15; пустой результат → сообщение. Тайлы карты без токенов (проверить по документации Plotly/pydeck).
- [ ] **Step 4:** тесты PASS, `AppTest` страницы без исключений, скриншот (моб. и десктоп) смотреть глазами. **Step 5: Commit** `feat: site map page`.

### Task 13: Календарь смога

**Files:** Create `site/pages/2_Smog_Calendar.py`, `site/lib/calendar.py`.

**Interfaces:**
- Produces: `calendar.to_grid(daily: pd.DataFrame, year: int) -> pd.DataFrame` (индекс — месяц, столбцы — день месяца, значения — `pm25_city`, `NaN` для дней без данных).

- [ ] **Step 1: Тесты:** `test_missing_day_is_nan_not_zero`; `test_grid_shape_12_by_31`; `test_invalid_calendar_days_are_nan` (31 февраля).
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать; тепловая карта «день × год»; легенда по шкале ВОЗ; под графиком текст, по каким станциям считается (число станций из `n_stations`). Пропуски отдельным нейтральным цветом.
- [ ] **Step 4:** PASS + скриншот. **Step 5: Commit** `feat: site smog calendar`.

### Task 14: Практичный совет

**Files:** Create `site/pages/3_Best_Hours.py`, `site/lib/advice.py`.

**Interfaces:**
- Produces: `advice.best_worst_hours(profiles: pd.DataFrame, station_id: str, season: str, k: int = 3) -> dict | None` с ключами `best` и `worst` (списки часов) и `mean_by_hour`; `None`, если у станции нет данных за сезон.

- [ ] **Step 1: Тесты:** `test_best_hours_are_lowest_means`; `test_worst_hours_are_highest_means`; `test_returns_none_when_no_data_for_season`; `test_k_larger_than_available_hours`.
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать; страница: выбор станции и сезона (heating/non-heating), результат, график среднего по часам; обязательная формулировка «Based on historical data, not medical advice».
- [ ] **Step 4:** PASS + скриншот; выбрать станцию без данных в сезоне, увидеть сообщение, не ошибку. **Step 5: Commit** `feat: site best hours page`.

### Task 15: «Почему» (SHAP) и «Сигаретный эквивалент»

**Files:** Create `site/pages/4_Why.py`, `site/pages/5_Cigarettes.py`.

- [ ] **Step 1: Тест** `test_pages_run_without_exception` для обеих страниц (`AppTest`) и `test_why_page_lists_every_shap_feature` (каждая строка `shap_summary.csv` отображена с понятным английским названием из словаря `FEATURE_LABELS` в `site/lib/data.py`).
- [ ] **Step 2:** → FAIL. **Step 3:** «Почему»: столбчатая диаграмма mean |SHAP|, подписи простым языком («Yesterday's PM2.5», «Temperature»…), абзац «что это значит», оговорка про причинность. «Сигареты»: выбор станции/сезона или ввод значения → `cigarette.equivalent`, пометка «rough estimate, not medical», ссылка на Berkeley Earth (после проверки источника).
- [ ] **Step 4:** PASS + скриншоты. **Step 5: Commit** `feat: site why and cigarette pages`.

### Task 16: (резерв) Объединённая визуальная полировка

Пропускается, если Tasks 11–15 выглядят хорошо. Если нет: единый стиль (шрифты, отступы, цвета через `.streamlit/config.toml`), проверка на 375 px.

### Task 17: Прогноз на завтра онлайн

**Files:** Create `site/pages/6_Forecast.py`, `site/lib/forecast.py`, `tests/test_forecast.py`.

**Interfaces:**
- Produces:
  - `forecast.fetch_latest(api_key: str | None, fetcher=requests.get) -> pd.DataFrame | None` (последние почасовые PM2.5 по станциям Алматы; `None` при ошибке/пустом ответе/нет ключа)
  - `forecast.predict_tomorrow(latest: pd.DataFrame, weather_forecast: pd.DataFrame, model, feature_names) -> float`
  - `forecast.load_or_fallback(...) -> tuple[pd.DataFrame, bool]` (данные и флаг `is_fallback`; при `True` — последние данные из `site/data/`)

- [ ] **Step 1: Тесты** с подменой `fetcher`: `test_fetch_returns_none_on_http_error`; `test_fetch_returns_none_on_empty_results`; `test_fetch_returns_none_without_key`; `test_fallback_flag_true_when_api_down`; `test_api_key_never_in_error_message`; `test_predict_tomorrow_returns_float`.
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** Реализовать. Сверить OpenAQ API v3 (эндпоинты, заголовок ключа `X-API-Key`, лимиты, получение бесплатного ключа) и прогнозный API Open-Meteo по документации через Context7. Ключ читать только из `st.secrets`; локально — `.streamlit/secrets.toml` (в `.gitignore`). Страница: прогноз, баннер при fallback, реальная точность модели на тесте из `model_metrics.json` (MAE и выигрыш у baseline из `results.json`).
- [ ] **Step 4:** тесты PASS; ручная проверка с отключённой сетью и с неверным ключом. **Блокер: бесплатный ключ OpenAQ создаёт пользователь**, Claude его не регистрирует и не вводит. **Step 5: Commit** `feat: online forecast page with fallback`.

### Task 18: Деплой на Streamlit Community Cloud

- [ ] **Step 1:** Проверить по документации Community Cloud: путь к `requirements.txt`, версия Python, secrets. Убедиться, что в репозитории нет `data/raw`, секретов, больших файлов.
- [ ] **Step 2: Нужно подтверждение пользователя:** создание GitHub-репозитория, push и публикация приложения это внешние действия. Команда называет аккаунт/репозиторий и разрешает; ключ OpenAQ пользователь вставляет в Secrets сам.
- [ ] **Step 3:** После деплоя: открыть URL с телефона и десктопа, пройти все страницы, записать финальный URL в `results.json` (`site.url`) и `README.md`. URL после этого не менять.
- [ ] **Step 4: Commit** `docs: record final site url`.

---

## Phase C — QR

### Task 19: QR-код

**Files:** Create `scripts/make_qr.py`, `tests/test_qr.py`; output `slides/assets/qr.svg`, `slides/assets/qr.png`.

**Interfaces:**
- Produces: `make_qr(url: str, out_dir: Path) -> tuple[Path, Path]` (пути SVG и PNG; error correction `H`).

- [ ] **Step 1: Тесты:** `test_png_decodes_to_url` (декодирование через OpenCV `QRCodeDetector` возвращает исходный URL); `test_svg_exists_and_nonempty`; `test_error_level_is_h` (проверка параметра через объект `segno`).
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать на `segno`, параметры (`error="h"`, масштаб, quiet zone) сверить по документации. Читать URL из `results.json` (`site.url`). Короткая ссылка текстом задаётся в слайдах (Task 22).
- [ ] **Step 4:** PASS. **Ручная проверка:** пользователь сканирует с телефона с 1–2 м с экрана монитора. **Step 5: Commit** `feat: qr code`.

---

## Phase D — Видео

Интерпретация «интерактивное видео»: обычный `.mp4` с экскурсией по живому сайту (кликабельность не обещаем). Подтвердить у пользователя до Task 20.

### Task 20: Черновик видео (30 fps, низкое качество)

**Files:** Create `video/storyboard.md`, `video/capture_site.py`, `video/` (проект Remotion/HyperFrames), `scripts/probe_video.py`, `tests/test_probe_video.py`.

**Interfaces:**
- Produces: `probe_video(path: Path) -> dict` с ключами `width`, `height`, `fps` (через `ffprobe`).

- [ ] **Step 1: Тест** `test_probe_video_reads_fps_and_size` на коротком видео, созданном `ffmpeg` в `tmp_path` (1280×720, 30 fps).
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать `probe_video`. Загрузить скиллы `vizavi-motion:vizavi-motion` (основной), затем remotion/hyperframes по необходимости. Раскадровка: проблема → данные → карта → календарь → совет → «Почему» → прогноз → QR в конце; все числа из `results.json`. Съёмка сайта через Playwright (десктоп 1920×1080 и мобильный экран). Стиль чистый, единая палитра с сайтом, плавные переходы.
- [ ] **Step 4:** Отрендерить черновик 1280×720, 30 fps; `probe_video` подтверждает параметры; выгрузить несколько кадров через `ffmpeg` и посмотреть глазами. Показать пользователю, внести правки.
- [ ] **Step 5: Commit** (сам `.mp4` в git не идёт) `feat: video draft pipeline`.

### Task 21: Финальный рендер (60 fps, 2K)

- [ ] **Step 1: Только после явного «подтверждаю» от пользователя в чате.**
- [ ] **Step 2:** Рендер 2560×1440, 60 fps; `probe_video` проверяет параметры; просмотреть кадры, QR в конце сканируется с экрана.
- [ ] **Step 3:** Сверить числа в кадрах с `results.json`. Положить итог в `video/final/`.

---

## Phase E — Презентация и сдача

### Task 22: Слайды, QA.md, распределение ролей

**Files:** Create `slides/build_deck.py`, `slides/QA.md`, `slides/TEAM.md`, `tests/test_deck.py`; output `slides/SDS311_Almaty_PM25.pptx`, `slides/backup/` (скриншоты сайта).

**Interfaces:**
- Produces: `build_deck(results: dict, assets_dir: Path, out: Path) -> Path` (10 слайдов).

- [ ] **Step 1: Тесты:** `test_deck_has_ten_slides`; `test_first_and_last_slide_contain_qr_picture`; `test_deck_numbers_come_from_results` (строка с моделью MAE содержит значение из `results["model"]`).
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** Реализовать (использовать скилл pptx). Слайды: 1 титул + QR; 2 проблема; 3 данные; 4 очистка; 5 карта; 6 сезонность и часы; 7 погода; 8 модель и точность; 9 сайт (демо/скриншоты); 10 выводы, ограничения + QR. Под каждый слайд заметки для докладчика (≈1 мин). `QA.md`: 15 вопросов с ответами (очистка, разбиение по времени, метрики, SHAP, ограничения, выбор станций, утечка данных, почему не LSTM, честность погоды в обучении, и др.), все числа из `results.json`. `TEAM.md`: таблица «раздел → кто говорит → кто может объяснить код» (имена даёт команда).
- [ ] **Step 4:** PASS; прогон по таймеру (докладчик 10 мин); проверить запасной план без интернета (видео + скриншоты в `slides/backup/`).
- [ ] **Step 5: Commit** `feat: slides, QA and team split`.

### Task 23: Релиз-проверка и сборка zip

**Files:** Create `scripts/check_release.py`, `scripts/make_submission.py`, `tests/test_check_release.py`.

**Interfaces:**
- Produces: `check_release(root: Path) -> list[str]` (список проблем, пустой = ок); `make_submission(root: Path, group_name: str, out_dir: Path) -> Path` (zip с ноутбуком, `src/`, `requirements.txt`, данными).

- [ ] **Step 1: Тесты** на временных каталогах: `test_flags_wrong_notebook_name`; `test_flags_absolute_path_in_notebook` (`/Users/`); `test_flags_secret_pattern` (строка вида `api_key = "..."`); `test_flags_missing_results_keys`; `test_clean_project_has_no_problems`; `test_zip_contains_notebook_and_data`.
- [ ] **Step 2:** → FAIL. **Step 3:** Реализовать. `make_submission` печатает размеры файлов; ограничение размера сдачи узнать у преподавателя и сжать/отфильтровать данные при необходимости (решение с пользователем).
- [ ] **Step 4:** Все тесты (`pytest -v -m "slow or not slow"`) PASS; `check_release` даёт пустой список; запустить ноутбук в чистом окружении, записать время; открыть сайт с телефона, отсканировать QR.
- [ ] **Step 5: Commit** `chore: release checks and submission zip`.

---

## Self-Review (выполнено при составлении)

- **Покрытие спеки:** разделы 0, 2, 3 → Tasks 0–9; раздел 4 (6 «вау»-страниц + Methodology) → Tasks 10–18; раздел 5 → Task 19; раздел 6 → Tasks 20–21; раздел 7 → Task 22; раздел 8 → Tasks 9 и 23. Пробелы спеки (разделы 1 и 9, оборванная фраза про модель) закрыты решениями в шапке.
- **Согласованность имён:** каноничные столбцы (`station_id, ts, pm25, …`) определены в Task 2 и используются в Tasks 3, 5, 8, 10; `pm25_city`, `date`, `n_stations` едины в Tasks 3, 8, 10, 13; `variant_no_future_weather` и секции `results.json` перечислены один раз (Task 4).
- **Допущения, которые проверяются, а не принимаются:** имена столбцов датасета (Task 1), границы отопительного сезона (Task 5), сроки обучения/валидации/теста (Task 8), параметры Open-Meteo, OpenAQ v3, Streamlit, segno (Context7 в соответствующих задачах), правило Berkeley Earth и нормы ВОЗ (по источникам).

## Открытые вопросы (нужны от команды)

1. Реальное название группы (для `SDS311_Project_GroupName.ipynb`) и имена участников (для `TEAM.md`, Methodology).
2. Датасет Kaggle: положить файлы в `data/raw/` или дать разрешение скачать через ваш токен (Task 1).
3. GitHub-репозиторий и аккаунт Streamlit Community Cloud; ключ OpenAQ (Tasks 17–18).
4. Что значит «интерактивное видео» (см. Phase D) и лимит размера сдачи у преподавателя.
