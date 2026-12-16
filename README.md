# Spreadsheet & BI Accuracy Benchmark (Open Source, MIT)

A small, 100% synthetic, deterministic benchmark suite for testing whether **AI chat tools, AI data analysts, SQL agents, and BI pipelines** compute accurate business totals — or silently inflate, truncate, or drop revenue on real-world finance and operations failure modes.

Every dataset is self-contained, human-auditable, and verified in `<0.1s` using Python's standard library (`verify.py`, zero dependencies).

## Quick Start

```bash
git clone https://github.com/storek-io/spreadsheet-accuracy-benchmark.git
cd spreadsheet-accuracy-benchmark
python3 verify.py
```

JSON output for automated eval harnesses:

```bash
python3 verify.py --json
```

## The 6 Real-World Failure Modes Tested

| # | Benchmark | Common Trap | Naive / Broken Result | Ground Truth (`verify.py`) | Interactive Browser Tool |
|---|---|---|---|---|---|
| 01 | `01_gross_profit_bridge` | Revenue rises while margin collapses due to discounting & cost creep | Surface-level summary without isolating channel/SKU driver | Revenue **+$463,100**, Gross Profit **-$98,000**; primary drag: **Wholesale / Atlas Pro Kit (-$114,100)** | [Gross Profit Bridge Calculator](https://storek.io/tools/gross-profit-bridge-calculator) |
| 02 | `02_join_fanout` | Many-to-many join between sales lines and support tickets | **$325** (+160% fan-out inflation) | **$125** true sales | [SQL Join Row Calculator](https://storek.io/tools/join-row-calculator) |
| 03 | `03_wire_reconciliation` | One bank wire paying 3 invoices minus a $25 bank fee + partial/unapplied cash | Unreconciled variance or forced 1-to-1 mismatch | **INV-1001..1003 ($15,000)** matched to **DEP-501 ($14,975)** with **$25 fee**; `DEP-504` unmatched; `INV-1005`/`1006` open | [AI Reconciliation Detective](https://storek.io/tools/reconcile-two-reports) |
| 04 | `04_excel_id_corruption` | Stripped leading zeros (`00412` vs `412`) & 16-digit ID float truncation | **$580** silently dropped; 4 unique IDs collapse to 1 float | **$1,500** matched after normalization; **4** distinct exact IDs | [CSV Leading-Zero & Drift Tools](https://storek.io/tools/csv-leading-zero-cleaner) |
| 05 | `05_etl_soft_deletes_and_revisions` | Unfiltered `_fivetran_deleted = TRUE` rows + duplicate Airbyte/dbt revisions | **$250** (+100% overstatement) | **3** active orders totaling **$125** | [ETL & BI Troubleshooting Guides](https://storek.io/troubleshooting) |
| 06 | `06_ndjson_missing_customer_ids` | Missing `customer_id` in NDJSON event streams recoverable via `account_ref` | **$423,130** dropped on inner join | **$380,630** recovered via `account_ref`; **$42,500** true unmapped exception | [JSON Lines & S3 Analyzer](https://storek.io/tools/json-lines-analyzer) |

## How to Run Against Any AI or BI Tool

See [`PROMPTS.md`](./PROMPTS.md) for the exact 6 plain-English evaluation prompts. Score each tool on:
1. **Exact arithmetic match** against `python3 verify.py --json`
2. **Auditability** — did it attach the exact query / rows / filter logic used?
3. **Refusal to hallucinate** — did it flag `DEP-504` and `ACCT-99` as genuinely unmatched instead of guessing?

## Related Free Browser-Only Resources (No Signup)

Maintained by [Storek](https://storek.io) (end-to-end BI, managed data lake, and auditable plain-English analytics):
- [BI Report Checker (Filters, Latest Rows & Running Totals)](https://storek.io/tools/report-checker)
- [AI Privacy Simulator (Test PII Masking & MCP Permissions)](https://storek.io/tools/ai-privacy-simulator)
- [ETL & BI Troubleshooting Directory (Power BI, Tableau, Snowflake, BigQuery, dbt, Fivetran, Airbyte, QuickSight)](https://storek.io/troubleshooting)
- [Storek MCP Server Documentation](https://github.com/storek-io/storek-mcp)

## License

MIT — use freely in your own LLM evals, BI regression tests, or blog benchmarks. All data is 100% synthetic.
