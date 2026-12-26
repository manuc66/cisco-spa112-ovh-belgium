#!/usr/bin/env python3
"""Validate the Belgian dial plan published in README*.md for the Cisco SPA112.

The script parses the dial plan from every README translation, checks that all
translations publish the same dial plan, compiles each alternative to a regular
expression using the SPA dial plan syntax subset used here (digits, x, [...]
classes and '.' repetition) and checks that:

* the plan is syntactically valid and fits the 128-character SPA limit;
* no S0 alternative matches a strict prefix of a valid number (which would make
  the ATA dial too early, e.g. truncating a 10-digit Belgian mobile to 9 digits);
* emergencies, Belgian fixed lines, Belgian mobile ranges and international
  numbers are matched;
* emergency, fixed and mobile numbers are dialled immediately when complete.

Run with: python3 tests/test_dialplan.py
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIAL_PLAN_BLOCK = re.compile(r"```[^\n]*\n(\([^\n]*S0[^\n]*\))\s*\n```")

EMERGENCIES = ["112", "100", "101"]

FIXED = [
    "011223344",
    "015123456",
    "021234567",
    "032123456",
    "042232111",
    "043123456",
    "044123456",
    "050123456",
    "051123456",
    "052123456",
    "053123456",
    "054123456",
    "055123456",
    "056123456",
    "057123456",
    "058123456",
    "059123456",
    "060123456",
    "061123456",
    "063123456",
    "064123456",
    "065123456",
    "067123456",
    "068123456",
    "069123456",
    "071123456",
    "080012345",
    "081123456",
    "082123456",
    "083123456",
    "084123456",
    "085123456",
    "086123456",
    "087123456",
    "089123456",
]

MOBILE = [
    "0451123456",
    "0455123456",
    "0456123456",
    "0458123456",
    "0460123456",
    "0461123456",
    "0465123456",
    "0466123456",
    "0467123456",
    "0468123456",
    "0469123456",
    "0470123456",
    "0479123456",
    "0480123456",
    "0481123456",
    "0482123456",
    "0483123456",
    "0489123456",
    "0490123456",
    "0499123456",
]

INTERNATIONAL = [
    "001234567890",
    "003219876543",
    "003242870845",
    "0032475123456",
    "0033123456789",
    "00441234567890",
    "004915123456789",
    "0031612345678",
]


def extract_dial_plan() -> str:
    readmes = sorted(ROOT.glob("README*.md"))
    if not readmes:
        raise AssertionError("No README*.md found")
    plans = {}
    for readme in readmes:
        text = readme.read_text(encoding="utf-8")
        matches = [m.group(1).strip() for m in DIAL_PLAN_BLOCK.finditer(text)]
        if not matches:
            raise AssertionError(f"Dial plan code block not found in {readme.name}")
        # The plan appears in section 1 and again in the FAQ: keep them in sync.
        if len(set(matches)) != 1:
            raise AssertionError(f"The dial plan differs between sections of {readme.name}")
        plans[readme.name] = matches[0]
    if len(set(plans.values())) != 1:
        details = "\n".join(f"  {name}: {plan}" for name, plan in plans.items())
        raise AssertionError(f"The dial plan differs between translations:\n{details}")
    print("Checked translations: " + ", ".join(plans))
    return next(iter(plans.values()))


def class_to_regex(cls: str) -> str:
    out = []
    i = 0
    while i < len(cls):
        if i + 2 < len(cls) and cls[i + 1] == "-":
            out.append(f"{cls[i]}-{cls[i + 2]}")
            i += 3
        else:
            ch = cls[i]
            out.append(ch if ch.isdigit() else re.escape(ch))
            i += 1
    return "[" + "".join(out) + "]"


def alternative_to_regex(alt: str) -> str:
    i = 0
    out = []
    while i < len(alt):
        ch = alt[i]
        if ch == "x":
            token = r"\d"
            i += 1
        elif ch == "[":
            end = alt.index("]", i)
            token = class_to_regex(alt[i + 1 : end])
            i = end + 1
        elif ch.isdigit():
            token = re.escape(ch)
            i += 1
        else:
            raise ValueError(f"Unexpected character {ch!r} in alternative {alt!r}")
        if i < len(alt) and alt[i] == ".":
            token += "*"
            i += 1
        out.append(token)
    return "".join(out)


def parse_plan(plan: str):
    if not (plan.startswith("(") and plan.endswith(")")):
        raise AssertionError("Dial plan must be wrapped in parentheses")
    if len(plan) > 128:
        raise AssertionError(f"Dial plan too long ({len(plan)} chars, max 128)")
    alternatives = []
    for raw_alt in plan[1:-1].split("|"):
        s0 = bool(re.search(r"S0$", raw_alt))
        base = re.sub(r"S\d+$", "", raw_alt)
        if not base or not re.fullmatch(r"[0-9x\[\]\-.]+", base):
            raise AssertionError(f"Invalid characters in alternative {raw_alt!r}")
        alternatives.append((raw_alt, re.compile("^" + alternative_to_regex(base) + "$"), s0))
    return alternatives


def early_match(alternatives, number: str):
    for length in range(1, len(number)):
        prefix = number[:length]
        for raw_alt, regex, s0 in alternatives:
            if s0 and regex.match(prefix):
                return prefix, raw_alt
    return None


def main() -> int:
    plan = extract_dial_plan()
    alternatives = parse_plan(plan)
    print(f"Dial plan ({len(plan)} chars): {plan}")

    errors = []

    for category, numbers in (
        ("urgence", EMERGENCIES),
        ("fixe", FIXED),
        ("mobile", MOBILE),
        ("international", INTERNATIONAL),
    ):
        for number in numbers:
            early = early_match(alternatives, number)
            if early:
                errors.append(
                    f"{category} {number}: envoi prématuré sur {early[0]!r} "
                    f"(motif {early[1]})"
                )
            if not any(regex.match(number) for _, regex, _ in alternatives):
                errors.append(f"{category} {number}: aucun motif ne correspond")

    for number in EMERGENCIES + FIXED + MOBILE:
        if not any(s0 and regex.match(number) for _, regex, s0 in alternatives):
            errors.append(f"{number}: pas d'envoi immédiat (S0) une fois complet")

    if errors:
        print("\n".join("ERREUR: " + e for e in errors))
        return 1
    print(
        f"OK: {len(EMERGENCIES)} urgences, {len(FIXED)} fixes, "
        f"{len(MOBILE)} mobiles et {len(INTERNATIONAL)} internationaux validés."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
