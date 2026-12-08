import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def validate(schema_path, value):
    validator = Draft202012Validator(
        load(schema_path),
        format_checker=FormatChecker(),
    )
    return list(validator.iter_errors(value))


def test_manifesto_source_search_fixture_is_registered_and_linked():
    fixture = load("data/examples/manifesto_source_search.example.json")
    executive_term = load("data/examples/executive_term.example.json")
    source = load("data/examples/source.example.json")

    assert validate("schemas/manifesto_source_search.schema.json", fixture) == []
    assert fixture["executive_term_id"] == executive_term["id"]
    assert set(fixture["checked_source_ids"]) == {source["id"]}
    assert fixture["manifesto_source_ids_found"] == []
    assert fixture["nonexistence_claim"] is False


def test_manifesto_source_searches_match_contract_and_safety_boundary():
    searches = load("data/entities/executives/manifesto_source_searches.json")

    assert len(searches) == 99
    assert {search["executive_term_id"] for search in searches} == {
        "jp-local-350001-executive-2026-02-23",
        "jp-local-352039-executive-2025-11-13",
        "jp-local-410000-executive-2023-01-11",
        "jp-local-412015-executive-2025-10-23",
        "jp-local-440001-executive-2023-04-28",
        "jp-local-442011-executive-2023-04-23",
        "jp-local-420000-executive-2026-03-02",
        "jp-local-422010-executive-2023-04-26",
        "jp-local-460001-executive-2024-07-28",
        "jp-local-462012-executive-2024-12-23",
        "jp-local-450006-executive-2023-01-21",
        "jp-local-452017-executive-2026-02-06",
        "jp-local-200000-executive-2026-09-01",
        "jp-local-202011-executive-2025-11-11",
        "jp-local-170003-executive-2026-03-27",
        "jp-local-172014-executive-2026-03-13",
        "jp-local-130001-executive-2024-07-31",
        "jp-local-131040-executive-2026-11-24",
        "jp-local-100005-executive-2023-07-28",
        "jp-local-102016-executive-2026-01-13",
        "jp-local-160008-executive-2024-11-09",
        "jp-local-162019-executive-2025-04-24",
        "jp-local-180009-executive-2026-01-25",
        "jp-local-182010-executive-2023-12-23",
        "jp-local-092010-executive-2024-11-28",
        "jp-local-090000-executive-2024-12-09",
        "jp-local-082015-executive-2023-05-29",
        "jp-local-080004-executive-2025-09-26",
        "jp-local-032018-executive-2023-09-02",
        "jp-local-022012-executive-2023-06-04",
        "jp-local-382019-executive-2026-11-28",
        "jp-local-060003-executive-2025-02-14",
        "jp-local-062014-executive-2023-09-28",
        "jp-local-400009-executive-2025-04-14",
        "jp-local-401307-executive-2022-12-07",
        "jp-local-401005-executive-2023-02-20",
        "jp-local-230006-executive-2023-02-15",
        "jp-local-231002-executive-2024-11-24",
        "jp-local-232114-executive-2024-02-19",
        "jp-local-012041-executive-2025-09-26",
        "jp-local-011002-executive-2023-05-02",
        "jp-local-010006-executive-2023-04-23",
        "jp-local-270008-executive-2023-04-09",
        "jp-local-271004-executive-2026-02-09",
        "jp-local-271403-executive-2023-06-09",
        "jp-local-141003-executive-2026-10-18",
        "jp-local-140007-executive-2023-04-23",
        "jp-local-141305-executive-2025-11-19",
        "jp-local-110001-executive-2023-08-31",
        "jp-local-111007-executive-2025-05-27",
        "jp-local-112038-executive-2026-02-09",
        "jp-local-120006-executive-2025-04-05",
        "jp-local-121002-executive-2025-03-21",
        "jp-local-280003-executive-2024-11-17",
        "jp-local-281000-executive-2025-11-20",
        "jp-local-041009-executive-2025-08-22",
        "jp-local-040002-executive-2025-11-21",
        "jp-local-220001-executive-2024-05-26",
        "jp-local-221309-executive-2023-05-01",
        "jp-local-221007-executive-2023-04-13",
        "jp-local-341002-executive-2023-04-12",
        "jp-local-340006-executive-2025-11-29",
        "jp-local-260002-executive-2026-04-16",
        "jp-local-261009-executive-2024-02-25",
        "jp-local-330001-executive-2024-11-12",
        "jp-local-150002-executive-2026-06-10",
        "jp-local-151009-executive-2026-11-18",
        "jp-local-331007-executive-2025-10-09",
        "jp-local-431001-executive-2026-12-03",
        "jp-local-430005-executive-2024-04-16",
        "jp-local-052019-executive-2025-04-12",
        "jp-local-050008-executive-2025-04-20",
        "jp-local-070009-executive-2026-11-12",
        "jp-local-020001-executive-2023-06-29",
        "jp-local-030007-executive-2023-09-11",
        "jp-local-370002-executive-2026-09-05",
        "jp-local-372013-executive-2023-05-02",
        "jp-local-380008-executive-2026-12-01",
        "jp-local-390003-executive-2023-12-07",
        "jp-local-362018-executive-2024-04-18",
        "jp-local-392014-executive-2023-11-30",
        "jp-local-360007-executive-2023-05-18",
        "jp-local-072010-executive-2025-12-08",
        "jp-local-190004-executive-2023-02-17",
        "jp-local-192015-executive-2023-02-02",
        "jp-local-250007-executive-2026-07-20",
        "jp-local-252018-executive-2024-01-25",
        "jp-local-210005-executive-2025-02-06",
        "jp-local-212016-executive-2026-02-24",
        "jp-local-240001-executive-2025-09-13",
        "jp-local-242012-executive-2023-04-26",
        "jp-local-300004-executive-2025-06-01",
        "jp-local-302015-executive-2026-08-25",
        "jp-local-290009-executive-2023-05-03",
        "jp-local-292010-executive-2025-07-31",
        "jp-local-310000-executive-2023-04-13",
        "jp-local-312010-executive-2026-04-15",
        "jp-local-320005-executive-2023-04-30",
        "jp-local-322016-executive-2025-04-24",
    }

    for search in searches:
        assert validate("schemas/manifesto_source_search.schema.json", search) == []
        assert search["nonexistence_claim"] is False
        assert search["checked_source_ids"]
        assert search["next_actions"]

    missing = [
        search
        for search in searches
        if search["result_status"] == "no_stable_primary_source_found"
    ]
    # Forty-eight searches have registered a primary source (Fukuoka
    # Prefecture, Fukuoka City, Kitakyushu City, Aichi Prefecture,
    # Nagoya City, Sapporo City, Hokkaido, Osaka Prefecture, Osaka
    # City, Kanagawa Prefecture, Yokohama City, Kawasaki City,
    # Saitama Prefecture, Saitama City, Kawaguchi City, Chiba
    # Prefecture, Chiba City, Hyogo Prefecture, Kobe City,
    # Miyagi Prefecture, Sendai City, Shizuoka Prefecture,
    # Hamamatsu City, Shizuoka City, Hiroshima Prefecture,
    # Hiroshima City, Kyoto Prefecture, Kyoto City, Niigata City,
    # Okayama City, Kumamoto City, Yamagata City, Fukushima
    # Prefecture, Fukushima City, Akita Prefecture, Akita City,
    # Yamagata Prefecture, Aomori Prefecture, Iwate Prefecture,
    # Takamatsu City, Kochi Prefecture, Tokushima
    # Prefecture, Tokushima City, Matsuyama City, Ehime
    # Prefecture, Ibaraki Prefecture, Nagano City and Kagoshima
    # City,
    # each closed by its
    # official election bulletin (the Sendai, Shizuoka City,
    # Hiroshima City, Kumamoto City, Takamatsu City and Nagano
    # City bulletins survive only as archived copies
    # of the cities' official election-period URLs; the Akita
    # Prefecture bulletin survives as a copy on the Yurihonjo City
    # official site, proven byte-identical to the Wayback Machine
    # capture of that copy taken on 2025-05-15; the Okayama
    # City bulletin survives as a CDN copy proven byte-identical
    # to the archived capture of the city's official URL by a
    # SHA-1 digest match; the Yamagata City bulletin survives as
    # a CDN copy whose content was verified against the official
    # election page and result report after the city's official
    # PDF was removed (no archived capture of the official URL
    # survives, so no digest match was possible); the Kyoto
    # Prefecture bulletin is registered as the candidate-submitted
    # manuscript published as audio-readable data);
    # Kawasaki's bulletin is registered as reprinted in the city
    # election commission's official election record, as is the
    # Yamagata Prefecture bulletin in the prefectural election
    # commission's official election record, as is the Fukui City
    # bulletin in the city election commission's official
    # election record).
    # Twelve searches remain exceptions:
    # Toyota City (the 2024 bulletin is not extant as an official web
    # publication), Asahikawa City (the 2025 bulletin has no official
    # web publication), Sakai City (the 2023 bulletin has no official
    # web publication), Okayama Prefecture (the 2024 bulletin was
    # published on the election commission's homepage during the
    # election, but the current official page no longer links to it,
    # the election special site is unreachable, the commission's
    # official election report reprints only the bulletin's covers,
    # and the stage-3 archive re-check could not be completed) and
    # Niigata Prefecture (the 2026 bulletin was
    # distributed on paper only; the commission's election record is
    # still in preparation and no archived copy of the official
    # election-period sites survives) and Kumamoto Prefecture (the
    # 2024 bulletin was published on the election commission's
    # website during the election period, but the pages were
    # deleted and no archived copy of the bulletin page itself
    # could be located in the Wayback Machine, the National Diet
    # Library's WARP or the other archives checked) and Morioka City
    # (the 2023 bulletin is not extant on the election commission's
    # current official page, no Wayback capture of the official URL
    # was found, and the copy on a private election site cannot be
    # digest-verified against an official capture) and Kagawa
    # Prefecture (the 2026 bulletin could not be located on the
    # election commission's current official pages at stage 1 — the
    # prefecture's official site has no election commission section
    # and no official publication, archived capture or
    # digest-verifiable copy of the bulletin was identified; the
    # full search is stage 3) and Kochi City
    # (the 2023 bulletin could not be located on the city's current
    # official pages at stage 1 — the city publishes no election
    # record of its own for the 2023 mayoral election and its
    # election record page has not been updated since 2018; the
    # full search is stage 3) and Aomori City
    # (the 2023 bulletin issuance ordinance exists, but the bulletin
    # itself is not linked from the city election commission's
    # current official pages, the prefectural election record
    # reprints no bulletin, and no archived capture of the bulletin
    # was identified at stage 1; the full search is stage 3) and Kofu
    # City (the 2023 bulletin was issued and distributed as a
    # newspaper insert and the city announced it would post the
    # bulletin on its website, but no bulletin PDF is linked from
    # the archived captures of the official election page and none
    # appears in the archived records of the commission's document
    # folder; the full search is re-run if a stable primary source
    # surfaces) and Tsu City
    # (the 2023 bulletin could not be located on the city's current
    # official pages at stage 1 — the city election commission's
    # current pages carry no bulletin link and the election-period
    # candidate pages are no longer extant; the full search is
    # stage 3) and Tottori City
    # (the 2026 bulletin was issued and posted on the city's
    # official website during the election, as the city
    # newsletter records, but no bulletin link survives on the
    # current official pages or in the archived capture of the
    # results page, and the Wayback CDX sweep could not be
    # completed during an archive outage; the full search is
    # re-run if a stable primary source surfaces) and Saga
    # Prefecture (the 2022 bulletin was posted on the election
    # commission's official site during the election, but the
    # candidate page now serves the 2026 election and no archived
    # capture of the 2022 bulletin could be confirmed) and Saga
    # City (the 2025 mayoral election was uncontested, as the city
    # election commission's official meeting materials record, so
    # no election bulletin was issued for the current term at
    # all) and Oita City
    # (the 2023 mayoral election was uncontested, as the
    # prefectural election commission's official record of the
    # 2023 unified local elections records, so no election
    # bulletin was issued at all) and Nagasaki City
    # (the 2023 bulletin could not be located in the city election
    # commission's pages, the city's ordinances, the city site,
    # general web search or election-information sites; the city
    # is a core city, so a mayoral bulletin would require a city
    # ordinance, and neither such an ordinance nor an issuance
    # record could be confirmed, so the issuance itself is
    # unconfirmed; the full search is re-run at stage 3) and
    # Kagoshima Prefecture
    # (the 2024 bulletin could not be located as an official
    # online publication in the prefectural election
    # commission's 2024 election pages, the prefectural site,
    # general web search, election-information sites or the
    # Wayback Machine capture index of the commission's
    # results pages, and only the 2020 gubernatorial bulletin
    # was found on an election site, so whether a paper
    # bulletin was issued is unconfirmed; the governor's
    # manifesto text carried in the prefecture's official
    # plan-overview document is the stage-3 candidate); in all
    # twenty-two cases no verifiable
    # candidate publication was found, so their terms register no
    # manifesto source. The safety invariant still applies to any
    # record that reports no source: it must not claim found sources.
    assert len(missing) == 22
    # Miyazaki Prefecture
    # (the 2022 bulletin is issued by law, but no stable primary
    # source — the election commission's official copy, a Wayback
    # capture of the official URL, or a digest-verified copy —
    # could be located at stage 1; the full search is re-run at
    # stage 3) and Miyazaki City
    # (the city's official site carries the 2018 mayoral
    # bulletin, so the city does issue mayoral bulletins, but the
    # 2026 bulletin could not be located and its issuance is
    # unconfirmed; the full search is re-run at stage 3); in all
    assert {search["executive_term_id"] for search in missing} == {
        "jp-local-032018-executive-2023-09-02",
        "jp-local-022012-executive-2023-06-04",
        "jp-local-232114-executive-2024-02-19",
        "jp-local-012041-executive-2025-09-26",
        "jp-local-271403-executive-2023-06-09",
        "jp-local-330001-executive-2024-11-12",
        "jp-local-150002-executive-2026-06-10",
        "jp-local-430005-executive-2024-04-16",
        "jp-local-370002-executive-2026-09-05",
        "jp-local-392014-executive-2023-11-30",
        "jp-local-192015-executive-2023-02-02",
        "jp-local-242012-executive-2023-04-26",
        "jp-local-290009-executive-2023-05-03",
        "jp-local-292010-executive-2025-07-31",
        "jp-local-312010-executive-2026-04-15",
        "jp-local-410000-executive-2023-01-11",
        "jp-local-412015-executive-2025-10-23",
        "jp-local-442011-executive-2023-04-23",
        "jp-local-422010-executive-2023-04-26",
        "jp-local-460001-executive-2024-07-28",
        "jp-local-450006-executive-2023-01-21",
        "jp-local-452017-executive-2026-02-06",
    }
    assert all(search["manifesto_source_ids_found"] == [] for search in missing)

    prefecture = next(
        search
        for search in searches
        if search["executive_term_id"] == "jp-local-400009-executive-2025-04-14"
    )
    assert prefecture["result_status"] == "source_registered"
    assert prefecture["manifesto_source_ids_found"] == [
        "fukuoka-pref-governor-election-2025-bulletin",
    ]

    registered = next(
        search
        for search in searches
        if search["executive_term_id"] == "jp-local-401005-executive-2023-02-20"
    )
    assert registered["result_status"] == "source_registered"
    assert registered["manifesto_source_ids_found"] == [
        "kitakyushu-mayor-election-2023-bulletin",
        "kitakyushu-mayor-candidate-2023-official-site",
        "kitakyushu-mayor-candidate-2023-official-site-archive",
        "kitakyushu-mayor-candidate-2023-manifesto-v13-archive",
    ]


def test_manifesto_source_search_references_and_evidence_are_complete():
    searches = load("data/entities/executives/manifesto_source_searches.json")
    packets = load(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    terms = load("data/entities/executives/executive_terms.json")
    executive_sources = load("data/catalog/executive_sources.json")["records"]
    official_sources = load("data/catalog/official_sources.json")["records"]

    term_ids = {term["id"] for term in terms}
    source_ids = {
        source["id"] for source in [*official_sources, *executive_sources]
    }

    # Kumamoto City's 2026 search (Issue #975) references the term
    # starting 2026-12-03, which was registered once it started
    # (Issue #706), so it is no longer a forward reference.
    # Ehime Prefecture's 2026 search (Issue #1113) likewise
    # references the term starting 2026-12-01.
    pending_term_ids = {
        "jp-local-380008-executive-2026-12-01",
    }
    assert {search["executive_term_id"] for search in searches} <= (
        term_ids | pending_term_ids
    )
    assert {packet["subject_id"] for packet in packets} == {
        search["id"] for search in searches
    }

    for search in searches:
        assert set(search["checked_source_ids"]) <= source_ids
        assert set(search["manifesto_source_ids_found"]) <= source_ids

    for packet in packets:
        assert validate("schemas/evidence_packet.schema.json", packet) == []
        assert packet["open_questions"]
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= source_ids
