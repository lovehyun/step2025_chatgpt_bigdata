# Ch14: Multi-Agent Automation (Baseline → Virtual Ops Extension)

You asked for a **story-first** lab structure:

1) **Baseline automation** (Collector → Cleaner → Analyzer → Reporter) on a fixed target site  
2) Then we **extend** the pipeline to simulate **virtual operations** (sales/restock → stock depletion → time-series KPIs)

---

## Run order

### A) Baseline (single run)
```bash
pip install -r requirements.txt
python ch14_0_Setup_init_state.py
python ch14_5_Runner_baseline_once.py
```

### B) Ops extension (generate 30 virtual days fast)
```bash
python ch14_10_Runner_simulate_30_days.py
```

---

## Story (what students should understand)

- We assume an automation job runs every 10 minutes.
- Each run increments `run_count` and maps to a page number:
  - `page_n = 1 + (run_count % 50)` → round-robin `page-1` to `page-50`
- Each run is recorded as **one virtual day**:
  - `virtual_day = START_DATE + run_count * 1 day`
- Baseline: even with a fixed site, we can automate daily ingestion → daily report.
- Ops extension: the site is fixed, so we **add virtual sales/restock** to create realistic time-series signals:
  - daily total sold, sold-out count, top sellers, and **stock depletion curves** for selected books.

---

## Output folders

- raw: `data/raw/VYYYY-MM-DD/page-N.html`
- curated: `data/curated/VYYYY-MM-DD/books.csv`
- feature:
  - `data/feature/history_daily.csv`
  - `data/feature/top_sellers.csv`
  - `data/feature/history_product_stock.csv`
- fig:
  - `fig/daily_total_sold.png`
  - `fig/daily_soldout_count.png`
  - `fig/stock_depletion_top3.png`
- report:
  - `report/VYYYY-MM-DD_report.md` (baseline)
  - `report/VYYYY-MM-DD_ops.md` (ops)

---

## Files (what each one teaches)

- `ch14_1_Collector_save_raw_html.py`  
  **Contract-first ingestion**: store raw HTML by virtual-day and page.

- `ch14_2_Cleaner_parse_to_curated_csv.py`  
  **Parsing + schema contract**: produce a stable curated CSV for downstream agents.

- `ch14_3_Analyzer_daily_kpi_and_basic_charts.py`  
  **KPI + charts**: create daily stats and simple distributions.

- `ch14_4_Reporter_write_daily_markdown.py`  
  **Narrative reporting**: write a short report grounded in KPIs.

- `ch14_6_InventoryEngine_stateful_sales_sim.py`  
  **Stateful simulation**: maintain inventory per product_url across virtual days.

- `ch14_7_Cleaner_ops_add_sales_and_stock.py`  
  **Ops data**: add sold_qty and update stock_qty using the inventory engine.

- `ch14_8_Analyzer_ops_timeseries_topN_and_depletion.py`  
  **Ops analytics**: time-series KPIs + top sellers + stock depletion curve (top-3).

- `ch14_9_Reporter_ops_markdown_summary.py`  
  **Ops summary**: what happened in the last 7 virtual days?

- `ch14_10_Runner_simulate_30_days.py`  
  **Automation mindset**: run the job 30 times to emulate 30 virtual days quickly.
