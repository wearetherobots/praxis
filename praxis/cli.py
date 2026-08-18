"""praxis — command line."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .compiler import compile_intent, render_text
from .lint import lint, report
from .parser import PraxisSyntaxError, load
from .targets import TARGETS, resolve

USAGE = """praxis — an opinionated framework for prompt engineering

  praxis lint     <file.praxis> [--strict]
  praxis compile  <file.praxis> --target claude|gpt|llama [--json]
  praxis targets
  praxis explain  <CODE>

You cannot ship a prompt you have not specified.
"""


def _load(path: str):
    try:
        return load(path)
    except PraxisSyntaxError as e:
        print(f"\033[31mparse error\033[0m  {e}", file=sys.stderr)
        raise SystemExit(2)
    except FileNotFoundError:
        print(f"\033[31merror\033[0m  no such file: {path}", file=sys.stderr)
        raise SystemExit(2)


def cmd_lint(args) -> int:
    intent = _load(args.file)
    findings = lint(intent)
    print(report(intent, findings, color=not args.no_color))
    if args.strict and findings:
        print("  \033[33mstrict: warnings treated as errors\033[0m\n")
        return 1
    return 1 if any(f.is_error for f in findings) else 0


def cmd_compile(args) -> int:
    intent = _load(args.file)
    findings = lint(intent)
    errors = [f for f in findings if f.is_error]
    if errors and not args.force:
        print(report(intent, findings, color=not args.no_color), file=sys.stderr)
        print(
            "\033[31mrefusing to compile.\033[0m "
            "Fix the errors above, or use --force to see it anyway.\n",
            file=sys.stderr,
        )
        return 1

    for name in args.target:
        target = resolve(name)
        compiled = compile_intent(intent, target)
        if args.json:
            print(compiled.to_json())
        else:
            print(render_text(compiled, color=not args.no_color))
        if args.out:
            out = Path(args.out)
            out.mkdir(parents=True, exist_ok=True)
            f = out / f"{intent.name}.{target.id}.json"
            f.write_text(compiled.to_json(), encoding="utf-8")
            print(f"  written: {f}\n")
    return 0


def cmd_targets(args) -> int:
    from .targets import SOURCES

    for t in TARGETS.values():
        flag = "" if t.sources else "  \033[33m[unverified]\033[0m"
        print(f"\n\033[1m{t.id}\033[0m  —  {t.label}{flag}")
        print(f"  structure            {t.structure}")
        print(f"  role                 {t.role_placement}")
        print(f"  documents            {t.documents}")
        print(f"  restate constraints  {t.restate_constraints}")
        print(f"  quote grounding      {t.quote_grounding}")
        print(f"  reasoning            {t.reasoning_style}")
        for n in t.notes:
            print(f"    \033[90m· {n}\033[0m")
        for s in t.sources:
            print(f"    \033[90msource: {SOURCES.get(s, s)}\033[0m")
        if not t.sources:
            print("    \033[33mno source — corrections welcome, see CONTRIBUTING.md\033[0m")
    print()
    return 0


def cmd_explain(args) -> int:
    from .lint import RULES_DOC

    code = args.code.upper()
    if code not in RULES_DOC:
        print(f"unknown rule {code}. known: {', '.join(sorted(RULES_DOC))}")
        return 2
    print(f"\n\033[1m{code}\033[0m  {RULES_DOC[code]}\n")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="praxis", add_help=False)
    p.add_argument("--no-color", action="store_true")
    sub = p.add_subparsers(dest="cmd")

    pl = sub.add_parser("lint")
    pl.add_argument("file")
    pl.add_argument("--strict", action="store_true",
                    help="treat warnings as errors (use this in CI)")
    pl.add_argument("--no-color", action="store_true")
    pl.set_defaults(fn=cmd_lint)

    pc = sub.add_parser("compile")
    pc.add_argument("file")
    pc.add_argument("--target", "-t", action="append", default=[])
    pc.add_argument("--json", action="store_true")
    pc.add_argument("--out", default=None)
    pc.add_argument("--force", action="store_true")
    pc.add_argument("--no-color", action="store_true")
    pc.set_defaults(fn=cmd_compile)

    pt = sub.add_parser("targets")
    pt.add_argument("--no-color", action="store_true")
    pt.set_defaults(fn=cmd_targets)

    pe = sub.add_parser("explain")
    pe.add_argument("code")
    pe.add_argument("--no-color", action="store_true")
    pe.set_defaults(fn=cmd_explain)

    args = p.parse_args(argv)
    if not getattr(args, "cmd", None):
        print(USAGE)
        return 0
    if args.cmd == "compile" and not args.target:
        args.target = ["claude"]
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
