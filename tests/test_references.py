import pytest

from backend.app.services.references import (
    InvalidReferenceError,
    VerseLabel,
    format_verse_label,
    is_valid_reference,
    make_reference,
    parse_reference,
    parse_verse_label,
)


@pytest.mark.parametrize(
    ("args", "kwargs", "expected"),
    [
        (("BG", 2), {"verse": "47"}, "BG.2.47"),
        (("VR", 2, 40), {"verse": "12"}, "VR.2.40.12"),
        (("MBH", 6, 24), {"verse": "47"}, "MBH.6.24.47"),
        (("UP", "KATHA", 1, 2), {"verse": "18"}, "UP.KATHA.1.2.18"),
        (("MBH", 1, 9), {"verse": "5+1"}, "MBH.1.9.5+1"),
        (("BG", 2), {}, "BG.2"),
    ],
)
def test_make_reference_matches_prd_examples(args, kwargs, expected):
    assert make_reference(*args, **kwargs) == expected


@pytest.mark.parametrize(
    ("args", "kwargs"),
    [
        (("bg", 2), {"verse": "47"}),  # lower-case code
        (("BG", "02"), {"verse": "47"}),  # leading zero: would duplicate BG.2
        (("BG", 2), {"verse": "047"}),
        (("BG", -1), {"verse": "1"}),
        (("BG", 2), {"verse": "5a"}),  # 'a' means a pada in Indology, not an extra verse
        (("BG", 2), {"verse": "5*1"}),
        (("BG", 2), {"verse": "5+0"}),
        (("BG", "2.3"), {}),
        (("BG",), {}),  # no division and no verse
    ],
)
def test_make_reference_rejects_invalid_parts(args, kwargs):
    with pytest.raises(InvalidReferenceError):
        make_reference(*args, **kwargs)


def test_verse_label_round_trip():
    assert format_verse_label(47) == "47"
    assert format_verse_label(5, 1) == "5+1"
    assert parse_verse_label("47") == VerseLabel(47)
    assert parse_verse_label("5+2") == VerseLabel(5, 2)
    assert str(parse_verse_label("5+2")) == "5+2"


@pytest.mark.parametrize("label", ["", "5+", "+1", "05", "5+01", "5a", "5-6"])
def test_parse_verse_label_rejects_invalid(label):
    with pytest.raises(InvalidReferenceError):
        parse_verse_label(label)


def test_format_verse_label_rejects_invalid():
    with pytest.raises(InvalidReferenceError):
        format_verse_label(-1)
    with pytest.raises(InvalidReferenceError):
        format_verse_label(5, 0)


def test_parse_reference():
    ref = parse_reference("MBH.1.9.5+1")
    assert ref.code == "MBH"
    assert ref.parts == ("1", "9", "5+1")
    assert ref.last == "5+1"
    assert str(ref) == "MBH.1.9.5+1"


@pytest.mark.parametrize(
    "reference",
    ["BG", "BG.", "BG..47", "bg.2.47", "BG.2+1.47", "BG.02.47", "BG-02-47", "BG.2.47 "],
)
def test_invalid_references(reference):
    assert not is_valid_reference(reference)


@pytest.mark.parametrize("reference", ["BG.2.47", "BG.2", "UP.KATHA.1.2.18", "MBH.1.9.5+1"])
def test_valid_references(reference):
    assert is_valid_reference(reference)
