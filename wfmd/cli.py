"""CLI entry point for wfmd."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .parser import WorkflowParser
from .reporter import TextReporter, JsonReporter, MarkdownReporter


def main():
    parser = argparse.ArgumentParser(
        description="wfmd — Workflow Markdown Parser & Reporter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  wfmd tasks.md                          # Text report (default)
  wfmd tasks.md --format json            # JSON output
  wfmd tasks.md --format markdown        # Markdown report
  wfmd tasks.md --summary                # One-line summary
  wfmd *.md                              # Batch process all markdown files
        """,
    )

    parser.add_argument(
        "files",
        nargs="+",
        help="Markdown file(s) to parse",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=["text", "json", "markdown"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--summary",
        "-s",
        action="store_true",
        help="Print one-line summary only",
    )
    parser.add_argument(
        "--version",
        "-v",
        action="version",
        version=f"wfmd {__version__}",
    )

    args = parser.parse_args()

    all_files = []
    for pattern in args.files:
        path = Path(pattern)
        if "*" in pattern:
            all_files.extend(sorted(Path().glob(pattern)))
        else:
            all_files.append(path)

    if not all_files:
        print("❌ No matching files found.", file=sys.stderr)
        sys.exit(1)

    wf_parser = WorkflowParser()
    text_reporter = TextReporter()
    json_reporter = JsonReporter()
    md_reporter = MarkdownReporter()

    for filepath in all_files:
        if not filepath.exists():
            print(f"❌ File not found: {filepath}", file=sys.stderr)
            continue

        try:
            workflow = wf_parser.parse_file(str(filepath))

            if args.summary:
                print(text_reporter.summary(workflow))
            elif args.format == "json":
                print(json_reporter.report(workflow))
            elif args.format == "markdown":
                print(md_reporter.report(workflow))
            else:
                print(text_reporter.report(workflow))

        except Exception as e:
            print(f"❌ Error processing {filepath}: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
