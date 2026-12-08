from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATHS = [
    "data/catalog/official_sources.json",
    "data/catalog/fukuoka_finance_sources.json",
    "data/catalog/fukuoka_city_finance_sources.json",
    "data/catalog/kitakyushu_finance_sources.json",
    "data/catalog/fukuoka_assembly_sources.json",
    "data/catalog/executive_sources.json",
]


def load_json(path: str) -> Any:
    with (ROOT / path).open(encoding="utf-8") as handle:
        return json.load(handle)


def validation_errors(schema_path: str, instance: Any) -> list[str]:
    validator = Draft202012Validator(
        load_json(schema_path),
        format_checker=FormatChecker(),
    )
    return [error.message for error in validator.iter_errors(instance)]


def source_ids() -> set[str]:
    return {
        source["id"]
        for path in CATALOG_PATHS
        for source in load_json(path)["records"]
    }


def test_executive_source_catalog_matches_contract() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert validation_errors("schemas/source_catalog.schema.json", catalog) == []
    assert len(catalog["records"]) == 503
    assert len({record["id"] for record in catalog["records"]}) == 503


def test_executive_registry_matches_shared_contracts() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    packets = load_json("data/entities/executives/evidence_packets.json")

    assert len(terms) == 104
    assert {term["municipality_id"] for term in terms} == {
        "jp-local-470007",
        "jp-local-472018",
        "jp-local-450006",
        "jp-local-452017",
        "jp-local-350001",
        "jp-local-352039",
        "jp-local-410000",
        "jp-local-412015",
        "jp-local-440001",
        "jp-local-442011",
        "jp-local-420000",
        "jp-local-422010",
        "jp-local-460001",
        "jp-local-462012",
        "jp-local-310000",
        "jp-local-312010",
        "jp-local-320005",
        "jp-local-322016",
        "jp-local-300004",
        "jp-local-302015",
        "jp-local-290009",
        "jp-local-292010",
        "jp-local-240001",
        "jp-local-242012",
        "jp-local-200000",
        "jp-local-202011",
        "jp-local-170003",
        "jp-local-172014",
        "jp-local-130001",
        "jp-local-131040",
        "jp-local-100005",
        "jp-local-102016",
        "jp-local-160008",
        "jp-local-162019",
        "jp-local-190004",
        "jp-local-192015",
        "jp-local-180009",
        "jp-local-182010",
        "jp-local-210005",
        "jp-local-212016",
        "jp-local-250007",
        "jp-local-252018",
        "jp-local-092010",
        "jp-local-090000",
        "jp-local-082015",
        "jp-local-080004",
        "jp-local-032018",
        "jp-local-022012",
        "jp-local-382019",
        "jp-local-020001",
        "jp-local-030007",
        "jp-local-370002",
        "jp-local-372013",
        "jp-local-380008",
        "jp-local-390003",
        "jp-local-362018",
        "jp-local-392014",
        "jp-local-360007",
        "jp-local-062014",
        "jp-local-400009",
        "jp-local-401307",
        "jp-local-401005",
        "jp-local-230006",
        "jp-local-231002",
        "jp-local-232114",
        "jp-local-010006",
        "jp-local-012041",
        "jp-local-011002",
        "jp-local-270008",
        "jp-local-271004",
        "jp-local-271403",
        "jp-local-140007",
        "jp-local-141003",
        "jp-local-141305",
        "jp-local-110001",
        "jp-local-111007",
        "jp-local-112038",
        "jp-local-120006",
        "jp-local-121002",
        "jp-local-280003",
        "jp-local-281000",
        "jp-local-040002",
        "jp-local-041009",
        "jp-local-221007",
        "jp-local-220001",
        "jp-local-221309",
        "jp-local-340006",
        "jp-local-341002",
        "jp-local-261009",
        "jp-local-260002",
        "jp-local-330001",
        "jp-local-331007",
        "jp-local-431001",
        "jp-local-430005",
        "jp-local-151009",
        "jp-local-070009",
        "jp-local-150002",
        "jp-local-052019",
        "jp-local-050008",
        "jp-local-060003",
        "jp-local-072010",
    }
    for term in terms:
        assert validation_errors("schemas/executive_term.schema.json", term) == []
        # The completed terms in the registry: Ehime's fourth
        # term ended 2026-11-30 and its successor started 2026-12-01
        # (Issue #706), Kumamoto City's third term ended 2026-12-02
        # and its successor started 2026-12-03 (Issue #706), and
        # Maebashi City's first term ended with the mayor's
        # resignation on 2025-11-27 before her snap re-election
        # (Issue #1208). Every other term is still current, and
        # each municipality+office has at most one current term.
        if term["id"] in (
            "jp-local-380008-executive-2022-12-01",
            "jp-local-431001-executive-2022-12-03",
            "jp-local-102016-executive-2024-02-28",
        ):
            assert term["status"] == "completed"
        else:
            assert term["status"] == "current"
        assert term["review_status"] == "reviewed"
        assert term["confidence"] == "high"
    current_keys = [
        (term["municipality_id"], term["office"])
        for term in terms
        if term["status"] == "current"
    ]
    assert len(current_keys) == len(set(current_keys))
    for packet in packets:
        assert validation_errors("schemas/evidence_packet.schema.json", packet) == []


def test_executive_term_ends_match_official_term_expiry_records() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    packets = load_json("data/entities/executives/evidence_packets.json")
    known_sources = source_ids()

    # Term ends are registered only where an official source states the
    # expiry date itself; they are never derived by adding four years.
    # Hokkaido is the documented exception in construction, not in rigour:
    # no official page states the current expiry day, so the end is fixed
    # by the statutory chain — the previous term's expiry (2023-04-22) is
    # officially published, the 2023 election was a term-expiry election
    # (election commission gazette), and Article 259's proviso plus the
    # four-year term of the Local Autonomy Act fix 2023-04-23 to
    # 2027-04-22. The evidence packet records the full chain.
    # Asahikawa City follows the same construction: the previous
    # term's expiry (2025-09-25) is stated in the city election
    # commission's official press-release document, the 2025 election
    # was a term-expiry election held before that date, and Article
    # 259's proviso plus the four-year term fix 2025-09-26 to
    # 2029-09-25. The evidence packet records the full chain and the
    # outstanding cross-check against the Hokkaido election
    # commission's term-expiry list.
    # 2027-04-22. The evidence packet records the full chain. Sapporo
    # City's end (2027-05-01) is stated directly in the Hokkaido Election
    # Commission's official term-expiry list; its start (2023-05-02)
    # follows the same Article 259 proviso chain, anchored by the
    # mayoral profile's stated May 2 term start and the stated expiry.
    # Osaka City is a different construction again: the mayor resigned
    # and was re-elected in the February 2026 snap election, so the
    # current term is the residue of the 2023 cycle. Both endpoints are
    # stated directly by official sources (the city's list of past
    # mayors gives the 2026-02-09 start; the city election commission
    # publishes the 2027-04-08 expiry), and the term is not reset by
    # the snap election.
    # Sakai City's end (2027-06-08) is stated directly in the city
    # election commission's official election-schedule page; its start
    # (2023-06-09) follows the same Article 259 proviso chain, anchored
    # by the previous term's expiry (2023-06-08) stated in the election
    # commission's own minutes, and the two values agree.
    # Kanagawa Prefecture's end (2027-04-22) is stated directly in the
    # prefectural election commission's official term-expiry list; its
    # start (2023-04-23) follows the same Article 259 proviso chain
    # (the 2023 election was a term-expiry election held before the
    # previous term expired), and the two values agree.
    # Yokohama City is a vacancy-election construction: the previous
    # mayor resigned on 2026-09-07, so under the main text of Article
    # 259 the term runs four years from the election day itself
    # (2026-10-18 to 2030-10-17). The prefectural term-expiry list's
    # current published edition (as of 2026-08-03) predates the
    # election and still shows the predecessor's expiry, so the stated
    # cross-check against the list is pending its next update; the
    # evidence packet records the full chain and the open question.
    # Kawasaki City's end (2029-11-18) is stated directly in the city
    # election commission's official list of terms of public offices;
    # its start (2025-11-19) follows the same Article 259 proviso
    # chain, anchored by the previous term's expiry (2025-11-18)
    # stated in the commission's election-schedule announcement, and
    # the two values agree.
    # Saitama Prefecture's end (2027-08-30) is stated directly in the
    # prefectural election commission's official term-expiry list; its
    # start (2023-08-31) and end are both also stated day-exact in the
    # Saitama City election commission's official ballot-count table
    # for the 2023 election, and the values agree.
    # Saitama City is the direct-statement case: the city election
    # commission's official ballot-count table for the 2025 election
    # states the winner's term itself in its title (2025-05-27 to
    # 2029-05-26), so both endpoints are the published values and no
    # statutory construction is needed.
    # Kawaguchi City's end (2030-02-08) and start (2026-02-09) are
    # both stated day-exact in the city's official public-relations
    # magazine (March 2026 issue, page 2: took office on 9 February,
    # term until 8 February 2030); the start also follows the Article
    # 259 proviso chain, anchored by the previous term's expiry
    # (2026-02-08) stated in the election commission's 2025-05-16
    # press release, and the two values agree.
    expected_term_ends = {
        # Utsunomiya City's end (2028-11-27) is stated
        # directly in the city election commission's official
        # upcoming-elections table (令和10年11月27日); its start
        # (2024-11-28) follows the four-year cycle from the
        # first inauguration date (2004-11-28) printed in the
        # city's official list of past mayors, and the two
        # values agree.
        "jp-local-092010": "2028-11-27",
        # Tochigi Prefecture's end (2028-12-08) is stated
        # directly in the federation of prefectural election
        # commissions' governor list (令和10年12月8日) and is
        # cross-checked against Utsunomiya City's official
        # upcoming-elections table, which prints the same expiry
        # for the Tochigi governorship.
        "jp-local-090000": "2028-12-08",
        # Tokyo Metropolis's end (2028-07-30) is stated
        # directly in the federation of prefectural election
        # commissions' governor list (令和10年7月30日) and is
        # cross-checked against the Tokyo Metropolitan Election
        # Commission's own term-expiry list, which prints the
        # same expiry for the Tokyo governorship.
        "jp-local-130001": "2028-07-30",
        # Shinjuku City's end (2030-11-23) is stated directly in
        # the Tokyo Metropolitan Election Commission's official
        # term-expiry list (令和12年11月23日); its start
        # (2026-11-24) follows the four-year cycle from the
        # first inauguration date (2014-11-24) printed in the
        # ward's official mayoral profile, and the two values
        # agree.
        "jp-local-131040": "2030-11-23",
        # Matsuyama City's end (2030-11-27) is the statutory
        # four-year calculation from its start (2026-11-28); the
        # start follows the day after the previous mayor's expiry
        # (2026-11-27), which the Ehime Prefectural Election
        # Commission's official term-expiry list states directly
        # (2026-06-17 edition). The list had not yet been updated
        # to the new mayor at registration time, so the end is a
        # calculated value pending cross-check against the updated
        # list (see the evidence packet's open questions).
        "jp-local-382019": "2030-11-27",
        # Aomori City's end (2027-06-03) is stated directly in
        # the Aomori Prefectural Election Commission's official
        # term-expiry list (2026-11-25 edition: 青森市 R9.6.3);
        # its start (2023-06-04) is the election day itself,
        # because the 2023 election filled a vacancy (the
        # previous mayor resigned to run for governor), so the
        # main text of Article 259 applies, and the two values
        # agree.
        "jp-local-022012": "2027-06-03",
        # Yamagata City's end (2027-09-27) is stated directly in
        # the Yamagata Prefecture official list of municipalities
        # (as of 2026-06-01: 任期満了日 R9.9.27); its start
        # (2023-09-28) follows the Article 259 proviso chain,
        # anchored by the mayoral profile's stated first-term
        # inauguration date (2015-09-28) and the stated expiry,
        # and the two values agree.
        "jp-local-062014": "2027-09-27",
        "jp-local-400009": "2029-04-10",
        "jp-local-401307": "2026-12-06",
        "jp-local-401005": "2027-02-19",
        "jp-local-230006": "2027-02-14",
        "jp-local-231002": "2028-11-23",
        "jp-local-232114": "2028-02-18",
        "jp-local-010006": "2027-04-22",
        "jp-local-012041": "2029-09-25",
        "jp-local-011002": "2027-05-01",
        "jp-local-270008": "2027-04-08",
        "jp-local-271004": "2027-04-08",
        "jp-local-271403": "2027-06-08",
        "jp-local-140007": "2027-04-22",
        "jp-local-141003": "2030-10-17",
        "jp-local-141305": "2029-11-18",
        "jp-local-110001": "2027-08-30",
        "jp-local-111007": "2029-05-26",
        "jp-local-112038": "2030-02-08",
        # Chiba Prefecture's end (2029-04-04) is stated directly in
        # the Kashiwa City election commission's official term-expiry
        # list; its start (2025-04-05) follows the Article 259 proviso
        # chain, anchored by the prefectural election commission's
        # statement that the 2025 election was held because the
        # previous term expired on 2025-04-04, and the two values
        # agree with the statutory four-year term.
        "jp-local-120006": "2029-04-04",
        # Chiba City's end (2029-03-20) is stated directly in the
        # city election commission's official election-schedule page
        # and in the prefecture's official list of municipal mayors
        # (as of 2025-12-31); its start (2025-03-21) is stated
        # day-exact as the current term's inauguration date in the
        # same prefectural list, and also follows the Article 259
        # proviso chain anchored by the previous term's expiry
        # (2025-03-20), and the two values agree.
        "jp-local-121002": "2029-03-20",
        # Hyogo Prefecture is a vacancy-election construction like
        # Yokohama City: the governor lost office on 2024-09-30 after
        # a unanimous no-confidence motion (the assembly was not
        # dissolved), so under the main text of Article 259 the new
        # term runs four years from the election day itself
        # (2024-11-17 to 2028-11-16). The cross-check against the
        # prefectural election commission's own term-expiry list is
        # still outstanding; the evidence packet records the chain
        # and the open question.
        "jp-local-280003": "2028-11-16",
        # Kobe City's end (2029-11-19) follows the Article 259
        # proviso chain: the city audit commissioners' official
        # report (神監2第59号) states the mayoral term expired on
        # 19 November 2021, fixing the four-year cycle of a
        # 20 November start and a 19 November expiry, and the 2025
        # election was a term-expiry election held before that date.
        # The cross-check against the Hyogo prefectural election
        # commission's own term-expiry list is still outstanding;
        # the evidence packet records the chain and the open
        # question.
        "jp-local-281000": "2029-11-19",
        # Sendai City is the direct-statement case on both ends:
        # the city's official list of past mayors states the current
        # term's start (2025-08-22) and the previous term's expiry
        # (2025-08-21), and the Miyagi prefectural election
        # commission's term-expiry list states the current expiry
        # (2029-08-21) itself. The Article 259 proviso chain agrees,
        # and the cross-check against the prefectural list that
        # remains outstanding for other municipalities is complete
        # for Sendai (recorded in the evidence packet).
        "jp-local-041009": "2029-08-21",
        # Miyagi Prefecture's end (2029-11-20) follows the Article 259
        # proviso chain: the prefectural election commission's official
        # election page states the previous term expired on 2025-11-20
        # and that the 2025 election was held for that expiry, so the
        # new term runs 2025-11-21 to 2029-11-20. The cross-check
        # against an official document of the commission itself stating
        # the new expiry day is still outstanding (its term-expiry list
        # covers municipal mayors and assembly members, not the
        # governor); the evidence packet records the chain and the
        # open question.
        "jp-local-040002": "2029-11-20",
        # Shizuoka City's end (2027-04-12) is stated directly in the
        # Shizuoka Prefectural Election Commission's official list of
        # mayoral and assembly-member terms (mayors' term expiry
        # column), so no statutory derivation is involved.
        "jp-local-221007": "2027-04-12",
        # Hamamatsu City's end (2027-04-30) is stated directly in the
        # Shizuoka prefectural election commission's term list
        # ("市町長及び議会議員の任期"), which prints the mayor's expiry
        # as 令和9年4月30日; the city's official mayors-history page
        # states the previous mayor's term ended 2023-04-30 and the
        # current term started 2023-05-01, so the Article 259 proviso
        # chain agrees. The cross-check is complete at registration.
        "jp-local-221309": "2027-04-30",
        # Shizuoka Prefecture is a vacancy-election construction like
        # Hyogo: Governor Kawakatsu resigned and the 2024-05-26
        # election filled the vacancy, so under the main text of
        # Article 259 the term runs four years from the election day
        # itself (2024-05-26 to 2028-05-25). Unlike Hyogo, the
        # cross-check against the prefectural election commission's
        # own statement is complete: its official term page states
        # the expiry (令和10年5月25日) verbatim, and the two agree.
        "jp-local-220001": "2028-05-25",
        # Hiroshima Prefecture's end (2029-11-28) is stated directly
        # in the prefectural election commission's official term
        # list ("広島県知事 11.11.28", as of 2026-07-07), so no
        # statutory derivation is involved; the Article 259 proviso
        # chain from the previous term's expiry (2025-11-28) agrees.
        "jp-local-340006": "2029-11-28",
        # Hiroshima City's end (2027-04-11) is stated directly in the
        # Hiroshima Prefectural Election Commission's official list
        # of mayoral and assembly-member term expiries (令和8年7月7日
        # 現在), so no statutory derivation is involved.
        "jp-local-341002": "2027-04-11",
        # Kyoto City's end (2028-02-24) is stated directly in the
        # Kyoto Prefectural Election Commission's official term-expiry
        # list (as of 2026-04-30); its start (2024-02-25) is stated
        # day-exact in the city's official list of past mayors, and
        # the Article 259 proviso chain agrees.
        "jp-local-261009": "2028-02-24",
        # jp-local-260002 (Kyoto Prefecture governor): the expiry date is
        # stated directly in the prefectural election commission's
        # official term list (as of 2026-04-30).
        "jp-local-260002": "2030-04-15",
        # Okayama City's end (2029-10-08) is stated directly in the
        # Okayama Prefectural Election Commission's official term-expiry
        # list (as of 2026-05-26), in the Reiwa 11 column of the mayor's
        # row; its start (2025-10-09) follows the Article 259 proviso
        # chain, anchored by the previous term's expiry (2025-10-08)
        # stated in the city election commission's official
        # election-schedule announcement, and the two values agree.
        "jp-local-331007": "2029-10-08",
        # Okayama Prefecture's end (2028-11-11) is stated directly
        # in the prefectural election commission's official term
        # list (as of 2026-05-26); its start (2024-11-12) follows
        # the Article 259 proviso chain from the previous term's
        # expiry (2024-11-11), which the commission's election
        # overview states directly.
        "jp-local-330001": "2028-11-11",
        # Kumamoto Prefecture's end (2028-04-15) is stated directly in
        # the prefectural election commission's official term list
        # (市町村長・議員の任期満了日等に関する調べ, as of 2026-08-01),
        # whose PDF body was read directly; its start (2024-04-16) is
        # stated by the governor himself in the official record of his
        # inauguration press conference, and the Article 259 proviso
        # chain agrees.
        "jp-local-430005": "2028-04-15",
        # Kumamoto City's third term end (2026-12-02) is stated
        # directly in the Kumamoto Prefectural Election Commission's
        # official list of mayoral term expiries (as of 2026-11-01);
        # its start (2022-12-03) follows the Article 259 proviso
        # chain anchored by that stated expiry, and the two agree.
        # The fourth term's end is looked up by term id below: the
        # mayor was re-elected on 2026-11-15 and the new term
        # (2026-12-03 to 2030-12-02) started on 2026-12-03 and is
        # registered under the Issue #706 cycle; its end follows the
        # four-year arithmetic from its start, and the evidence
        # packet keeps the cross-check against the updated
        # prefectural list as an open question.
        "jp-local-431001": "2026-12-02",
        # Niigata City's end (2030-11-17) follows the Article 259
        # proviso chain: the prefectural election commission's
        # term-expiry list (2026-10-16 edition, published before the
        # election) states the previous term expired on 2026-11-17,
        # so the new term runs 2026-11-18 to 2030-11-17. The list
        # has not yet been updated to state the new expiry itself;
        # that cross-check remains outstanding and is recorded as
        # an open question in the evidence packet.
        "jp-local-151009": "2030-11-17",
        # Akita City's end (2029-04-11) is stated directly in the
        # Akita Prefectural Election Commission's official
        # term-expiry list (as of 2026-06-30); its start
        # (2025-04-12) follows the Article 259 proviso chain,
        # anchored by the previous term's expiry (2025-04-11)
        # stated in the commission's press release on the
        # simultaneous elections, and the two values agree.
        "jp-local-052019": "2029-04-11",
        "jp-local-050008": "2029-04-19",
        "jp-local-060003": "2029-02-13",
        "jp-local-070009": "2030-11-11",
        "jp-local-020001": "2027-06-28",
        # Niigata Prefecture's end (2030-06-09) is stated directly in
        # the prefectural election commission's official term-expiry
        # list (2026-10-16 edition: 花角英世 R12年6月9日, third
        # consecutive term); its start (2026-06-10) follows the
        # Article 259 proviso chain from the previous term's expiry
        # (2026-06-09), and the two values agree.
        "jp-local-150002": "2030-06-09",
        # Fukushima City's start (2025-12-08) is stated directly in
        # the city's official inauguration press release (the
        # predecessor retired on 2025-12-07 and the new mayor took
        # office on 2025-12-08); its end (2029-12-07) follows the
        # Article 259 proviso chain anchored by the previous term's
        # expiry (2025-12-07) stated in the city election
        # commission's official election-schedule press release.
        # The cross-check against the Fukushima Prefectural Election
        # Commission's own term-expiry list is still outstanding and
        # is recorded as an open question in the evidence packet.
        "jp-local-072010": "2029-12-07",
        # Iwate Prefecture's end (2027-09-10) is stated directly in
        # the federation of prefectural election commissions'
        # governor list; its start (2023-09-11) is stated directly
        # in the governor's official profile, which lists every
        # term, and follows the Article 259 proviso chain from
        # the previous term's expiry (2023-09-10) printed in the
        # same profile.
        # Kagawa Prefecture's end (2030-09-04) is stated directly in
        # the federation of prefectural election commissions'
        # governor list; its start (2026-09-05) is constructed from
        # that printed expiry and the previous term's start
        # (2022-09-05, supported by the prefecture's inauguration
        # greeting published that day) under the Article 259
        # proviso chain, because no prefectural document printing
        # the start date itself could be found; the construction
        # and limit are recorded in the evidence packet.
        "jp-local-370002": "2030-09-04",
        # Takamatsu City's end (2027-05-01) is stated directly
        # by the mayor himself in the official record of his
        # 2026-09-30 regular press conference ("my term runs
        # until May 1 next year"); its start (2023-05-02) is
        # likewise stated directly by the mayor in his official
        # policy speech of 2023-05-30, and the two values agree
        # with the four-year cycle. Cross-checking the end
        # against the Kagawa Prefectural Election Commission's
        # term-expiry list is still outstanding and is recorded
        # as an open question in the evidence packet.
        "jp-local-372013": "2027-05-01",
        # Ehime Prefecture's fourth term end (2026-11-30) is stated
        # directly in the prefectural election commission's official
        # 2026 election schedule (令和8年中の県選挙日程); its start
        # (2022-12-01) follows the Article 259 proviso chain,
        # anchored by the previous term's expiry (2022-11-30) in
        # the same four-year cycle, and the two values agree.
        "jp-local-380008": "2026-11-30",
        # Kochi Prefecture's end (2027-12-06) is stated directly in
        # the governors' term list of the prefectural election
        # commissions' federation; its start (2023-12-07) follows
        # the Article 259 proviso chain, anchored by the previous
        # term's expiry (2023-12-06), which the prefectural
        # election commission's official election record states
        # as the reason for the 2023 election.
        "jp-local-390003": "2027-12-06",
        # Tokushima City's end (2028-04-17) is stated directly in
        # the Tokushima Prefectural Election Commission's official
        # term-expiry list (as of 2026-01-01).
        "jp-local-362018": "2028-04-17",
        # Kochi City's end (2027-11-29) is stated directly in
        # the city election commission's official term-expiry
        # list.
        "jp-local-392014": "2027-11-29",
        # Tokushima Prefecture's end (2027-05-17) is stated
        # directly in the federation of prefectural election
        # commissions' governor list.
        "jp-local-360007": "2027-05-17",
        # Ibaraki Prefecture's end (2029-09-25) is stated
        # directly in the federation of prefectural election
        # commissions' governor list.
        "jp-local-080004": "2029-09-25",
        # Mito City's end (2027-05-28) is stated directly in
        # the Ibaraki Prefectural Government's official list of
        # municipal executives (as of 2026-11-01).
        "jp-local-082015": "2027-05-28",
        "jp-local-030007": "2027-09-10",
        # Morioka City's end (2027-09-01) is stated directly in the
        # Iwate Prefectural Election Commission's official
        # term-expiry list (as of 2026-11-18); its start
        # (2023-09-02) follows the Article 259 proviso chain,
        # anchored by that stated expiry and the four-year cycle
        # (the 2023 election was a term-expiry election held before
        # the previous term expired on 2023-09-01). No official
        # document stating the start day itself was located; the
        # evidence packet records the chain and the open question.
        "jp-local-032018": "2027-09-01",
        # Gunma Prefecture's end (2027-07-27) is stated directly
        # in the federation of prefectural election commissions'
        # governor list; its start (2023-07-28) is constructed
        # from that printed expiry and the four-year cycle under
        # the Article 259 proviso chain, because no prefectural
        # document printing the start date itself could be
        # found; the construction and limit are recorded in the
        # evidence packet.
        "jp-local-100005": "2027-07-27",
        # Maebashi City's current term end (2028-02-27) is
        # stated directly in the city's official newsletter
        # ("広報まえばし令和8年2月号") and agrees with the
        # Gunma Mayors' Association roster. The mayor resigned
        # on 2025-11-27 and was re-elected in the 2026-01-12
        # snap election, so under Article 259-2 the term is the
        # residue of the 2024 cycle and is not reset.
        "jp-local-102016": "2028-02-27",
        # Ishikawa Prefecture's end (2030-03-26) is stated
        # directly in the prefectural election commission's
        # official term-expiry list (令和12年3月26日) and agrees
        # with the federation of prefectural election
        # commissions' governor list; its start (2026-03-27) is
        # printed directly in the governor's official profile
        # ("令和8年3月27日 石川県知事に就任"), so neither
        # endpoint is a construction.
        "jp-local-170003": "2030-03-26",
        # Kanazawa City's end (2030-03-12) is stated directly
        # in the Ishikawa Prefectural Election Commission's
        # official term-expiry list (令和12年3月12日); its start
        # (2026-03-13) is constructed as the day after the
        # first term's expiry under the Article 259 proviso
        # chain, because no city document printing the start
        # day itself could be found; the construction and
        # limit are recorded in the evidence packet.
        "jp-local-172014": "2030-03-12",
        # Toyama Prefecture's end (2028-11-08) is stated directly
        # in the federation of prefectural election commissions'
        # governor list; its start (2024-11-09) is constructed
        # from the previous term's expiry (2024-11-08) under the
        # Article 259 proviso chain, because no prefectural
        # document printing the start date itself could be
        # found; the construction and limit are recorded in the
        # evidence packet.
        "jp-local-160008": "2028-11-08",
        # Fukui Prefecture's end (2030-01-24) is stated directly
        # in the prefectural election commission's official
        # term-expiry list (令和12年1月24日) and agrees with the
        # federation of prefectural election commissions'
        # governor list. The 2026 election was a vacancy
        # election (the predecessor resigned on 2025-12-04), so
        # under the main text of Article 259 the term runs from
        # the election day itself (2026-01-25); the winner
        # notice and inauguration on 2026-01-28 are separate
        # events, and the evidence packet records the chain.
        "jp-local-180009": "2030-01-24",
        # Fukui City's end (2027-12-22) is stated directly in
        # the Fukui Prefectural Election Commission's official
        # term-expiry list (令和9年12月22日); its start
        # (2023-12-23) is constructed as the day after the
        # previous term's expiry in a term-expiry election, and
        # the construction is recorded in the evidence packet.
        "jp-local-182010": "2027-12-22",
        # Toyama City's start (2025-04-24) is stated directly by
        # the mayor himself in the city's official press
        # conference record of 2025-04-21, and the previous
        # term's expiry (2025-04-23) is stated by the mayor in
        # the record of 2025-02-20; its end (2029-04-23) follows
        # the Article 259 proviso chain from that stated
        # expiry, and the outstanding cross-check against a
        # printed term-expiry list is recorded in the packet.
        "jp-local-162019": "2029-04-23",
        # Yamanashi Prefecture's end (2027-02-16) is stated
        # directly in the federation of prefectural election
        # commissions' governor list; its start (2023-02-17) is
        # constructed from the previous term's expiry
        # (2023-02-16) under the Article 259 proviso chain, and
        # the construction and limit are recorded in the
        # evidence packet.
        "jp-local-190004": "2027-02-16",
        # Gifu cluster stage 1 (Issue #1266): the prefectural election
        # commission states the governor's term end directly (2029-02-05);
        # the mayor's term end is stated in the prefectural commission's
        # municipal-executives list (2030-02-23).
        "jp-local-210005": "2029-02-05",
        "jp-local-212016": "2030-02-23",
        # Shiga cluster stage 1 (Issue #1285): the governor's term end
        # is stated in the federation of prefectural election
        # commissions' governor list (2030-07-19); the mayor's term
        # end is stated directly in the city's official newsletter
        # "Koho Otsu" (2028-01-24).
        "jp-local-250007": "2030-07-19",
        "jp-local-252018": "2028-01-24",
        # Mie cluster stage 1 (Issue #1284): the governor's term
        # end (2029-09-12) is stated directly in the federation
        # of prefectural election commissions' governor list
        # (令和11年9月12日); the Tsu mayor's term end (2027-04-25)
        # is stated directly in the Mie Prefectural Election
        # Commission's election-schedule list (as of 2026-12-04).
        "jp-local-240001": "2029-09-12",
        "jp-local-242012": "2027-04-25",
        # Wakayama cluster stage 1 (Issue #1304): the governor's
        # term end (2029-05-31) is stated directly in the
        # prefectural election commission's term-expiry list
        # (as of 2026-05-01, R11.5.31); the mayor's term end
        # (2030-08-24) is constructed under the Article 259
        # proviso from the previous term's expiry (2026-08-24),
        # printed in the same list, because no post-election
        # official document prints the new expiry directly yet;
        # the construction is recorded in the evidence packet.
        "jp-local-300004": "2029-05-31",
        "jp-local-302015": "2030-08-24",
        # Tottori cluster stage 1 (Issue #1317): both term ends
        # are printed directly in the prefectural election
        # commission's term-expiry lists — the governor's
        # (R9.4.12) in the prefectural list and the mayor's
        # (R12.4.14) in the municipal list.
        "jp-local-310000": "2027-04-12",
        "jp-local-312010": "2030-04-14",
        # Shimane cluster stage 1 (Issue #1318): the governor's
        # term end (2027-04-29) is stated directly in the
        # federation of prefectural election commissions'
        # governor list (令和9年4月29日); the Matsue mayor's
        # term end (2029-04-23) is constructed under the
        # Article 259 proviso from the previous term's expiry
        # (2025-04-23), because no post-election official
        # document prints the new expiry directly yet; the
        # construction is recorded in the evidence packet.
        "jp-local-320005": "2027-04-29",
        "jp-local-322016": "2029-04-23",
        # Yamaguchi cluster stage 1 (Issue #1332): both term
        # ends are printed directly in the prefectural election
        # commission's term-expiry lists — the governor's
        # (R12.2.22) in the prefectural list of term start and
        # expiry dates and the mayor's (R11.11.12) in the list
        # of municipal mayors' term-expiry dates.
        "jp-local-350001": "2030-02-22",
        "jp-local-352039": "2029-11-12",
        # Saga cluster stage 1 (Issue #1333): the governor's term
        # end (2027-01-10) is stated directly in the federation of
        # prefectural election commissions' governor list
        # (令和9年1月10日). The mayor's term end (2029-10-22) is
        # a construction in the Hokkaido sense: no official
        # document prints the expiry directly, but the mayor's own
        # statement at the city's official press conference fixes
        # the first term's start (2021-10-23) and hence its expiry
        # (2025-10-22), the 2025 election was a term-expiry
        # election (uncontested, per the city election
        # commission's official meeting materials), and Article
        # 259's proviso plus the four-year term fix 2025-10-23 to
        # 2029-10-22. The evidence packet records the full chain
        # and the outstanding direct-print cross-check (#706).
        "jp-local-410000": "2027-01-10",
        "jp-local-412015": "2029-10-22",
        # Oita cluster stage 1 (Issue #1347): both term ends are
        # printed directly. The governor's expiry (2027-04-27)
        # appears in both the federation of prefectural election
        # commissions' governor list (令和9年4月27日) and the
        # Oita Prefectural Election Commission's term-expiry list.
        # The mayor's expiry (2027-04-22) appears in both the
        # prefecture's municipal handbook (FY2025 edition,
        # mayors' roster as of 2025-07-01) and the same
        # term-expiry list. Stage 0 had composed the mayor's term
        # as 2023-04-24 to 2027-04-23 from the first day at the
        # office; the handbook prints the inauguration date
        # itself (2023-04-23, the election day — the mayoralty
        # was vacant after the predecessor resigned on
        # 2023-03-02, so the term runs from the election day
        # under Article 259's main text), and the composed
        # values were corrected to the printed ones.
        "jp-local-440001": "2027-04-27",
        "jp-local-442011": "2027-04-22",
        # Nagasaki cluster stage 1 (Issue #1346): both term
        # ends are printed directly — the governor's
        # (2030-03-01) on the prefecture's official election
        # page, which states the next governor's term runs to
        # 1 March 2030, and the mayor's (2027-04-25) in the
        # prefecture's official roster of municipal mayors,
        # cross-checked against the prefecture's term-expiry
        # list.
        "jp-local-420000": "2030-03-01",
        "jp-local-422010": "2027-04-25",
        # Kagoshima cluster stage 1 (Issue #1362): the
        # governor's term end (2028-07-27) is printed directly
        # in the prefectural election commission's official
        # term-expiry list (令和10年7月27日); the mayor's term
        # end (2028-12-22) is printed directly in the
        # prefecture's official roster of municipal mayors'
        # terms (長の任期等).
        "jp-local-460001": "2028-07-27",
        "jp-local-462012": "2028-12-22",
        # Miyazaki cluster stage 1 (Issue #1361): the
        # governor's expiry (2027-01-20) is printed directly
        # in the prefectural election commission's official
        # term-expiry list (as of 2026-01-01). The mayor's
        # expiry (2030-02-05) is a construction: no official
        # document prints the second term's expiry, so it
        # follows the four-year term from the start
        # (2026-02-06), which itself follows Article 259's
        # proviso after the first term's printed expiry
        # (2026-02-05) in the same list. Both constructions
        # are recorded in the evidence packets.
        "jp-local-450006": "2027-01-20",
        "jp-local-452017": "2030-02-05",
        # Okinawa cluster stage 1 (Issue #1376): the
        # governor's expiry (2030-09-29) is printed directly
        # in the federation of prefectural election
        # commissions' governor list (令和12年9月29日). The
        # Naha mayor's expiry (2030-11-15) is a construction:
        # no official document prints the second term's
        # expiry, so it follows the four-year term from the
        # start (2026-11-16), which itself follows Article
        # 259's proviso after the first term's expiry
        # (2026-11-15) printed directly in the city election
        # commission's election record page. Both
        # constructions are recorded in the evidence packets.
        "jp-local-470007": "2030-09-29",
        "jp-local-472018": "2030-11-15",
        # Nara cluster stage 1 (Issue #1303): the governor's term
        # end (2027-05-02) is stated directly in the federation of
        # prefectural election commissions' governor list
        # (令和9年5月2日); the mayor's term end (2029-07-30) is
        # stated directly in the city election commission's list
        # of past winners (令11.7.30).
        "jp-local-290009": "2027-05-02",
        "jp-local-292010": "2029-07-30",
        # Kofu City's end (2027-02-01) is stated directly in
        # the Ministry of Internal Affairs and Communications'
        # term-expiry survey (Reiwa 8 edition); its start
        # (2023-02-02) is constructed from the previous term's
        # expiry (2023-02-01), stated on the city election
        # commission's official page, under the Article 259
        # proviso chain.
        "jp-local-192015": "2027-02-01",
        # Nagano Prefecture's end (2030-08-31) is stated
        # directly in the prefectural election commission's
        # official term-expiry list (令和12年8月31日) and agrees
        # with the federation of prefectural election
        # commissions' governor list; its start (2026-09-01)
        # is printed directly in the prefecture's official
        # list of past governors (the fourth term is shown as
        # ending 2026-08-31 and the fifth as starting
        # 2026-09-01), so neither endpoint is a construction.
        "jp-local-200000": "2030-08-31",
        # Nagano City's end (2029-11-10) is stated directly in
        # the city's official list of past mayors ("term until
        # 2029-11-10") and in the Nagano Prefectural Election
        # Commission's official term-expiry list
        # (令和11年11月10日); its start (2025-11-11) is
        # printed directly in the same list of past mayors,
        # so neither endpoint is a construction.
        "jp-local-202011": "2029-11-10",
    }
    # Ehime has two terms for the same office now: the dict above
    # holds the fourth term's end, and the fifth term's end is
    # looked up by term id. The fifth term's end (2030-11-30) is
    # stated directly in the federation of prefectural election
    # commissions' governor list and agrees with the four-year
    # arithmetic from its start (2026-12-01).
    # Maebashi City likewise has two terms: the dict above holds
    # the current term's end, and the first term's end is looked
    # up by term id. The first term ended on 2025-11-27, the day
    # the mayor's resignation took effect, not at the original
    # expiry.
    expected_term_ends_by_term = {
        "jp-local-380008-executive-2026-12-01": "2030-11-30",
        "jp-local-431001-executive-2026-12-03": "2030-12-02",
        "jp-local-102016-executive-2024-02-28": "2025-11-27",
    }
    for term in terms:
        assert term["term_end"] == expected_term_ends_by_term.get(
            term["id"], expected_term_ends[term["municipality_id"]]
        )

    packets_by_subject = {packet["subject_id"]: packet for packet in packets}
    for term in terms:
        packet = packets_by_subject[term["id"]]
        term_end_claims = [
            claim for claim in packet["claims"] if claim["field"] == "term_end"
        ]
        assert len(term_end_claims) == 1
        assert term_end_claims[0]["decision"] == "accepted"
        assert set(term_end_claims[0]["source_ids"]) <= known_sources
        assert set(term_end_claims[0]["source_ids"]) <= set(term["sources"])


def test_executive_term_starts_follow_statutory_counting() -> None:
    from datetime import date, timedelta

    terms = load_json("data/entities/executives/executive_terms.json")
    packets = load_json("data/entities/executives/evidence_packets.json")
    known_sources = source_ids()

    # Term starts follow the counting rule of Article 259 of the Public
    # Offices Election Act; each four-year term ends the day before the
    # fourth anniversary of its start. The Fukuoka governor's second
    # term starts on 2025-04-11 (the day after the first term expired);
    # the earlier value 2025-04-14 was the 2021 election-proclamation
    # date plus four years and was corrected under Issue #676. The
    # record ID keeps the original date as an opaque identifier.
    expected_term_starts = {
        "jp-local-092010": "2024-11-28",
        "jp-local-090000": "2024-12-09",
        "jp-local-130001": "2024-07-31",
        "jp-local-131040": "2026-11-24",
        "jp-local-062014": "2023-09-28",
        "jp-local-400009": "2025-04-11",
        "jp-local-401307": "2022-12-07",
        "jp-local-401005": "2023-02-20",
        "jp-local-230006": "2023-02-15",
        "jp-local-231002": "2024-11-24",
        "jp-local-232114": "2024-02-19",
        "jp-local-010006": "2023-04-23",
        "jp-local-012041": "2025-09-26",
        "jp-local-011002": "2023-05-02",
        "jp-local-270008": "2023-04-09",
        "jp-local-271004": "2026-02-09",
        "jp-local-271403": "2023-06-09",
        "jp-local-140007": "2023-04-23",
        "jp-local-141003": "2026-10-18",
        "jp-local-141305": "2025-11-19",
        "jp-local-110001": "2023-08-31",
        "jp-local-111007": "2025-05-27",
        "jp-local-112038": "2026-02-09",
        "jp-local-120006": "2025-04-05",
        "jp-local-121002": "2025-03-21",
        "jp-local-280003": "2024-11-17",
        "jp-local-281000": "2025-11-20",
        "jp-local-040002": "2025-11-21",
        "jp-local-041009": "2025-08-22",
        "jp-local-221007": "2023-04-13",
        "jp-local-220001": "2024-05-26",
        "jp-local-221309": "2023-05-01",
        "jp-local-340006": "2025-11-29",
        "jp-local-341002": "2023-04-12",
        "jp-local-261009": "2024-02-25",
        "jp-local-260002": "2026-04-16",
        "jp-local-330001": "2024-11-12",
        "jp-local-331007": "2025-10-09",
        "jp-local-430005": "2024-04-16",
        "jp-local-431001": "2022-12-03",
        "jp-local-151009": "2026-11-18",
        "jp-local-150002": "2026-06-10",
        "jp-local-052019": "2025-04-12",
        "jp-local-050008": "2025-04-20",
        "jp-local-060003": "2025-02-14",
        "jp-local-070009": "2026-11-12",
        "jp-local-020001": "2023-06-29",
        "jp-local-022012": "2023-06-04",
        "jp-local-382019": "2026-11-28",
        "jp-local-072010": "2025-12-08",
        "jp-local-030007": "2023-09-11",
        "jp-local-370002": "2026-09-05",
        "jp-local-372013": "2023-05-02",
        "jp-local-380008": "2022-12-01",
        "jp-local-390003": "2023-12-07",
        "jp-local-362018": "2024-04-18",
        "jp-local-392014": "2023-11-30",
        "jp-local-360007": "2023-05-18",
        "jp-local-080004": "2025-09-26",
        "jp-local-082015": "2023-05-29",
        "jp-local-032018": "2023-09-02",
        "jp-local-100005": "2023-07-28",
        # Maebashi City's current term start is 2026-01-13,
        # following the city's own explanation (wire report)
        # and the certificate ceremony date in the city's
        # newsletter; no official document printing the start
        # day was located, so the packet keeps that
        # confirmation as an open question.
        "jp-local-102016": "2026-01-13",
        # Ishikawa Prefecture's start (2026-03-27) is printed
        # directly in the governor's official profile as the
        # inauguration date, and is also the day after the
        # previous term's expiry under the Article 259 proviso.
        "jp-local-170003": "2026-03-27",
        # Kanazawa City's start (2026-03-13) is the day after
        # the first term's expiry (2026-03-12) under the
        # Article 259 proviso; no city document printing the
        # start day itself was located, so the packet keeps
        # that confirmation as an open question.
        "jp-local-172014": "2026-03-13",
        "jp-local-160008": "2024-11-09",
        "jp-local-162019": "2025-04-24",
        # Yamanashi Prefecture's start (2023-02-17) is the day
        # after the previous term's expiry (2023-02-16) under
        # the Article 259 proviso; the expiry is stated in the
        # federation of prefectural election commissions'
        # governor list and on the Kofu City election
        # commission's official page.
        "jp-local-190004": "2023-02-17",
        # Gifu cluster stage 1 (Issue #1266): the governor's profile
        # states the inauguration date (2025-02-06), which also follows
        # Article 259's proviso after the previous term expired on
        # 2025-02-05; the mayor's start is the day after the previous
        # term expired (2026-02-23) in a term-expiry election.
        "jp-local-210005": "2025-02-06",
        "jp-local-212016": "2026-02-24",
        # Shiga cluster stage 1 (Issue #1285): the governor's profile
        # states the inauguration date (2026-07-20), which also follows
        # Article 259's proviso after the previous term expired on
        # 2026-07-19; the mayor's start is stated directly in the
        # city's official newsletter "Koho Otsu" (2024-01-25).
        "jp-local-250007": "2026-07-20",
        "jp-local-252018": "2024-01-25",
        # Mie cluster stage 1 (Issue #1284): both starts are
        # constructions under the Article 259 proviso in
        # term-expiry elections — the governor's from the
        # previous term's expiry (2025-09-12), the Tsu mayor's
        # from the previous term's expiry (2023-04-25), the
        # latter derived by counting back four years from the
        # expiry the prefectural commission prints directly.
        "jp-local-240001": "2025-09-13",
        "jp-local-242012": "2023-04-26",
        # Wakayama cluster stage 1 (Issue #1304): the governor's
        # start (2025-06-01) is the election day itself: the
        # 2025 election filled the vacancy left by the
        # predecessor's death in office, so the main text of
        # Article 259 applies; the winner notification and
        # inauguration followed on 2025-06-03. The mayor's
        # start (2026-08-25) is stated directly in the mayor's
        # official profile and also follows Article 259's
        # proviso after the previous term expired on
        # 2026-08-24.
        "jp-local-300004": "2025-06-01",
        "jp-local-302015": "2026-08-25",
        # Shimane cluster stage 1 (Issue #1318): the
        # governor's start (2023-04-30) follows Article 259's
        # proviso after the previous term expired on
        # 2023-04-29 (the prefectural gazette extra No. 34
        # states the election was held on term expiry); the
        # Matsue mayor's start (2025-04-24) follows the same
        # proviso after the previous term expired on
        # 2025-04-23. Both constructions are recorded in the
        # evidence packets.
        "jp-local-320005": "2023-04-30",
        "jp-local-322016": "2025-04-24",
        "jp-local-410000": "2023-01-11",
        "jp-local-412015": "2025-10-23",
        # Oita cluster stage 1 (Issue #1347): the governor's
        # start (2023-04-28) is the inauguration day confirmed
        # in the prefecture's official public-relations feature
        # (first day at the office / inauguration ceremony);
        # the mayor's start (2023-04-23) is printed directly
        # as the inauguration date in the prefecture's
        # municipal handbook (see the term-end note above).
        "jp-local-440001": "2023-04-28",
        "jp-local-442011": "2023-04-23",
        # Nagasaki cluster stage 1 (Issue #1346): both term
        # starts are printed directly — the governor's
        # (2026-03-02) on the prefecture's official election
        # page and the mayor's (2023-04-26) in the
        # prefecture's official roster of municipal mayors.
        "jp-local-420000": "2026-03-02",
        "jp-local-422010": "2023-04-26",
        # Kagoshima cluster stage 1 (Issue #1362): the
        # governor's start (2024-07-28) is a construction
        # under the Article 259 proviso from the first term's
        # expiry (2024-07-27), printed in the prefectural
        # gazette's election commission notice; the mayor's
        # start (2024-12-23) is printed directly in the
        # prefecture's official roster of municipal mayors'
        # terms (長の任期等).
        "jp-local-460001": "2024-07-28",
        "jp-local-462012": "2024-12-23",
        # Miyazaki cluster stage 1 (Issue #1361): the
        # governor's start (2023-01-21) is a construction
        # under Article 259 as the day after the previous
        # term's expiry (2023-01-20) in the term chain; no
        # official document printing the start day itself
        # was located, and the construction is recorded in
        # the evidence packet. The mayor's start
        # (2026-02-06) follows the same proviso after the
        # first term's expiry (2026-02-05), printed directly
        # in the prefectural election commission's
        # term-expiry list.
        "jp-local-450006": "2023-01-21",
        "jp-local-452017": "2026-02-06",
        # Okinawa cluster stage 1 (Issue #1376): the
        # governor's start (2026-09-30) is a construction
        # under Article 259 as the day after the predecessor's
        # expiry (2026-09-29); no prefectural document
        # printing the start day itself was located, and the
        # construction is recorded in the evidence packet
        # (the governor profile page was updated that day).
        # The Naha mayor's start (2026-11-16) follows the
        # same proviso after the first term's expiry
        # (2026-11-15), printed directly in the city election
        # commission's election record page.
        "jp-local-470007": "2026-09-30",
        "jp-local-472018": "2026-11-16",
        # Yamaguchi cluster stage 1 (Issue #1332): the
        # governor's start (2026-02-23) is printed directly as
        # the term's first day in the prefectural election
        # commission's term-expiry list; the Yamaguchi mayor's
        # start (2025-11-13) is the day after the previous
        # term's expiry (2025-11-12) in the term chain from
        # the first term's start (2021-11-13), recorded as a
        # construction in the evidence packet.
        "jp-local-350001": "2026-02-23",
        "jp-local-352039": "2025-11-13",
        "jp-local-290009": "2023-05-03",
        "jp-local-292010": "2025-07-31",
        # Tottori cluster stage 1 (Issue #1317): the governor's
        # start (2023-04-13) is printed directly as the term's
        # first day in the prefectural election commission's
        # term-expiry list; the mayor's start (2026-04-15) is
        # stated directly in the mayor's official inauguration
        # greeting ("from 15 April 2026").
        "jp-local-310000": "2023-04-13",
        "jp-local-312010": "2026-04-15",
        # Kofu City's start (2023-02-02) is the day after the
        # previous term's expiry (2023-02-01) under the
        # Article 259 proviso; the expiry is stated on the
        # city election commission's official page.
        "jp-local-192015": "2023-02-02",
        # Fukui Prefecture's start (2026-01-25) is the election
        # day itself: the 2026 election filled the vacancy left
        # by the predecessor's resignation, so the main text of
        # Article 259 applies (the Shizuoka and Hyogo
        # vacancy-election constructions); the winner notice
        # and inauguration followed on 2026-01-28.
        "jp-local-180009": "2026-01-25",
        # Fukui City's start (2023-12-23) is the day after the
        # previous term's expiry (2023-12-22) under the
        # Article 259 proviso; the construction is recorded in
        # the evidence packet.
        "jp-local-182010": "2023-12-23",
        # Nagano Prefecture's start (2026-09-01) is printed
        # directly in the prefecture's official list of past
        # governors (the fifth term is shown as starting
        # 2026-09-01, the day after the fourth term's printed
        # expiry 2026-08-31), and the governor stated at his
        # 1 September 2026 press conference that the fifth
        # term started that day; the Article 259 proviso chain
        # agrees.
        "jp-local-200000": "2026-09-01",
        # Nagano City's start (2025-11-11) is printed
        # directly in the city's official list of past mayors
        # (the second term is shown as starting 2025-11-11,
        # the day after the first term's printed expiry
        # 2025-11-10); the Article 259 proviso chain agrees.
        "jp-local-202011": "2025-11-11",
    }
    # Ehime has two terms for the same office now: the dict above
    # holds the fourth term's start, and the fifth term's start is
    # looked up by term id. Maebashi City's dict entry above
    # holds the current term's start; its first term's start
    # (2024-02-28, stated in the Gunma Mayors' Association
    # roster and fixed by the Article 259 proviso) is looked up
    # by term id.
    expected_term_starts_by_term = {
        "jp-local-380008-executive-2026-12-01": "2026-12-01",
        "jp-local-431001-executive-2026-12-03": "2026-12-03",
        "jp-local-102016-executive-2024-02-28": "2024-02-28",
    }
    for term in terms:
        assert term["term_start"] == expected_term_starts_by_term.get(
            term["id"], expected_term_starts[term["municipality_id"]]
        )
        if term["municipality_id"] == "jp-local-271004":
            # Osaka City's current term is the residue of the 2023
            # cycle after a resignation and snap re-election, so the
            # four-year arithmetic does not apply: the end is the
            # 2027-04-08 expiry published by the city election
            # commission (asserted in the term-ends test above).
            continue
        if term["municipality_id"] == "jp-local-102016":
            # Maebashi City's two terms do not follow the four-year
            # arithmetic either: the first term ended early with
            # the mayor's resignation on 2025-11-27, and the
            # current term is the residue of the 2024 cycle after
            # the snap re-election, ending at the original
            # 2028-02-27 expiry (asserted in the term-ends test
            # above).
            continue
        start = date.fromisoformat(term["term_start"])
        expected_end = start.replace(year=start.year + 4) - timedelta(days=1)
        assert term["term_end"] == expected_end.isoformat()

    packets_by_subject = {packet["subject_id"]: packet for packet in packets}
    governor = next(
        term for term in terms if term["municipality_id"] == "jp-local-400009"
    )
    packet = packets_by_subject[governor["id"]]
    start_claims = [
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    ]
    assert len(start_claims) == 1
    assert start_claims[0]["decision"] == "accepted"
    assert set(start_claims[0]["source_ids"]) <= known_sources
    assert set(start_claims[0]["source_ids"]) <= set(governor["sources"])


def test_manifesto_readiness_is_not_confused_with_progress() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    by_municipality = {term["municipality_id"]: term for term in terms}

    assert by_municipality["jp-local-400009"]["manifesto_source_ids"] == [
        "fukuoka-pref-governor-election-2025-bulletin",
    ]
    assert by_municipality["jp-local-401307"]["manifesto_source_ids"] == [
        "fukuoka-city-mayor-election-2022-bulletin",
        "fukuoka-city-mayor-manifesto-2022-go2senkyo-archive",
    ]
    assert by_municipality["jp-local-401005"]["manifesto_source_ids"] == [
        "kitakyushu-mayor-election-2023-bulletin",
        "kitakyushu-mayor-candidate-2023-manifesto-v13-archive",
    ]
    assert by_municipality["jp-local-231002"]["manifesto_source_ids"] == [
        "nagoya-city-mayor-election-2024-bulletin",
    ]
    assert by_municipality["jp-local-011002"]["manifesto_source_ids"] == [
        "sapporo-city-mayor-election-2023-bulletin",
    ]
    # Osaka City's source is the February 2026 snap-election bulletin:
    # Issue #772 chose the most recent election's bulletin as the
    # primary source for the current mayor's promises.
    assert by_municipality["jp-local-271004"]["manifesto_source_ids"] == [
        "osaka-city-mayor-election-2026-bulletin",
    ]
    # Toyota City registers no manifesto source: the 2024 bulletin is
    # not extant as an official web publication and no verifiable
    # candidate publication was found (see the source search record).
    assert by_municipality["jp-local-232114"]["manifesto_source_ids"] == []
    # Asahikawa City registers no manifesto source either: the 2025
    # bulletin has no official web publication and no verifiable
    # candidate publication was found (see the source search record).
    assert by_municipality["jp-local-012041"]["manifesto_source_ids"] == []
    # Osaka Prefecture registers the 2026 re-election bulletin: the
    # promise stage (Issue #772) decided that the promises shown to
    # voters at the most recent election are the appropriate source,
    # even though the term itself started with the 2023 election. The
    # 2023 bulletin remains reachable but unregistered (see the
    # source search record).
    assert by_municipality["jp-local-270008"]["manifesto_source_ids"] == [
        "osaka-pref-governor-election-2026-bulletin",
    ]
    # Sakai City registers no manifesto source either: the 2023
    # bulletin has no official web publication and no verifiable
    # candidate publication was found (see the source search record).
    assert by_municipality["jp-local-271403"]["manifesto_source_ids"] == []
    # Kanagawa Prefecture registers the 2023 bulletin: the promise
    # stage (Issue #798) transcribed the image-only candidate panel
    # from rendered images at multiple resolutions and connected the
    # bulletin to the governor's term.
    assert by_municipality["jp-local-140007"]["manifesto_source_ids"] == [
        "kanagawa-pref-governor-election-2023-bulletin",
    ]
    # Yokohama City's source is the October 2026 vacancy-election
    # bulletin: Issue #798 registered the promises of the mayor elected
    # in that election from the official bulletin itself.
    assert by_municipality["jp-local-141003"]["manifesto_source_ids"] == [
        "yokohama-city-mayor-election-2026-bulletin",
    ]
    # Kawasaki City's source is the 2025 election bulletin as reprinted
    # in the city election commission's official election record
    # (Chapter 8): the standalone bulletin PDF is not extant because
    # the city's election special site is replaced at each election,
    # but the record reprints the bulletin itself and stays reachable
    # on the official site, so the reprint is registered as the source
    # with its provenance stated in the catalog and evidence packets.
    assert by_municipality["jp-local-141305"]["manifesto_source_ids"] == [
        "kawasaki-city-mayor-election-2025-bulletin",
    ]
    # Saitama Prefecture registers the 2023 bulletin: the promise
    # stage (Issue #822) measured the bulletin PDF (the text layer
    # holds only the election commission's boilerplate; the candidate
    # panels are image-only), transcribed Governor Ono's panel from
    # rendered images at multiple resolutions and connected the
    # bulletin to the governor's term.
    assert by_municipality["jp-local-110001"]["manifesto_source_ids"] == [
        "saitama-pref-governor-election-2023-bulletin",
    ]
    # Saitama City registers the 2025 bulletin: the city election
    # commission publishes the bulletin PDF on its official past-results
    # page, and Issue #822 transcribed the image-only candidate panel
    # from rendered images at multiple resolutions.
    assert by_municipality["jp-local-111007"]["manifesto_source_ids"] == [
        "saitama-city-mayor-election-2025-bulletin",
    ]
    # Kawaguchi City's source is the February 2026 election bulletin
    # itself, published as a standalone PDF on the city's official
    # election-result page: Issue #822 registered the promises of the
    # mayor elected in that election from the bulletin panel.
    assert by_municipality["jp-local-112038"]["manifesto_source_ids"] == [
        "kawaguchi-city-mayor-election-2026-bulletin",
    ]
    # Chiba Prefecture's stage 3 (Issue #842) registered the 2025
    # bulletin: the candidate panels are image-only (the text layer
    # is effectively absent), so the governor's promises were
    # registered by visual transcription of the rendered pages.
    assert by_municipality["jp-local-120006"]["manifesto_source_ids"] == [
        "chiba-pref-governor-election-2025-bulletin",
    ]
    # Kobe City registers the 2025 bulletin: the Hyogo cluster's
    # stage 3 (Issue #862) transcribed the image-only candidate
    # panel from rendered images at multiple resolutions and
    # connected the bulletin to the mayor's term.
    assert by_municipality["jp-local-281000"]["manifesto_source_ids"] == [
        "kobe-city-mayor-election-2025-bulletin",
    ]
    # Sendai City registers the 2025 bulletin: the Miyagi cluster's
    # stage 3 (Issue #881) confirmed the bulletin in the archived
    # copy of the city's official election-period URL (the live
    # page has been removed) and connected it to the mayor's term.
    assert by_municipality["jp-local-041009"]["manifesto_source_ids"] == [
        "sendai-city-mayor-election-2025-bulletin",
    ]
    # Hamamatsu City registers the 2023 bulletin: the Shizuoka
    # cluster's stage 3 (Issue #900) transcribed the image-only
    # candidate panel from rendered images at multiple resolutions
    # and connected the bulletin to the mayor's term.
    assert by_municipality["jp-local-221309"]["manifesto_source_ids"] == [
        "hamamatsu-city-mayor-election-2023-bulletin",
    ]
    # Okayama City registers the 2025 bulletin: the promise stage
    # (Issue #974) confirmed the live official PDF is 404 and the
    # Wayback capture of the official URL cannot be replayed, but
    # the go2senkyo CDN copy of the same bulletin is byte-identical
    # to that capture (SHA-1 digest match against the Wayback CDX
    # record), so the bulletin was registered from the verified
    # copy and connected to the mayor's term.
    assert by_municipality["jp-local-331007"]["manifesto_source_ids"] == [
        "okayama-city-mayor-election-2025-bulletin",
    ]
    # Morioka City registers no manifesto source: the 2023 bulletin
    # is not extant on the city election commission's current
    # official page and no Wayback capture of the official URL was
    # found; a copy on a private election site exists but its
    # provenance cannot be verified against an official capture, so
    # it is not adopted as a primary source (see the source search
    # record; the question is revisited at stage 3).
    assert by_municipality["jp-local-032018"]["manifesto_source_ids"] == []
    # Aomori City registers no manifesto source either: the 2023
    # bulletin issuance ordinance exists, but the bulletin itself
    # could not be located on the current official pages, in the
    # prefectural election record or in the archived captures
    # checked at stage 1 (see the source search record; the full
    # search is stage 3).
    assert by_municipality["jp-local-022012"]["manifesto_source_ids"] == []
    # Matsuyama City registers the 2026 bulletin: it was published
    # on the city election commission's official page during the
    # election (confirmed at stage 0) and removed after the
    # election, but the Wayback Machine capture of the official
    # URL was retrieved and visually confirmed, so the bulletin is
    # connected to the mayor's term at stage 1 (the Sendai City
    # archived-copy precedent).
    assert by_municipality["jp-local-382019"]["manifesto_source_ids"] == [
        "matsuyama-city-mayor-election-2026-bulletin",
    ]
    # Takamatsu City registers the 2023 bulletin: the bulletin was
    # issued and distributed (documented in the city election
    # commission's own results record) but is not extant on the
    # commission's current official page. At stage 3 a full CDX
    # enumeration of the city's election section located the
    # Wayback capture of the official bulletin URL taken on
    # 2023-04-19 during the election period, and the retrieved
    # file proved byte-identical to the copy on a private election
    # site recorded at stage 1, so the archived capture of the
    # official URL is registered as the primary source.
    assert by_municipality["jp-local-372013"]["manifesto_source_ids"] == [
        "takamatsu-city-mayor-election-2023-bulletin",
    ]
    # Tokushima City registers the 2024 bulletin: at stage 3 the
    # candidate pages of the copy reproduced as a reference annex
    # in the city election commission's own results record were
    # visually confirmed against the official vote results, and
    # the record file proved byte-identical to the Wayback
    # capture of the official URL, so the reproduced bulletin in
    # the official record is registered as the primary source
    # (the Kawasaki precedent).
    assert by_municipality["jp-local-362018"]["manifesto_source_ids"] == [
        "tokushima-city-mayor-election-2024-bulletin",
    ]
    # Kochi City: the 2023 bulletin could not be located on the
    # city's current official pages at the stage-1 initial
    # search (the city publishes no election record of its own
    # for the 2023 mayoral election), so no source is connected
    # yet; the full search is stage 3.
    assert by_municipality["jp-local-392014"]["manifesto_source_ids"] == []
    # Tokushima Prefecture: the official bulletin survives on
    # the prefectural election commission's current official
    # results page and is registered with its SHA-256 digest.
    assert by_municipality["jp-local-360007"]["manifesto_source_ids"] == [
        "tokushima-pref-governor-election-2023-bulletin"
    ]
    # Ibaraki Prefecture: the official bulletin survives on
    # the prefectural election commission's current official
    # candidate page and is registered as a source; its
    # SHA-256 digest is captured in stage 3.
    assert by_municipality["jp-local-080004"]["manifesto_source_ids"] == [
        "ibaraki-pref-governor-election-2025-bulletin"
    ]
    # Mito City: the stage-1 initial search could not locate
    # the 2023 bulletin on the city's current official pages,
    # but the stage-3 full search identified it as a Wayback
    # Machine capture of the city's official PDF (digest-
    # matched against the go2senkyo copy), so the bulletin is
    # now connected to the term.
    assert by_municipality["jp-local-082015"]["manifesto_source_ids"] == [
        "mito-city-mayor-election-2023-bulletin"
    ]
    # Ehime Prefecture registers the 2026 bulletin on the fifth
    # term, which started 2026-12-01 (Issue #706). The list order
    # puts the fifth term after the fourth, so the
    # by_municipality lookup above resolves to the fifth term;
    # the fourth term keeps no manifesto source because it rests
    # on the 2022 election.
    assert by_municipality["jp-local-380008"]["manifesto_source_ids"] == [
        "ehime-pref-governor-election-2026-bulletin",
    ]
    # Kumamoto City registers the 2026 bulletin on the fourth
    # term, which started 2026-12-03 (Issue #706). The list order
    # puts the fourth term after the third, so the
    # by_municipality lookup above resolves to the fourth term;
    # the third term keeps no manifesto source because it rests
    # on the 2022 election.
    assert by_municipality["jp-local-431001"]["manifesto_source_ids"] == [
        "kumamoto-city-mayor-election-2026-bulletin",
    ]
    # Gunma Prefecture registers the 2023 bulletin: it survives
    # on the prefectural election commission's official
    # candidate-information page and is registered with its
    # SHA-256 digest (Issue #1208).
    assert by_municipality["jp-local-100005"]["manifesto_source_ids"] == [
        "gunma-pref-governor-election-2023-bulletin",
    ]
    # Maebashi City registers the 2026 snap-election bulletin on
    # the current term (the by_municipality lookup resolves to
    # the current term; the list order puts it after the
    # completed first term). The bulletin is live on the city's
    # current official site and is byte-identical to its
    # election-period Wayback capture (Issue #1208, stage 3).
    assert by_municipality["jp-local-102016"]["manifesto_source_ids"] == [
        "maebashi-city-mayor-election-2026-bulletin"
    ]


def test_every_executive_has_evidence_and_known_sources() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    packets = load_json("data/entities/executives/evidence_packets.json")
    known_sources = source_ids()

    assert {packet["subject_id"] for packet in packets} == {
        term["id"] for term in terms
    }
    for term in terms:
        assert set(term["sources"]) <= known_sources
        assert set(term["manifesto_source_ids"]) <= known_sources
    for packet in packets:
        assert packet["open_questions"]
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= known_sources
