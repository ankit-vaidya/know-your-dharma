from pathlib import Path

import pytest

from ingestion.gita.gita_gita import build_dataset, parse
from ingestion.gita.gretil import (
    GretilFormatError,
    comparison_key,
    cross_check,
    parse_gretil,
    render_markdown,
)
from tests.test_gita_gita import make_source

REAL_GRETIL = Path("data-sources/gretil/bhgce__u.htm")
REAL_GITA_GITA = Path("data-sources/gita_gita")

SAMPLE = """<html><body><pre>
Bhagavadgita
dhṛtarāṣṭra uvāca  Bhg_01.001 [=MBh_06,023.001]
dharmakṣetre kurukṣetre samavetā yuyutsavaḥ  Bhg_01.001a [=MBh_06,023.001a]
māmakāḥ pāṇḍavāś caiva kim akurvata saṃjaya  Bhg_01.001c [=MBh_06,023.001c]
pūrvārdham  Bhg_01.002a [=MBh_06,023.002a]
uttarārdham  Bhg_01.002c [=MBh_06,023.002c]
</pre></body></html>
"""


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "bhg.htm"
    path.write_text(SAMPLE, encoding="utf-8")
    return path


def test_parse_gretil(sample_file):
    verses = parse_gretil(sample_file)
    assert list(verses) == ["BG.1.1", "BG.1.2"]
    first = verses["BG.1.1"]
    assert first.speaker == "dhritarashtra"
    assert first.halves[1] == "māmakāḥ pāṇḍavāś caiva kim akurvata saṃjaya"
    assert verses["BG.1.2"].speaker is None


def test_unknown_verse_level_line_is_an_error(tmp_path):
    path = tmp_path / "bad.htm"
    path.write_text("duryodhana uvāca  Bhg_01.003 [=MBh_06,023.003]\n", encoding="utf-8")
    with pytest.raises(GretilFormatError):
        parse_gretil(path)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        # word-by-word GRETIL vs joined Devanagari
        ("कर्मण्य् एवाधिकारस् ते", "कर्मण्येवाधिकारस्ते"),
        # class nasal vs anusvara, candrabindu vs anusvara
        ("सञ्जय", "संजय"),
        ("हँस", "हंस"),
        # avagraha, dandas, spacing
        ("परयाऽऽविष्टो।", "परयाविष्टो"),
        ("क इह॥", "कइह"),
    ],
)
def test_comparison_key_ignores_spelling_conventions(a, b):
    assert comparison_key(a) == comparison_key(b)


def test_comparison_key_keeps_real_differences():
    assert comparison_key("मानापमानयोः") != comparison_key("मानावमानयोः")


def test_cross_check_reports_differences(sample_file):
    verses, chapters = make_source()
    verses[0]["text"] = (
        "धृतराष्ट्र उवाच\n\nधर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः।\n\n"
        "मामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय।।1.1।।"
    )
    dataset = build_dataset(verses, chapters)
    report = cross_check(dataset, parse_gretil(sample_file), "0" * 64)
    assert report.compared == 2
    assert report.identical == 2
    assert report.text_differences == []
    assert "BG.1.3" in report.only_in_ours
    assert "Verses compared: **2**" in render_markdown(report)


@pytest.mark.skipif(
    not (REAL_GRETIL.is_file() and REAL_GITA_GITA.is_dir()),
    reason="GRETIL or gita/gita files not in data-sources/",
)
def test_real_cross_check():
    report = cross_check(parse(REAL_GITA_GITA), parse_gretil(REAL_GRETIL), "0" * 64)
    assert report.compared == 700
    assert report.only_in_ours == report.only_in_gretil == []
    assert report.identical >= 660
    assert {s["reference"] for s in report.speaker_line_differences} == {
        "BG.1.21", "BG.1.24", "BG.1.28", "BG.1.47"
    }
