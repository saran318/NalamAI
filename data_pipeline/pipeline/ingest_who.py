"""CLI entry point for automated WHO knowledge ingestion."""

import argparse
import json
from typing import List, Optional

from data_pipeline.pipeline.who_ingest.ingester import run_ingestion


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Refresh and enrich NalamAI's approved WHO knowledge base."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch, extract, and validate without writing JSON files or ChromaDB.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-process sources even if the content SHA-256 hash is unchanged.",
    )
    parser.add_argument(
        "--source",
        action="append",
        dest="sources",
        help="Filter to a specific disease_id (repeatable).",
    )
    parser.add_argument(
        "--json-report",
        action="store_true",
        help="Print the ingestion report as JSON.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    report = run_ingestion(
        dry_run=args.dry_run,
        force=args.force,
        source_filter=args.sources,
    )

    if args.json_report:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(
            f"WHO Ingestion Summary (dry_run={report.dry_run}, force={report.force}): "
            f"total={report.total_sources}, updated={report.updated_count}, "
            f"unchanged={report.unchanged_count}, failed={report.failed_count}, "
            f"committed={report.committed}"
        )
        if report.missing_tamil_sources:
            print(
                "Missing approved Tamil WHO URLs (preserved existing verified Tamil text): "
                + ", ".join(report.missing_tamil_sources)
            )
        for err in report.errors:
            print(f"ERROR: {err}")

    return 0 if report.failed_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
