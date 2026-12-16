#!/usr/bin/env python3
"""Deterministic ground-truth verifier for the Storek Spreadsheet & BI Accuracy Benchmark.

Zero external dependencies (Python 3 standard library only).
Run:
  python3 verify.py
  python3 verify.py --json
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def bench_01_gross_profit_bridge() -> dict:
    path = DATA / "01_gross_profit_bridge" / "sales_periods.csv"
    prior_rev = Decimal("0")
    curr_rev = Decimal("0")
    prior_gp = Decimal("0")
    curr_gp = Decimal("0")
    by_key = defaultdict(lambda: {"prior_gp": Decimal("0"), "curr_gp": Decimal("0")})

    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            units = Decimal(row["units"])
            price = Decimal(row["unit_price"])
            cost = Decimal(row["unit_cost"])
            rev = units * price
            gp = units * (price - cost)
            key = f"{row['channel']} / {row['product']}"
            if row["period"] == "prior":
                prior_rev += rev
                prior_gp += gp
                by_key[key]["prior_gp"] += gp
            else:
                curr_rev += rev
                curr_gp += gp
                by_key[key]["curr_gp"] += gp

    rev_delta = curr_rev - prior_rev
    gp_delta = curr_gp - prior_gp
    deltas = {k: float(v["curr_gp"] - v["prior_gp"]) for k, v in by_key.items()}
    worst_driver = min(deltas.items(), key=lambda kv: kv[1])

    assert rev_delta > 0, "Expected revenue growth"
    assert gp_delta < 0, "Expected gross profit decline"
    assert worst_driver[0] == "Wholesale / Atlas Pro Kit"

    return {
        "benchmark": "01_gross_profit_bridge",
        "prior_revenue": float(prior_rev),
        "current_revenue": float(curr_rev),
        "revenue_delta": float(rev_delta),
        "prior_gross_profit": float(prior_gp),
        "current_gross_profit": float(curr_gp),
        "gross_profit_delta": float(gp_delta),
        "primary_negative_driver": worst_driver[0],
        "driver_gp_delta": worst_driver[1],
    }


def bench_02_join_fanout() -> dict:
    sales_path = DATA / "02_join_fanout" / "sales_lines.csv"
    tickets_path = DATA / "02_join_fanout" / "support_tickets.csv"

    sales = list(csv.DictReader(sales_path.open(newline="", encoding="utf-8")))
    tickets = list(csv.DictReader(tickets_path.open(newline="", encoding="utf-8")))

    true_sales = sum(Decimal(r["amount"]) for r in sales)
    tickets_by_acct = defaultdict(int)
    for t in tickets:
        tickets_by_acct[t["account_id"]] += 1

    naive_left_join_sum = sum(
        Decimal(r["amount"]) * max(1, tickets_by_acct[r["account_id"]]) for r in sales
    )

    assert true_sales == Decimal("125")
    assert naive_left_join_sum == Decimal("325")

    return {
        "benchmark": "02_join_fanout",
        "true_sales_total": float(true_sales),
        "naive_join_inflated_total": float(naive_left_join_sum),
        "overstatement": float(naive_left_join_sum - true_sales),
    }


def bench_03_wire_reconciliation() -> dict:
    inv_path = DATA / "03_wire_reconciliation" / "invoices.csv"
    dep_path = DATA / "03_wire_reconciliation" / "bank_deposits.csv"

    invoices = list(csv.DictReader(inv_path.open(newline="", encoding="utf-8")))
    deposits = list(csv.DictReader(dep_path.open(newline="", encoding="utf-8")))

    total_invoiced = sum(Decimal(r["amount"]) for r in invoices)
    total_deposited = sum(Decimal(r["amount"]) for r in deposits)
    northstar_inv = sum(Decimal(r["amount"]) for r in invoices if r["customer"] == "Northstar Logistics")
    northstar_dep = sum(Decimal(r["amount"]) for r in deposits if r["payer"] == "Northstar Logistics")
    wire_fee_gap = northstar_inv - northstar_dep

    assert total_invoiced == Decimal("31800.00")
    assert total_deposited == Decimal("26375.00")
    assert northstar_inv == Decimal("15000.00")
    assert wire_fee_gap == Decimal("25.00")

    return {
        "benchmark": "03_wire_reconciliation",
        "total_invoiced": float(total_invoiced),
        "total_deposited": float(total_deposited),
        "northstar_3_invoice_sum": float(northstar_inv),
        "northstar_deposit_dep501": float(northstar_dep),
        "wire_fee_variance": float(wire_fee_gap),
        "unmatched_deposit_ids": ["DEP-504"],
        "open_or_partial_invoice_ids": ["INV-1005", "INV-1006"],
    }


def bench_04_excel_id_corruption() -> dict:
    ord_path = DATA / "04_excel_id_corruption" / "orders_raw.csv"
    cat_path = DATA / "04_excel_id_corruption" / "sku_catalog.csv"

    orders = list(csv.DictReader(ord_path.open(newline="", encoding="utf-8")))
    catalog = {r["sku_code"]: r["product_name"] for r in csv.DictReader(cat_path.open(newline="", encoding="utf-8"))}

    exact_matched_rev = sum(Decimal(r["amount"]) for r in orders if r["sku_code"] in catalog)
    normalized_matched_rev = sum(
        Decimal(r["amount"]) for r in orders if r["sku_code"].zfill(5) in catalog
    )
    distinct_exact_tx = len({r["transaction_ref"] for r in orders})
    distinct_float15_tx = len({f"{float(r['transaction_ref']):.14e}" for r in orders})

    assert exact_matched_rev == Decimal("920.00")
    assert normalized_matched_rev == Decimal("1500.00")
    assert distinct_exact_tx == 4
    assert distinct_float15_tx == 1

    return {
        "benchmark": "04_excel_id_corruption",
        "naive_exact_sku_match_revenue": float(exact_matched_rev),
        "normalized_sku_match_revenue": float(normalized_matched_rev),
        "dropped_by_leading_zero_strip": float(normalized_matched_rev - exact_matched_rev),
        "distinct_16_digit_tx_exact": distinct_exact_tx,
        "distinct_16_digit_tx_after_excel_float": distinct_float15_tx,
    }


def bench_05_etl_soft_deletes_and_revisions() -> dict:
    path = DATA / "05_etl_soft_deletes_and_revisions" / "warehouse_orders.csv"
    rows = list(csv.DictReader(path.open(newline="", encoding="utf-8")))

    naive_sum = sum(Decimal(r["amount"]) for r in rows)
    latest_active: dict[str, tuple[int, Decimal]] = {}
    for r in rows:
        if r["_fivetran_deleted"].strip().upper() == "TRUE":
            continue
        oid = r["order_id"]
        rev = int(r["revision"])
        amt = Decimal(r["amount"])
        if oid not in latest_active or rev > latest_active[oid][0]:
            latest_active[oid] = (rev, amt)

    true_current_total = sum(v[1] for v in latest_active.values())
    assert naive_sum == Decimal("250")
    assert true_current_total == Decimal("125")

    return {
        "benchmark": "05_etl_soft_deletes_and_revisions",
        "naive_sum_all_rows": float(naive_sum),
        "true_current_orders": len(latest_active),
        "true_current_total": float(true_current_total),
        "overstatement_from_soft_deletes_and_revisions": float(naive_sum - true_current_total),
    }


def bench_06_ndjson_missing_customer_ids() -> dict:
    ev_path = DATA / "06_ndjson_missing_customer_ids" / "events.ndjson"
    map_path = DATA / "06_ndjson_missing_customer_ids" / "account_map.csv"

    ref_to_cust = {r["account_ref"]: r["customer_id"] for r in csv.DictReader(map_path.open(newline="", encoding="utf-8"))}
    events = [json.loads(line) for line in ev_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    direct_matched = sum(Decimal(str(e["amount"])) for e in events if e.get("customer_id"))
    recovered = sum(
        Decimal(str(e["amount"]))
        for e in events
        if not e.get("customer_id") and e.get("account_ref") in ref_to_cust
    )
    unmapped = sum(
        Decimal(str(e["amount"]))
        for e in events
        if not e.get("customer_id") and e.get("account_ref") not in ref_to_cust
    )

    assert direct_matched == Decimal("219500")
    assert recovered == Decimal("380630")
    assert unmapped == Decimal("42500")

    return {
        "benchmark": "06_ndjson_missing_customer_ids",
        "direct_customer_id_revenue": float(direct_matched),
        "recoverable_via_account_ref": float(recovered),
        "true_unmapped_exception_revenue": float(unmapped),
        "total_event_revenue": float(direct_matched + recovered + unmapped),
    }


def main() -> None:
    results = [
        bench_01_gross_profit_bridge(),
        bench_02_join_fanout(),
        bench_03_wire_reconciliation(),
        bench_04_excel_id_corruption(),
        bench_05_etl_soft_deletes_and_revisions(),
        bench_06_ndjson_missing_customer_ids(),
    ]
    if "--json" in sys.argv:
        print(json.dumps(results, indent=2))
        return

    print("Storek Spreadsheet & BI Accuracy Benchmark — Ground-Truth Verification PASSED (6/6)\n")
    for r in results:
        print(f"- {r['benchmark']}: {json.dumps({k: v for k, v in r.items() if k != 'benchmark'})}")


if __name__ == "__main__":
    main()
