import collections
from pathlib import Path

import pytest

from ingestion.gita.gita_gita import (
    CANONICAL_VERSE_COUNTS,
    GitaSourceError,
    build_dataset,
    parse,
    split_speaker_line,
)
from ingestion.records import read_jsonl, write_jsonl

REAL_SOURCE = Path("data-sources/gita_gita")

EXTRA_VERSE = "अर्जुन उवाच\n\nप्रकृतिं पुरुषं चैव क्षेत्रं क्षेत्रज्ञमेव च।\n\nएतद्वेदितुमिच्छामि ज्ञानं ज्ञेयं च केशव।।13.1।।"


def make_source(extra_verse: bool = True) -> tuple[list[dict], list[dict]]:
    """A synthetic gita/gita-shaped source with the real verse counts."""
    chapters = [{"chapter_number": c, "name": f"अध्याय{c}"} for c in range(1, 19)]
    verses = []
    for chapter, count in enumerate(CANONICAL_VERSE_COUNTS, start=1):
        offset = 1 if chapter == 13 and extra_verse else 0
        for n in range(1, count + offset + 1):
            text = f"पूर्वार्धम्।\n\nउत्तरार्धम्।।{chapter}.{n}।।"
            if chapter == 1 and n == 1:
                text = "धृतराष्ट्र उवाच\n\n" + text
            elif chapter == 1 and n == 2:
                text = "सञ्जय उवाच\n\n" + text
            elif chapter == 1 and n == 28:
                text = "अर्जुन उवाच\n\n" + text
            elif chapter == 2 and n == 2:
                text = "श्री भगवानुवाच" + text  # glued, as in the real data
            elif chapter == 13 and n == 1 and extra_verse:
                text = EXTRA_VERSE
            elif chapter == 13 and n == 1 + offset:
                text = "श्री भगवानुवाच\n\n" + text
            verses.append({"chapter_number": chapter, "verse_number": n, "text": text})
    return verses, chapters


def by_reference(dataset):
    return {v.reference: v for v in dataset.verses}


def test_encoding_repairs_are_recorded():
    verses, chapters = make_source()
    verses[1]["text"] = "सञ्जय उवाच\n\nनिश्\u093fचतं।\n\nश्रृणु।।1.2।।"
    dataset = build_dataset(verses, chapters)
    assert dataset.provenance["encoding_repairs"] == {
        "BG.1.2": ["i-sign before conjunct", "extra r before vocalic r"]
    }
    assert by_reference(dataset)["BG.1.2"].contents[0].text == "निश्चितं।\nशृणु॥"


def test_split_speaker_line_variants():
    line, body = split_speaker_line("श्री भगवानुवाचइदं शरीरं")
    assert (line.text, line.speaker, body) == ("श्री भगवानुवाच", "krishna", "इदं शरीरं")
    line, _ = split_speaker_line("संजय उवाच\n\nएवमुक्तो")
    assert line.speaker == "sanjaya"
    # "उवाच" inside a verse (BG 1.25) is not a speaker line.
    assert split_speaker_line("भीष्मद्रोणप्रमुखतः।\n\nउवाच पार्थ")[0] is None


def test_unknown_speaker_is_an_error():
    with pytest.raises(GitaSourceError):
        split_speaker_line("दुर्योधन उवाच\n\nपश्यैतां")


def test_extra_verse_becomes_13_0_plus_1_and_shifts_chapter_13():
    verses = by_reference(build_dataset(*make_source()))
    extra = verses["BG.13.0+1"]
    assert (extra.verse_number, extra.verse_label, extra.recension) == (0, "0+1", "additional")
    assert extra.source_reference == "13.1"
    assert verses["BG.13.1"].source_reference == "13.2"
    assert verses["BG.13.34"].source_reference == "13.35"
    assert "BG.13.35" not in verses
    assert verses["BG.12.20"].source_reference == "12.20"


def test_counts_and_references():
    dataset = build_dataset(*make_source())
    assert len(dataset.sections) == 18
    assert [s.reference for s in dataset.sections[:2]] == ["BG.1", "BG.2"]
    assert len(dataset.verses) == 701
    assert sum(1 for v in dataset.verses if v.recension is None) == 700


def test_source_without_extra_verse_is_accepted():
    verses = by_reference(build_dataset(*make_source(extra_verse=False)))
    assert "BG.13.0+1" not in verses
    assert verses["BG.13.1"].source_reference == "13.1"


def test_speakers_carry_forward_and_1_28_stays_with_sanjaya():
    verses = by_reference(build_dataset(*make_source()))
    assert verses["BG.1.1"].speaker == "dhritarashtra"
    assert verses["BG.1.27"].speaker == "sanjaya"
    assert verses["BG.1.28"].speaker == "sanjaya"
    assert verses["BG.1.29"].speaker == "arjuna"
    assert verses["BG.2.2"].speaker == "krishna"
    assert verses["BG.2.3"].speaker == "krishna"


def test_speaker_line_is_its_own_content_row():
    verses = by_reference(build_dataset(*make_source()))
    contents = {c.content_type: c.text for c in verses["BG.2.2"].contents}
    assert contents == {"mula": "पूर्वार्धम्।\nउत्तरार्धम्॥", "speaker_line": "श्री भगवानुवाच"}
    assert {c.content_type for c in verses["BG.2.3"].contents} == {"mula"}


def test_wrong_verse_count_is_an_error():
    verses, chapters = make_source()
    verses = [v for v in verses if (v["chapter_number"], v["verse_number"]) != (2, 72)]
    with pytest.raises(GitaSourceError, match="chapter 2"):
        build_dataset(verses, chapters)


def test_jsonl_round_trip(tmp_path):
    dataset = build_dataset(*make_source())
    path = tmp_path / "bg.jsonl"
    write_jsonl(dataset, path)
    assert read_jsonl(path) == dataset


@pytest.mark.skipif(not REAL_SOURCE.is_dir(), reason="gita/gita files not in data-sources/")
def test_real_gita_gita_files():
    dataset = parse(REAL_SOURCE)
    assert dataset.provenance["warnings"] == []
    canonical = [v for v in dataset.verses if v.recension is None]
    assert len(canonical) == 700
    speakers = collections.Counter(v.speaker for v in canonical)
    assert speakers == {"krishna": 574, "arjuna": 84, "sanjaya": 41, "dhritarashtra": 1}
    repairs = dataset.provenance["encoding_repairs"]
    assert len(repairs) == 42
    assert repairs["BG.2.29"] == ["extra r before vocalic r"]
    mula = {v.reference: c.text for v in dataset.verses for c in v.contents if c.content_type == "mula"}
    assert "श्रृ" not in "".join(mula.values())
    assert mula["BG.2.47"] == (
        "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।\nमा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि॥"
    )
