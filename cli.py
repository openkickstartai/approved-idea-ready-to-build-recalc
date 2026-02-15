#!/usr/bin/env python3
"""ReCalc CLI - Analyze Python scripts for redundant computations."""
import argparse
import ast
import sys
from pathlib import Path

from recalc import RedundancyTracker
from report_formatter import format_text, format_json, format_sarif


class _Injector(ast.NodeTransformer):
    """AST transformer that injects @__rt__.track on every function."""

    def _decorator_node(self):
        return ast.Attribute(
            value=ast.Name(id="__rt__", ctx=ast.Load()),
            attr="track",
            ctx=ast.Load(),
        )

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        node.decorator_list.insert(0, self._decorator_node())
        return node

    def visit_AsyncFunctionDef(self, node):
        self.generic_visit(node)
        node.decorator_list.insert(0, self._decorator_node())
        return node


def main():
    parser = argparse.ArgumentParser(
        prog="recalc",
        description="Detect redundant computations in Python code",
    )
    parser.add_argument("script", help="Python script to analyze")
    parser.add_argument("--format", dest="fmt", choices=["text", "json", "sarif"],
                        default="text", help="Output format (default: text)")
    parser.add_argument("--json", dest="as_json", action="store_true",
                        help="Output JSON report (shortcut for --format json)")
    parser.add_argument("--threshold", type=int, default=1,
                        help="Min redundant calls to report (default: 1)")
    parser.add_argument("--output", "-o", dest="output_file", default=None,
                        help="Write report to file instead of stdout")
    args = parser.parse_args()

    # --json is a legacy shortcut for --format json
    if args.as_json:
        args.fmt = "json"

    path = Path(args.script)
    if not path.exists():
        print(f"Error: {path} not found", file=sys.stderr)
        sys.exit(1)

    tracker = RedundancyTracker()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, str(path))
    tree = _Injector().visit(tree)
    ast.fix_missing_locations(tree)

    ns = {"__rt__": tracker, "__name__": "__main__", "__file__": str(path),
          "__builtins__": __builtins__}
    exec(compile(tree, str(path), "exec"), ns)

    report_data = tracker.report(threshold=args.threshold)

    formatters = {
        "text": format_text,
        "json": format_json,
        "sarif": format_sarif,
    }
    output = formatters[args.fmt](report_data, str(path))

    if args.output_file:
        out_path = Path(args.output_file)
        out_path.write_text(output, encoding="utf-8")
        print(f"Report written to {out_path}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
