#!/usr/bin/env python3
"""Validate BoatRacing locale files against messages_en.yml.

Usage:
    python tools/check_locales.py
    python tools/check_locales.py --langs uk,id,ar
    python tools/check_locales.py --strict

For every ``src/main/resources/lang/messages_<code>.yml`` the script verifies:
  * the file decodes as UTF-8 and every content line is ``key: "value"``
  * every key from the reference bundle exists in the locale (missing = error)
  * no keys that do not exist in the reference bundle (extra = error)
  * no duplicated keys (error)
  * no key has both an inline value and child keys, e.g. ``general: ""`` with nested entries (error)
  * the same ``{placeholders}`` per key (error)
  * the same colour codes (``&x``) and escape sequences such as ``\\uXXXX`` per key (warning)
  * values identical to English are reported as possible untranslated text (warning),
    except pure command-syntax keys such as ``admin.help.*`` which are identical on purpose

The exit code is 1 when any error is found (or any warning when ``--strict``).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ENTRY_RE = re.compile(r"^(?P<indent>\s*)(?P<key>[A-Za-z0-9_.-]+):(?:\s*(?P<value>.*?))?\s*$")
LIST_ITEM_RE = re.compile(r"^(?P<indent>\s*)-(?:\s+(?P<value>.*?))?\s*$")
PLACEHOLDER_RE = re.compile(r"\{[^{}\s]+\}")
COLOR_RE = re.compile(r"&[0-9a-fk-or]", re.IGNORECASE)
ESCAPE_RE = re.compile(r"\\u[0-9a-fA-F]{4}|\\n")
WORD_RE = re.compile(r"[A-Za-z]{3,}")

LIST_LIMIT = 12

# Pure command-syntax entries: they only contain the command and argument tokens,
# so they are identical in every locale and must not be translated.
IGNORED_UNTRANSLATED = {
    "admin.help.team-create",
    "admin.help.team-delete",
    "admin.help.team-rename",
    "admin.help.team-color",
    "admin.help.team-add",
    "admin.help.team-remove",
    "admin.help.player-setteam",
    "admin.help.player-setnumber",
    "admin.help.player-setboat",
}

# Values that are correctly identical to English because the target language uses the
# same word (native cognate). Keyed by locale code.
ACCEPTED_IDENTICAL = {
    "es": {"gui.admin.lore-color"},      # "Color" is also the Spanish word
    "es_419": {"gui.admin.lore-color"},  # "Color" is also the Spanish word
}


class LocaleError(Exception):
    """Raised when a locale file cannot be parsed."""


def parse_locale(path: Path) -> tuple[list[dict], int]:
    """Return the ordered key entries of a locale file and its line count."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise LocaleError(f"not valid UTF-8 ({exc})") from exc

    entries: list[dict] = []
    stack: list[tuple[int, str]] = []
    seen: dict[str, int] = {}
    list_counters: dict[str, int] = {}

    for lineno, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue

        match = ENTRY_RE.match(raw)
        list_match = None if match else LIST_ITEM_RE.match(raw)
        if match is None and list_match is None:
            raise LocaleError(f"line {lineno}: unsupported syntax: {raw!r}")

        if match is not None:
            indent = len(match.group("indent"))
            key = match.group("key")
            value = (match.group("value") or "").strip()
        else:
            indent = len(list_match.group("indent"))
            key = None
            value = (list_match.group("value") or "").strip()
        if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
            value = value[1:-1]

        if key is None:
            if not stack:
                raise LocaleError(f"line {lineno}: list item without a parent key")
            parent_path = ".".join([entry_key for _, entry_key in stack])
            index = list_counters.get(parent_path, 0)
            list_counters[parent_path] = index + 1
            key_path = f"{parent_path}[{index}]"
        else:
            while stack and stack[-1][0] >= indent:
                stack.pop()
            key_path = ".".join([entry_key for _, entry_key in stack] + [key])

        if key_path in seen:
            raise LocaleError(f"line {lineno}: duplicate key '{key_path}' (first at line {seen[key_path]})")
        seen[key_path] = lineno

        text_only = PLACEHOLDER_RE.sub("", ESCAPE_RE.sub("", COLOR_RE.sub("", value)))
        if match is not None:
            has_inline = (match.group("value") or "").strip() != ""
        else:
            has_inline = value != ""
        entries.append(
            {
                "path": key_path,
                "value": value,
                "line": lineno,
                "has_inline": has_inline,
                "placeholders": tuple(sorted(PLACEHOLDER_RE.findall(value))),
                "colors": tuple(sorted(COLOR_RE.findall(value))),
                "escapes": tuple(sorted(ESCAPE_RE.findall(value))),
                "wordy": bool(WORD_RE.search(text_only)),
            }
        )
        if key is not None:
            stack.append((indent, key))

    paths = [entry["path"] for entry in entries]
    for entry in entries:
        if not entry["has_inline"]:
            continue
        prefix = entry["path"] + "."
        if any(other.startswith(prefix) for other in paths):
            raise LocaleError(
                f"line {entry['line']}: key '{entry['path']}' has an inline value and child keys"
            )

    return entries, len(text.splitlines())


def compare(ref_entries: list[dict], loc_entries: list[dict], code: str) -> tuple[list[tuple[str, list[str]]], list[tuple[str, list[str]]]]:
    ref_map = {entry["path"]: entry for entry in ref_entries}
    loc_map = {entry["path"]: entry for entry in loc_entries}
    accepted = ACCEPTED_IDENTICAL.get(code, set())

    missing = [entry["path"] for entry in ref_entries if entry["path"] not in loc_map]
    extra = [entry["path"] for entry in loc_entries if entry["path"] not in ref_map]

    placeholder_diffs: list[str] = []
    color_diffs: list[str] = []
    escape_diffs: list[str] = []
    untranslated: list[str] = []

    for path, loc in loc_map.items():
        ref = ref_map.get(path)
        if ref is None:
            continue
        if ref["placeholders"] != loc["placeholders"]:
            placeholder_diffs.append(f"{path}: EN {list(ref['placeholders'])} != {list(loc['placeholders'])}")
        if ref["colors"] != loc["colors"]:
            color_diffs.append(f"{path}: EN {list(ref['colors'])} != {list(loc['colors'])}")
        if ref["escapes"] != loc["escapes"]:
            escape_diffs.append(path)
        if ref["wordy"] and loc["value"] == ref["value"] and path not in IGNORED_UNTRANSLATED and path not in accepted:
            untranslated.append(path)

    errors: list[tuple[str, list[str]]] = []
    warnings: list[tuple[str, list[str]]] = []

    if missing:
        errors.append(("missing keys", missing))
    if extra:
        errors.append(("extra keys", extra))
    if placeholder_diffs:
        errors.append(("placeholder mismatches", placeholder_diffs))
    if color_diffs:
        warnings.append(("colour-code differences", color_diffs))
    if escape_diffs:
        warnings.append(("escape-sequence differences", escape_diffs))
    if untranslated:
        warnings.append(("values identical to English (possible untranslated text)", untranslated))

    ref_order = [entry["path"] for entry in ref_entries]
    loc_order = [entry["path"] for entry in loc_entries]
    if not missing and not extra and loc_order != ref_order:
        warnings.append(("key order differs from the reference", ["(same keys, different order)"]))

    return errors, warnings


def short_list(items: list[str], limit: int = LIST_LIMIT) -> str:
    shown = ", ".join(items[:limit])
    if len(items) > limit:
        shown += f", ... (+{len(items) - limit} more)"
    return shown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate BoatRacing locale files against messages_en.yml")
    parser.add_argument("--resources-dir", type=Path, default=None, help="directory with messages_*.yml (default: src/main/resources/lang)")
    parser.add_argument("--reference", type=Path, default=None, help="reference bundle (default: messages_en.yml)")
    parser.add_argument("--langs", default=None, help="comma-separated language codes to check (default: all)")
    parser.add_argument("--strict", action="store_true", help="fail on warnings as well")
    args = parser.parse_args(argv)

    resources = args.resources_dir or Path(__file__).resolve().parent.parent / "src" / "main" / "resources" / "lang"
    if not resources.is_dir():
        print(f"error: resources directory not found: {resources}", file=sys.stderr)
        return 2
    reference = resources / args.reference if args.reference else resources / "messages_en.yml"
    if not reference.is_file():
        print(f"error: reference bundle not found: {reference}", file=sys.stderr)
        return 2

    try:
        ref_entries, ref_lines = parse_locale(reference)
    except LocaleError as exc:
        print(f"error: {reference.name}: {exc}", file=sys.stderr)
        return 2

    wanted = {code.strip() for code in args.langs.split(",")} if args.langs else None
    locales = [path for path in sorted(resources.glob("messages_*.yml")) if path.name != reference.name]

    print(f"Reference: {reference.name} ({len(ref_entries)} keys, {ref_lines} lines)")
    print()

    checked = passed = failed = 0
    error_count = warning_count = 0

    for path in locales:
        code = path.stem[len("messages_"):]
        if wanted is not None and code not in wanted:
            continue

        checked += 1
        try:
            loc_entries, loc_lines = parse_locale(path)
        except LocaleError as exc:
            failed += 1
            error_count += 1
            print(f"[FAIL] {path.name}: {exc}")
            continue

        errors, warnings = compare(ref_entries, loc_entries, code)
        if loc_lines != ref_lines:
            warnings.append((f"line count differs (reference: {ref_lines})", [str(loc_lines)]))

        status = "FAIL" if errors else ("WARN" if warnings else "OK")
        print(f"[{status}] {path.name}: {len(loc_entries)} keys, {loc_lines} lines")
        for label, items in errors:
            error_count += len(items)
            print(f"    error: {label} ({len(items)}): {short_list(items)}")
        for label, items in warnings:
            warning_count += len(items)
            print(f"    warning: {label} ({len(items)}): {short_list(items)}")

        if errors:
            failed += 1
        else:
            passed += 1

    print()
    print(f"Checked {checked} locale(s) against {reference.name}: {passed} OK, {failed} failed")
    print(f"Totals: {error_count} error(s), {warning_count} warning(s)")

    if failed:
        return 1
    if args.strict and warning_count:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
