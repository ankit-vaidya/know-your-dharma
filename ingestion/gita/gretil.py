"""Cross-check a parsed Bhagavad Gita dataset against GRETIL's text (bhgce__u.htm).

GRETIL's file is the BORI critical edition in IAST, one half-verse per line:

    karmaṇy evādhikāras te mā phaleṣu kadā cana  Bhg_02.047a [=MBh_06,024.047a]
    śrībhagavān uvāca  Bhg_13.001 [=MBh_06,035.001]

It is used for **internal verification only**: its terms are "for reference purposes
only", and the critical-edition text may itself be protected (PRD §48.1). It is never
loaded into the database or shown to users.

A difference is not necessarily an error. BORI's critical text and the vulgate differ
genuinely in places (e.g. 1.28). The report lists every difference for a person to
classify; nothing is changed automatically.
"""

import difflib
import hashlib
import html
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from backend.app.models.verse_content import (
    CONTENT_TYPE_MULA,
    CONTENT_TYPE_SPEAKER_LINE,
)
from backend.app.services.references import format_verse_label, make_reference
from ingestion.gita.gita_gita import CODE, SPEAKERS, split_speaker_line
from ingestion.records import Dataset
from ingestion.transliterate import iast_to_devanagari

_LINE = re.compile(r"^(?P<text>\S.*?)\s{2,}Bhg_(?P<chapter>\d\d)\.(?P<verse>\d{3})(?P<half>[a-z]?)\s")
_SPEAKER = re.compile(r"^(?P<name>.+?)\s+uvāca$")

# Nasal consonant + virama before a consonant is written as anusvāra in some editions
# (सञ्जय / संजय). Both are compared as anusvāra.
_NASAL_BEFORE_CONSONANT = re.compile("[ङञणनम]\u094d(?=[\u0915-\u0939])")
_IGNORED = re.compile("[\\s;।॥ऽ\u200c\u200d]")
# Word-final consonant + following word's initial vowel, as produced by transliterating
# GRETIL word by word: "कर्मण्य्" + "एव" → "कर्मण्येव".
_VOWEL_SIGNS = {
    "अ": "", "आ": "ा", "इ": "ि", "ई": "ी", "उ": "ु", "ऊ": "ू", "ऋ": "ृ", "ॠ": "ॄ",
    "ऌ": "ॢ", "ए": "े", "ऐ": "ै", "ओ": "ो", "औ": "ौ",
}
_VIRAMA_VOWEL = re.compile("\u094d([" + "".join(_VOWEL_SIGNS) + "])")


class GretilFormatError(ValueError):
    pass


@dataclass(frozen=True)
class GretilVerse:
    reference: str
    halves: tuple[str, ...]  # IAST, as printed
    speaker: str | None  # speaker key, if a speaker line precedes this verse

    @property
    def devanagari(self) -> str:
        """Word by word, as GRETIL spaces it (e.g. "कर्मण्य् एवाधिकारस्")."""
        return "\n".join(iast_to_devanagari(h) for h in self.halves)


def comparison_key(devanagari: str) -> str:
    """Spelling-insensitive form: words joined; no dandas or avagraha; nasals as anusvāra."""
    text = _IGNORED.sub("", devanagari).replace("ँ", "ं")
    text = _VIRAMA_VOWEL.sub(lambda m: _VOWEL_SIGNS[m.group(1)], text)
    return _NASAL_BEFORE_CONSONANT.sub("ं", text)


def parse_gretil(path: Path) -> dict[str, GretilVerse]:
    raw = path.read_text(encoding="utf-8")
    text = html.unescape(re.sub(r"<[^>]+>", "", raw))

    halves: dict[tuple[int, int], list[str]] = {}
    speakers: dict[tuple[int, int], str] = {}
    gretil_names = {
        "dhṛtarāṣṭra": "धृतराष्ट्र", "saṃjaya": "सञ्जय", "arjuna": "अर्जुन",
        "śrībhagavān": "श्रीभगवान्",
    }
    for line in text.splitlines():
        match = _LINE.match(line.strip())
        if not match:
            continue
        key = (int(match["chapter"]), int(match["verse"]))
        if match["half"]:
            halves.setdefault(key, []).append(match["text"].strip())
            continue
        speaker = _SPEAKER.match(match["text"].strip())
        if not speaker or speaker["name"] not in gretil_names:
            raise GretilFormatError(f"unexpected verse-level line: {line!r}")
        speakers[key] = SPEAKERS[gretil_names[speaker["name"]]]

    if not halves:
        raise GretilFormatError(f"{path}: no verse lines found")
    return {
        make_reference(CODE, ch, verse=format_verse_label(n)): GretilVerse(
            reference=make_reference(CODE, ch, verse=format_verse_label(n)),
            halves=tuple(parts),
            speaker=speakers.get((ch, n)),
        )
        for (ch, n), parts in sorted(halves.items())
    }


@dataclass(frozen=True)
class TextDifference:
    reference: str
    source_reference: str
    ours: str
    gretil_devanagari: str
    gretil_iast: str
    changes: tuple[str, ...]  # e.g. "'मं' → 'मान्'"


@dataclass
class CrossCheckReport:
    gretil_sha256: str
    compared: int = 0
    identical: int = 0
    text_differences: list[TextDifference] = field(default_factory=list)
    only_in_ours: list[str] = field(default_factory=list)
    only_in_gretil: list[str] = field(default_factory=list)
    speaker_line_differences: list[dict[str, str | None]] = field(default_factory=list)


def _changes(a: str, b: str) -> tuple[str, ...]:
    matcher = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    return tuple(
        f"{a[i1:i2]!r} → {b[j1:j2]!r}"
        for op, i1, i2, j1, j2 in matcher.get_opcodes()
        if op != "equal"
    )


def _content(verse, content_type: str) -> str | None:
    return next((c.text for c in verse.contents if c.content_type == content_type), None)


def cross_check(dataset: Dataset, gretil: dict[str, GretilVerse], gretil_sha256: str) -> CrossCheckReport:
    report = CrossCheckReport(gretil_sha256=gretil_sha256)
    ours = {v.reference: v for v in dataset.verses if v.recension is None}
    report.only_in_ours = sorted(set(ours) - set(gretil), key=_sort_key)
    report.only_in_gretil = sorted(set(gretil) - set(ours), key=_sort_key)

    for reference in sorted(set(ours) & set(gretil), key=_sort_key):
        verse, other = ours[reference], gretil[reference]
        report.compared += 1
        mula = _content(verse, CONTENT_TYPE_MULA) or ""
        gretil_text = other.devanagari
        a, b = comparison_key(mula), comparison_key(gretil_text)
        if a == b:
            report.identical += 1
        else:
            report.text_differences.append(
                TextDifference(
                    reference=reference,
                    source_reference=verse.source_reference,
                    ours=mula,
                    gretil_devanagari=gretil_text,
                    gretil_iast=" / ".join(other.halves),
                    changes=_changes(a, b),
                )
            )

        our_line = _content(verse, CONTENT_TYPE_SPEAKER_LINE)
        parsed_line = split_speaker_line(our_line)[0] if our_line else None
        our_speaker = parsed_line.speaker if parsed_line else None
        if our_speaker != other.speaker:
            report.speaker_line_differences.append(
                {"reference": reference, "ours": our_speaker, "gretil": other.speaker}
            )
    return report


def _sort_key(reference: str) -> tuple[int, ...]:
    _, chapter, verse = reference.split(".")
    return (int(chapter), int(verse.split("+")[0]))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _cell(text: str) -> str:
    return text.replace("\n", "<br>").replace("|", "\\|")


def render_markdown(report: CrossCheckReport, differences: Iterable[TextDifference] | None = None) -> str:
    rows = list(differences if differences is not None else report.text_differences)
    lines = [
        "# Bhagavad Gita: gita/gita vs GRETIL (BORI) cross-check",
        "",
        f"GRETIL file sha256 `{report.gretil_sha256[:16]}…`. Internal use only.",
        "",
        f"- Verses compared: **{report.compared}**",
        f"- Identical (ignoring spacing, dandas, avagraha, nasal spelling): **{report.identical}**",
        f"- Text differences to review: **{len(report.text_differences)}**",
        f"- Speaker-line differences: **{len(report.speaker_line_differences)}**",
        f"- Only in gita/gita: {', '.join(report.only_in_ours) or 'none'}",
        f"- Only in GRETIL: {', '.join(report.only_in_gretil) or 'none'}",
        "",
        "Each difference is either a genuine variant reading (BORI critical text vs the",
        "vulgate) or an error in one of the sources. Classify each one by hand.",
        "",
        "## Text differences",
        "",
        "| Reference | gita/gita | GRETIL (Devanagari) | Changes (gita/gita → GRETIL) |",
        "|---|---|---|---|",
    ]
    for d in rows:
        changes = "; ".join(d.changes[:6]) + (" …" if len(d.changes) > 6 else "")
        lines.append(f"| {d.reference} | {_cell(d.ours)} | {_cell(d.gretil_devanagari)} | {_cell(changes)} |")
    lines += ["", "## Speaker-line differences", "", "| Reference | gita/gita | GRETIL |", "|---|---|---|"]
    lines += [
        f"| {s['reference']} | {s['ours'] or '—'} | {s['gretil'] or '—'} |"
        for s in report.speaker_line_differences
    ]
    return "\n".join(lines) + "\n"
