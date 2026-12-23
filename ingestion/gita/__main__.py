"""Bhagavad Gita ingestion.

    uv run python -m ingestion.gita parse                 # gita/gita JSON → JSONL (no database)
    uv run python -m ingestion.gita load --dry-run        # JSONL → PostgreSQL, rolled back
    uv run python -m ingestion.gita load                  # JSONL → PostgreSQL
    uv run python -m ingestion.gita crosscheck            # JSONL vs GRETIL → review report

Run from the repository root.
"""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from ingestion.gita import gita_gita
from ingestion.records import read_jsonl, write_jsonl

DEFAULT_SOURCE = Path("data-sources/gita_gita")
DEFAULT_OUTPUT = Path("data-sources/processed/bg_gita_gita.jsonl")
DEFAULT_REPORT = Path("data-sources/processed/bg_gita_gita.load-report.json")
DEFAULT_GRETIL = Path("data-sources/gretil/bhgce__u.htm")
DEFAULT_CROSSCHECK = Path("data-sources/processed/bg_gita_gita.crosscheck-gretil")


def _parse(args: argparse.Namespace) -> int:
    dataset = gita_gita.parse(args.source)
    write_jsonl(dataset, args.out)
    extra = [v.reference for v in dataset.verses if v.recension]
    print(f"Wrote {args.out}: {len(dataset.sections)} chapters, {len(dataset.verses)} verses "
          f"({len(dataset.verses) - len(extra)} canonical; extra: {', '.join(extra) or 'none'})")
    for warning in dataset.provenance.get("warnings", []):
        print(f"WARNING: {warning}", file=sys.stderr)
    return 0


def _load(args: argparse.Namespace) -> int:
    # Imported here so `parse` works without database settings.
    from backend.app.db.session import SessionLocal
    from ingestion.load import load_dataset

    dataset = read_jsonl(args.input)
    with SessionLocal() as session:
        report = load_dataset(session, dataset)
        if args.dry_run:
            session.rollback()
        else:
            session.commit()

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(asdict(report), ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    mode = "DRY RUN, rolled back" if args.dry_run else "committed"
    print(f"Load {mode}. Created: {report.created}. Unchanged: {report.unchanged}.")
    if report.flags:
        print(f"{len(report.flags)} rows differ from the input and were left as stored; "
              f"see {args.report}")
    return 0


def _crosscheck(args: argparse.Namespace) -> int:
    from ingestion.gita import gretil

    dataset = read_jsonl(args.input)
    report = gretil.cross_check(dataset, gretil.parse_gretil(args.gretil), gretil.sha256(args.gretil))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    json_path, md_path = Path(f"{args.out}.json"), Path(f"{args.out}.md")
    json_path.write_text(json.dumps(asdict(report), ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(gretil.render_markdown(report), encoding="utf-8")
    print(f"Compared {report.compared} verses: {report.identical} identical, "
          f"{len(report.text_differences)} text differences, "
          f"{len(report.speaker_line_differences)} speaker-line differences.")
    print(f"Review: {md_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m ingestion.gita", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("parse", help="parse gita/gita JSON into a reviewable JSONL file")
    p.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    p.add_argument("--out", type=Path, default=DEFAULT_OUTPUT)
    p.set_defaults(func=_parse)

    p = commands.add_parser("load", help="load a parsed JSONL file into the database")
    p.add_argument("--input", type=Path, default=DEFAULT_OUTPUT)
    p.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    p.add_argument("--dry-run", action="store_true", help="roll back instead of committing")
    p.set_defaults(func=_load)

    p = commands.add_parser("crosscheck", help="compare a parsed JSONL file with GRETIL's text")
    p.add_argument("--input", type=Path, default=DEFAULT_OUTPUT)
    p.add_argument("--gretil", type=Path, default=DEFAULT_GRETIL)
    p.add_argument("--out", type=Path, default=DEFAULT_CROSSCHECK,
                   help="output path without extension; writes .json and .md")
    p.set_defaults(func=_crosscheck)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
