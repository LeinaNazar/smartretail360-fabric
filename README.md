# SmartRetail360 — From CSV to Trusted Sales Analytics in Microsoft Fabric

**Community learning lab | v1.0 | Dr. Leina Abdelgalil**

## Why this lab exists

A dashboard can look correct while silently counting duplicate or invalid records. This lab makes data quality observable before the reporting layer. It extends the retail analytics learning scenario with a new, small, deliberately imperfect dataset. It is an independent exercise, not the exact dataset or the recorded execution of the original conference demonstration.

**Learning outcomes**

- Ingest a synthetic sales CSV into a Fabric Lakehouse.
- Preserve source records and separate good and rejected data.
- Create typed, managed Delta tables with a reproducible quality gate.
- Aggregate monthly regional sales and reconcile row counts and revenue.
- Check the Gold layer using the SQL analytics endpoint before building a Power BI report.

## Architecture

```mermaid
flowchart LR
    A["Synthetic retail CSV<br/>22 source rows"] --> B["Bronze<br/>original source rows"]
    B --> Q{"Quality checks"}
    Q -->|"16 accepted"| S["Silver<br/>typed sales"]
    Q -->|"6 rejected"| R["Quarantine<br/>original rows + reasons"]
    S --> G["Gold<br/>8 month-region totals"]
    G --> E["SQL analytics endpoint<br/>reconcile"]
    E --> P["Power BI<br/>optional report"]
```

Text equivalent: CSV → Bronze → validation → Silver (valid) or quarantine (invalid); Silver → Gold → SQL verification → optional Power BI report.

## Files

| Path | Purpose |
|---|---|
| `data/retail_sales.csv` | 22 synthetic rows; six intentionally invalid |
| `notebooks/SmartRetail360_Quality_Gate.ipynb` | Fabric PySpark implementation; clear, unexecuted cells |
| `sql/validate_gold.sql` | Read-only SQL endpoint verification |
| `tests/verify_local.py` | Independent Python 3.9+ validation without Fabric dependencies |
| `expected/expected_results.json` | Reference row counts, revenue, rejection reasons and Gold totals |
| `expected/gold_month_region.csv` | Eight expected aggregate rows for easy comparison |
| `expected/local_test_output.txt` | Output captured from an actual local Python run |

## Data dictionary

| Column | Meaning | Quality rule |
|---|---|---|
| source_row_id | Identifier of each physical record | Required and unique; stop if invalid |
| order_line_id | Business sales-line key | Required; quarantine all occurrences of duplicated keys |
| order_date | Sales date | Strict YYYY-MM-DD and valid calendar date |
| region | City/region label | Non-blank |
| category | Product category | Non-blank |
| quantity | Number of units | Integer from 1 to 999999 |
| unit_price_sar | Price per unit in Saudi riyals | Positive price, up to 10 integer digits and two decimal places |

The dataset has no real person, customer identifier, or organization. City names are illustrative. Revenue is a gross line amount (quantity × unit price), excluding tax, discount, refunds, and returns. The sample explicitly excludes zero-price promotions and returns; a real business may need different policy.

## Run the lab in Fabric (approximately 20–30 minutes)

1. Sign in to [Microsoft Fabric](https://app.fabric.microsoft.com/). Use a workspace with an active Fabric capacity or eligible trial and permission to create and write lab items. Power BI Pro alone is not enough to run Spark Lakehouse workloads.
2. Create a new lab Lakehouse (for example `SmartRetail360Lab`) with schemas enabled. The default schema is `dbo`.
3. In the Lakehouse **Files** section, upload `data/retail_sales.csv` from this repository to the Files root, keeping its filename.
4. From the workspace select **Import > Notebook > From this computer**; import `notebooks/SmartRetail360_Quality_Gate.ipynb`. Alternatively create a PySpark Notebook and copy each cell. Attach `SmartRetail360Lab` and make it the default Lakehouse; check the Lakehouse explorer and the selected Spark runtime before running.
5. Use Fabric Runtime 2.0 (GA/default as documented at review time) or a supported runtime with compatible Spark SQL functions. Run the notebook cells sequentially. Keep `ALLOW_OVERWRITE_DEMO_TABLES = False` for the first run. It should create four Delta tables only after reconciliation checks pass. Never enable replacement on a production or shared table.
6. Check the notebook's rejection output and Gold preview. Refresh the Lakehouse explorer. Under Tables → dbo, verify the four table names listed below.
7. Open the Lakehouse's SQL analytics endpoint, wait for metadata synchronization if the tables are not visible, and run `sql/validate_gold.sql` as read-only queries. Compare counts and revenue with the expected results. Do not try to insert/update/delete Lakehouse Delta data through this endpoint.
8. Optional Power BI extension: Create a semantic model over `sr360_gold_month_region`, then a matrix with year_month and region, and a sum of revenue_sar. A card should show SAR 6,227.59 for the unfiltered sample. Choose the available connection/storage option deliberately; this repository does not create or benchmark Direct Lake, Import, or DirectQuery and does not contain a PBIX.

### Expected tables

| Table name | Row count | Content |
|---|---:|---|
| sr360_bronze_sales | 22 | Original CSV fields |
| sr360_silver_sales | 16 | Valid rows, typed dates and amounts |
| sr360_rejected_sales | 6 | Original rejected rows with reason strings |
| sr360_gold_month_region | 8 | Monthly regional totals |

**Expected overall results:** 57 units; SAR 6,227.59 revenue.

| Month | Sale lines | Units | Revenue (SAR) |
|---|---:|---:|---:|
| 2026-11 | 8 | 28 | 3,412.49 |
| 2026-12 | 8 | 29 | 2,815.10 |
| All | 16 | 57 | 6,227.59 |

Rejected source rows: R017/R018 (duplicate business key), R019 (invalid date), R020 (zero quantity), R021 (negative price), R022 (missing region).

**Optional exercise:** Add a new unique valid sales row and a new invalid row. Duplicate the dedicated lab Lakehouse or choose a fresh lab Lakehouse rather than overwriting someone else's data. Set `FIXTURE_CHECKS = False` for changed data, retain the reconciliation checks, and predict which rows and amounts change. The bundled local test is for the original fixture.

## Local verification (no Fabric account needed)

From the root directory:

```bash
python3 tests/verify_local.py
```

The independent implementation reads the same CSV using Python standard-library CSV, date, regex and Decimal operations; it compares computed results to the supplied expected results. It verifies every quarantined record, all eight monthly region totals and the full reconciliation. The captured output records the successful local execution. The Spark Notebook code cells were syntax-checked, but neither Spark nor Fabric was available locally; its runtime integration remains to be verified inside Fabric.

## Troubleshooting / scope

- Missing CSV: use the Lakehouse explorer to copy the actual relative Spark path; default Lakehouse must match.
- Existing target tables: the notebook stops before writes. Prefer a fresh demo Lakehouse. For an intentional rerun over lab-only tables, enable replacement explicitly. A failure halfway through writes can leave a partial set of tables; inspect or switch to a fresh lab rather than blindly overwriting.
- Missing SQL endpoint tables: ensure these are managed Delta tables under Tables, refresh after metadata synchronization, and verify default schema / access. Never treat SQL endpoint permissions as protection for access via every other engine.
- This is a full-snapshot, tiny-file teaching lab, not a scalable or incremental ingestion pipeline. Duplicate keys are quarantined rather than resolved. It does not implement production audit persistence, access control, row-level security, a data catalog, monitoring, orchestration, tax rules, partitioning, or atomic publication across tables. Spark caching/collect operations and per-table counts are designed for this small exercise. The project is not an official Microsoft course.

## Technical references

Checked 27 December 2026:
- [Microsoft Learn – Load data into your lakehouse with a notebook](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-notebook-load-data)
- [Microsoft Learn – Import a notebook and prepare lakehouse data](https://learn.microsoft.com/en-us/fabric/data-engineering/tutorial-lakehouse-data-preparation)
- [Microsoft Learn – Lakehouse schemas](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-schemas)
- [Microsoft Learn – Explore lakehouse data with a notebook](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-notebook-explore)
- [Microsoft Learn – SQL analytics endpoint for a Lakehouse](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-sql-analytics-endpoint)
- [Microsoft Learn – Fabric Runtime 2.0](https://learn.microsoft.com/en-us/fabric/data-engineering/runtime-2-0)
- [Apache Spark – ANSI compliance and safe cast behavior](https://spark.apache.org/docs/3.5.6/sql-ref-ansi-compliance.html)

## License

The original executable code (Python, PySpark notebook code and SQL) is released under the MIT License. See [LICENSE](LICENSE). The accompanying documentation, synthetic data and expected results are provided for this learning lab; no separate reuse license has been selected for these non-code materials. Microsoft and Microsoft Fabric are trademarks of their respective owners.
