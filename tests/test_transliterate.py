import pytest

from ingestion.transliterate import TransliterationError, iast_to_devanagari


@pytest.mark.parametrize(
    ("iast", "devanagari"),
    [
        ("dharmakṣetre", "धर्मक्षेत्रे"),
        ("karmaṇyevādhikāraste", "कर्मण्येवाधिकारस्ते"),
        ("saṅgo'stvakarmaṇi", "सङ्गोऽस्त्वकर्मणि"),
        ("saṃjaya", "संजय"),
        ("kṛtāñjalir", "कृताञ्जलिर्"),
        ("pitṝn", "पितॄन्"),
        ("aiśvaryam", "ऐश्वर्यम्"),
        ("gaurakṣya", "गौरक्ष्य"),
        ("duḥkha", "दुःख"),
        ("śrībhagavān uvāca", "श्रीभगवान् उवाच"),
        ("kaś cid; enam", "कश् चिद्; एनम्"),
    ],
)
def test_iast_to_devanagari(iast, devanagari):
    assert iast_to_devanagari(iast) == devanagari


def test_unknown_letter_is_an_error():
    with pytest.raises(TransliterationError):
        iast_to_devanagari("xa")
