#!/usr/bin/env python3
"""ReCalc CLI - Analyze Python scripts for redundant computations."""
import argparse
import ast
import json
import sys
from pathlib import Path

from recalc import RedundancyTracker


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
    parser.add_argument("--json", dest="as_json", action="store_true",
                        help="Output JSON report")
    parser.add_argument("--threshold", type=int, default=1,
                        help="Min redundant calls to report (default: 1)")
    args = parser.parse_args()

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

    if args.as_json:
        print(json.dumps(tracker.report(args.threshold), indent=2))
    else:
        tracker.print_report(args.threshold)


if __name__ == "__main__":
    main()
