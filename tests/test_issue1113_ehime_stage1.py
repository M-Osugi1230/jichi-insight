"""Issue #1113: Ehime cluster stage 1 — Ehime Prefecture registration.

Pins the reviewed package registered for Ehime Prefecture in
cluster 22 stage 1: municipality identity, the FY2022-FY2024
ordinary-account settlements cross-checked between the MIC
settlement cards and the fiscal situation collections created
by the prefecture and published by the MIC (Ehime does not
publish the collection on its own site; with the cross-check
design limit recorded: both systems rest on the same national
settlement statistics, so the check detects transcription
errors but is not an independent verification of the statistics
themselves), the FY2026 general-account initial budget from
Governor's Bill No. 1 of the 395th regular session (passed
2026-03-19, result stated verbatim as 「原案可決」, total stated
in Article 1 of the enacted budget book and cross-checked
against the pre-revision amount in the supplementary budget
No. 1), the current comprehensive plan review, and Governor
Nakamura Tokihiro's current term (2022-12-01 to 2026-11-30)
with its evidence packet. The governor's vote count (341,064)
is the figure printed in the election commission's official
「知事選挙の歩み」; no press figure is used. The new term
(2026-12-01 to 2030-11-30) won on 2026-11-15 has not started
at registration, so following the Kumamoto City precedent the
term record itself is not registered yet; the bulletin search
record forward-references its ID. Ehime Prefecture had no
earlier reviewed deep-dive registration in this repository, so
the package is a new registration and nothing was replaced.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ehime-prefecture"
MID = "jp-local-380008"
BULLETIN = "ehime-pref-governor-election-2026-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def settlement(fiscal_year: int) -> dict[str, dict]:
    records = load_json(PKG / "settlement_records.json")
    return {
        r["metric"]: r
        for r in records
        if r["municipality_id"] == MID and r["fiscal_year"] == fiscal_year
    }


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "380008"
    assert "380008" in "1000020380008"
    assert municipality["name_ja"] == "愛媛県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-11-29"


def test_settlement_record_count_and_coverage() -> None:
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    assert {r["fiscal_year"] for r in records} == {2022, 2023, 2024}
    assert all(r["municipality_id"] == MID for r in records)
    assert all(r["account_type"] == "ordinary" for r in records)
    assert all(r["review_status"] == "reviewed" for r in records)
    ids = [r["id"] for r in records]
    assert len(set(ids)) == 51


def test_settlement_headline_values() -> None:
    expected = {
        2022: (734_178_021_000, 707_431_134_000, 192_499_721_000),
        2023: (765_414_818_000, 740_769_253_000, 196_688_537_000),
        2024: (770_750_165_000, 746_872_509_000, 209_878_224_000),
    }
    for year, (revenue, expenditure, tax) in expected.items():
        by_metric = settlement(year)
        assert by_metric["total_revenue"]["amount_yen"] == revenue
        assert by_metric["total_expenditure"]["amount_yen"] == expenditure
        assert by_metric["local_tax"]["amount_yen"] == tax


def test_settlement_arithmetic_identity() -> None:
    for year in (2022, 2023, 2024):
        by_metric = settlement(year)
        revenue = by_metric["total_revenue"]["amount_yen"]
        expenditure = by_metric["total_expenditure"]["amount_yen"]
        assert revenue - expenditure == by_metric["formal_balance"]["amount_yen"]
        formal = by_metric["formal_balance"]["amount_yen"]
        carryover = by_metric["carryover_resources"]["amount_yen"]
        assert formal - carryover == by_metric["real_balance"]["amount_yen"]
        purpose = by_metric["expenditure_by_purpose"]["breakdown"]
        assert sum(b["amount_yen"] for b in purpose) == expenditure
        nature = by_metric["expenditure_by_nature"]["breakdown"]
        # Parent category rows coexist with their children; only the
        # top-level rows sum to the total.
        top_level = [b for b in nature if b["parent_key"] is None]
        assert sum(b["amount_yen"] for b in top_level) == expenditure
        fund = by_metric["fund_balance"]["breakdown"]
        assert sum(b["amount_yen"] for b in fund) == by_metric["fund_balance"]["amount_yen"]
        assert {b["key"] for b in fund} == {
            "fiscal_adjustment_fund",
            "debt_redemption_fund",
            "other_specific_purpose_funds",
        }
        debt = by_metric["debt_balance"]["breakdown"]
        assert sum(b["amount_yen"] for b in debt) == by_metric["debt_balance"]["amount_yen"]


def test_settlement_unpublished_categories_are_not_invented() -> None:
    for year in (2022, 2023, 2024):
        by_metric = settlement(year)
        purpose_keys = {b["key"] for b in by_metric["expenditure_by_purpose"]["breakdown"]}
        # Printed as "-" in both sources; never zero-filled.
        assert "fire_service" not in purpose_keys
        assert "prior_year_advance_appropriation" not in purpose_keys
        assert "separate_taxation_allocation_grant" not in purpose_keys
        assert "light_oil_tax_grant" not in purpose_keys
        assert "special_ward_fiscal_adjustment_grant" not in purpose_keys
        # Ehime prints a value for miscellaneous expenditures in all
        # three years, unlike prefectures where it is "-".
        assert "miscellaneous_expenditures" in purpose_keys
        nature_keys = {b["key"] for b in by_metric["expenditure_by_nature"]["breakdown"]}
        assert "equity_investments" not in nature_keys
        assert "prior_year_advance_appropriation" not in nature_keys
        assert "unemployment_relief_project" not in nature_keys
    # The automobile acquisition tax grant is "-" in FY2022 and
    # FY2024 but carries a printed value in FY2023.
    assert "automobile_acquisition_tax_grant" not in {
        b["key"] for b in settlement(2022)["expenditure_by_purpose"]["breakdown"]
    }
    assert "automobile_acquisition_tax_grant" in {
        b["key"] for b in settlement(2023)["expenditure_by_purpose"]["breakdown"]
    }
    assert "automobile_acquisition_tax_grant" not in {
        b["key"] for b in settlement(2024)["expenditure_by_purpose"]["breakdown"]
    }


def test_settlement_ratios_are_published_values() -> None:
    fy2024 = settlement(2024)
    assert fy2024["current_balance_ratio"]["value"] == 89.9
    assert fy2024["real_debt_service_ratio"]["value"] == 11
    assert fy2024["future_burden_ratio"]["value"] == 111.5
    assert fy2024["fiscal_strength_index"]["value"] == 0.44758
    assert fy2024["real_balance_ratio"]["value"] == 1.3
    assert fy2024["population"]["value"] == 1_296_359


def test_settlement_evidence_packets_cover_every_record() -> None:
    records = load_json(PKG / "settlement_records.json")
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}
    for packet in packets:
        assert packet["review_status"] == "reviewed"
        claim = packet["claims"][0]
        assert claim["decision"] == "accepted"
        assert claim["source_ids"] == [
            f"ehime-prefecture-mic-settlement-card-fy{packet['subject_id'].split('-')[4]}",
            (
                "ehime-prefecture-fiscal-situation-collection-fy"
                f"{packet['subject_id'].split('-')[4]}"
            ),
        ]
        # The cross-check design limit is recorded in every packet:
        # both systems rest on the same settlement statistics.
        assert any("同一の決算統計" in q for q in packet["open_questions"])


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 782_720_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 782_720_000_000
    assert by_metric["local_tax"]["amount_yen"] == 188_800_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The result is stated verbatim as 「原案可決」 on 2026-03-19.
    revenue_note = by_metric["total_revenue"]["note"]
    assert "「原案可決」" in revenue_note
    assert "2026年3月19日" in revenue_note
    # The total is cross-checked against the supplementary budget
    # (No. 1) Article 1 pre-revision amount and the enacted budget
    # book's Article 1.
    assert "補正前の額" in revenue_note
    assert "予算書" in revenue_note
    # The tax note prints the statutory ordinary-tax component.
    assert "187,062,296千円" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "380008"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "愛媛県総合計画" in joined
    assert "えひめチャレンジプラン" in joined
    assert "9政策・37施策" in joined
    assert "KGI" in joined


def test_governor_term_registration() -> None:
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == "jp-local-380008-executive-2022-12-01"
    assert term["office"] == "governor"
    assert term["person_name"] == "中村 時広"
    assert term["term_start"] == "2022-12-01"
    assert term["term_end"] == "2026-11-30"
    assert term["election_date"] == "2022-11-20"
    assert term["status"] == "current"
    # The current term rests on the 2022 election; the 2026
    # bulletin belongs to the next term and is connected only
    # once that term is registered after it starts (Issue #706).
    assert term["manifesto_source_ids"] == []
    assert len(term["sources"]) == 4
    # The next term is not registered before it starts.
    assert not any(
        t["id"] == "jp-local-380008-executive-2026-12-01" for t in terms
    )

    packets = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(c for c in packet["claims"] if c["field"] == "election_date")
    # The vote count is printed in the election commission's
    # official 「知事選挙の歩み」.
    assert "341,064票" in election_claim["statement"]
    assert "33.95%" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2026年11月30日" in term_end_claims[0]["statement"]
    # The 2026 re-election is recorded on the current term's
    # packet, with the new term left unregistered until it starts.
    result_claim = next(
        c for c in packet["claims"] if c["field"] == "election_2026_result"
    )
    assert "382,623票" in result_claim["statement"]
    assert "2030年11月30日" in result_claim["statement"]
    assert packet["open_questions"]


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT / "data" / "entities" / "executives" / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-ehime-pref-2026"
    )
    # The search forward-references the term starting 2026-12-01,
    # which is registered only once it starts (Issue #706).
    assert search["executive_term_id"] == "jp-local-380008-executive-2026-12-01"
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "ehime_prefecture_finance_sources.json")
    assert catalog["scope"] == "cluster22-ehime-deep-dive"
    assert len(catalog["records"]) == 16
    assert all(r["municipality_key"] == "ehime-prefecture" for r in catalog["records"])
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
