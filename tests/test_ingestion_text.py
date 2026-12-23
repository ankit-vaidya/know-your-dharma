import pytest

from ingestion.text import (
    TextValidationError,
    clean_verse_text,
    normalize_dandas,
    repair_encoding,
    split_lines,
    strip_verse_marker,
)


@pytest.mark.parametrize(
    "raw",
    ["सञ्जय।।1.1।।", "सञ्जय॥ १.१ ॥", "सञ्जय।।18.78।", "सञ्जय|| 3 ||", "सञ्जय ।। 2-47 ।।  "],
)
def test_strip_verse_marker(raw):
    assert strip_verse_marker(raw) == "सञ्जय"


def test_strip_verse_marker_keeps_plain_text():
    assert strip_verse_marker("युयुत्सवः।") == "युयुत्सवः।"


def test_normalize_dandas():
    assert normalize_dandas("क।ख।।") == "क।ख॥"
    assert normalize_dandas("क|ख||") == "क।ख॥"


def test_split_lines_splits_two_halves_on_one_line():
    assert split_lines("क ख।ग  घ॥") == ["क ख।", "ग घ॥"]
    assert split_lines("\n\nक।\n\n ग॥ \n") == ["क।", "ग॥"]


def test_clean_verse_text_from_gita_gita_shapes():
    two_lines = "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः।\n\nमामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय।।1.1।।\n "
    one_line = "इदं शरीरं कौन्तेय क्षेत्रमित्यभिधीयते।एतद्यो वेत्ति तं प्राहुः क्षेत्रज्ञ इति तद्विदः।।13.2।।"
    assert clean_verse_text(two_lines) == (
        "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः।\nमामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय॥"
    )
    assert clean_verse_text(one_line) == (
        "इदं शरीरं कौन्तेय क्षेत्रमित्यभिधीयते।\nएतद्यो वेत्ति तं प्राहुः क्षेत्रज्ञ इति तद्विदः॥"
    )


def test_clean_verse_text_applies_nfc():
    # Precomposed क़ (U+0958) is a composition exclusion: NFC is क + nukta.
    precomposed = "\u0958।ख।।1.1।।"
    assert clean_verse_text(precomposed) == "\u0915\u093c।\nख॥"


@pytest.mark.parametrize("raw", ["", "।।1.1।।", "dharma।।1.1।।", "क॥ख।।1.1।।"])
def test_clean_verse_text_rejects_bad_text(raw):
    with pytest.raises(TextValidationError):
        clean_verse_text(raw)


@pytest.mark.parametrize(
    ("broken", "fixed", "repair"),
    [
        ("निश्\u093fचतं", "निश्चितं", "i-sign before conjunct"),
        ("एकभक्\u093fतर्", "एकभक्तिर्", "i-sign before conjunct"),
        ("तत्\u093fत्रविधं", "तत्त्रिविधं", "i-sign before conjunct"),
        ("श्रृणु", "शृणु", "extra r before vocalic r"),
        ("पितृ\u093cन्", "पितॄन्", "vocalic rr as r + nukta"),
    ],
)
def test_repair_encoding(broken, fixed, repair):
    assert repair_encoding(broken) == (fixed, [repair])


def test_repair_encoding_leaves_valid_text_alone():
    text = "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।"
    assert repair_encoding(text) == (text, [])


def test_clean_verse_text_rejects_vowel_sign_after_virama():
    with pytest.raises(TextValidationError, match="virama"):
        clean_verse_text("निश्\u093fचतं।।2.7।।")
