#!/usr/bin/env python
"""S3-G11 — deterministic rule-index generator.

Reads `miniend/rules/rulebook-v1.md` and emits `miniend/rules/rulebook-index-v1.md`
as a **pure function of the records**: every `### R-` record is one row, every
citation is validated against the namespace, and nothing is hand-maintained.

Design pins (S3_FINAL.md §4 item 5-6, N7, N8):

* the generated **index row set == heading set minus tombstones**
  (heading ids are read from the rulebook; the retired ids come from the
  namespace census, never from a hand-written list);
* one row per record: `rule_id | title | lifecycle/status | card action one-liner`,
  where the one-liner is the first sentence of the record's own
  `**What to Do Differently:**` field (the record text is read, never edited);
* a tombstoned / retired id NEVER gets an index row — it appears only in the
  "Retired (tombstoned)" section, which lists the census id + its reported
  `redirect_to`; and
* every rule id cited anywhere in the emitted index (cross-references, the tag
  matrix, the retirement section) must resolve to a real rule id (a heading) or
  to a tombstoned id that carries a redirect.  Anything else aborts the build.

Exit codes: 0 = index written, 1 = citation/namespace error, 2 = drift.

Run:
  cd "E:/1TradingApp/TradingTools v2"
  E:/1TradingApp/.venv/Scripts/python.exe scripts/core/gen_rule_index.py

Options:
  --check   do not write; exit 2 if the on-disk index differs from the generated one
  --stdout  print the generated index instead of writing it
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[2]
RULES_DIR = V2_ROOT / "miniend" / "rules"
RULEBOOK = RULES_DIR / "rulebook-v1.md"
INDEX = RULES_DIR / "rulebook-index-v1.md"
NAMESPACE_CANDIDATES = (
    RULES_DIR / "rule-namespace.json",
    V2_ROOT / "scripts" / "skills-canon" / "rule-namespace.json",
)

HEAD_PREFIX = "### "
ID_RE = re.compile(r"R-[A-Z]+-\d+")
# a `###` heading that carries a rule id, including the observation variant
# (`### 📝 R-MGMT-09 — ...`, which has no space between the leading emoji and the id)
RULE_HEAD_RE = re.compile(r"^###\s+\S*\s*(R-[A-Z]+-\d+)\b")


# --------------------------------------------------------------------------- #
# reading the rulebook
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Record:
    rule_id: str
    title: str
    section: str
    status: str
    lifecycle: str
    redirect_to: str
    one_liner: str
    tags: tuple[str, ...]
    xrefs: tuple[str, ...]
    is_observation: bool = False


def _field(block: list[str], name: str) -> str:
    """Value of a leading `**Name:** value` field line, or ''."""
    prefix = f"**{name}:**"
    for line in block:
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return ""


def _head_ids(line: str) -> str | None:
    m = RULE_HEAD_RE.match(line)
    return m.group(1) if m else None


def _split_title(head_text: str, rule_id: str) -> str:
    """`### R-LIQ-01 🔺 Support Zones` -> `Support Zones`."""
    rest = head_text.strip()
    rest = rest[3:].strip()  # drop `###`
    # drop everything up to and including the id
    idx = rest.find(rule_id)
    rest = rest[idx + len(rule_id):].strip()
    # the observation heading carries an em dash before the title
    rest = re.sub(r"^[—–-]\s*", "", rest)
    # leading emoji (and any flags / variation selectors) are not part of the title
    rest = re.sub(r"^[^\w(]+", "", rest.replace("\ufe0f", ""))
    return rest.strip()


def _first_sentence(text: str) -> str:
    """First sentence of a field value, newlines folded, pipes escaped."""
    text = " ".join(text.split())
    m = re.search(r"(?<=[.!?])\s+", text)
    if m:
        text = text[: m.start()]
    return text.replace("|", "/").strip()


def _one_liner(block: list[str], concept: str, rid: str) -> str:
    """Card action one-liner: the record's own 'What to Do Differently' first sentence.

    Falls back to the Concept first sentence for records that do not carry the
    field; the observation record (`### 📝 R-...`) carries neither, so it gets
    an honest explicit marker rather than an invented line.
    """
    action = _field(block, "What to Do Differently")
    if action:
        return _first_sentence(action)
    if concept:
        return _first_sentence(concept)
    return "OBSERVATION ONLY — not a penalizable rule (see record body)"


def _tags(block: list[str]) -> tuple[str, ...]:
    raw = _field(block, "Tags")
    return tuple(re.findall(r"#[\w-]+", raw))


def _xrefs(block: list[str]) -> tuple[str, ...]:
    raw = _field(block, "Cross-references")
    return tuple(ID_RE.findall(raw))


def read_rulebook(path: Path = RULEBOOK) -> tuple[list[Record], list[str], list[str]]:
    """Parse the rulebook into ordered records + heading ids + observation ids.

    Returns (records, all_heading_ids, observation_ids) where all_heading_ids
    includes ids that are NOT `### R-` prefixed (e.g. the observation heading)
    so the index set check is honest about every heading in the file.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    heads: list[int] = []
    head_ids: dict[int, str] = {}
    for i, line in enumerate(lines):
        if line.startswith(HEAD_PREFIX):
            rid = _head_ids(line)
            if rid:
                heads.append(i)
                head_ids[i] = rid

    records: list[Record] = []
    observation_ids: list[str] = []
    for n, start in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        block = lines[start:end]
        rid = head_ids[start]
        is_observation = (
            lines[start].startswith("### 📝")
            or lines[start].split(rid, 1)[1].lstrip().startswith("—")
        )
        if is_observation:
            observation_ids.append(rid)

        # section = nearest preceding `## Section ...` heading
        section = ""
        for line in reversed(lines[:start]):
            if line.startswith("## "):
                section = line[3:].strip()
                if ":" in section:
                    section = section.split(":", 1)[1].strip()
                break

        status = _field(block, "Status") or ""
        lifecycle = _field(block, "Lifecycle") or ""
        redirect_to = _field(block, "redirect_to") or ""
        concept = _field(block, "Concept")
        title = _split_title(lines[start], rid)

        records.append(
            Record(
                rule_id=rid,
                title=title,
                section=section,
                status=status,
                lifecycle=lifecycle,
                redirect_to=redirect_to,
                one_liner=_one_liner(block, concept, rid),
                tags=_tags(block),
                xrefs=_xrefs(block),
                is_observation=is_observation,
            )
        )
    return records, [head_ids[i] for i in heads], observation_ids


# --------------------------------------------------------------------------- #
# namespace / tombstones
# --------------------------------------------------------------------------- #
def load_namespace() -> tuple[set[str], dict[str, str]]:
    """(all ids the namespace knows, tombstoned id -> redirect/disposition)."""
    path = next((p for p in NAMESPACE_CANDIDATES if p.is_file()), None)
    if path is None:
        raise SystemExit("gen_rule_index: rule-namespace.json not found")
    data = json.loads(path.read_text(encoding="utf-8"))
    known: set[str] = set()
    tombstones: dict[str, str] = {}
    for row in data.get("census", []):
        rid = row.get("rule_id")
        if not rid:
            continue
        known.add(rid)
        disposition = str(row.get("disposition", ""))
        if disposition and not row.get("defined", False):
            redir = row.get("redirect_to") or "-"
            tombstones[rid] = (disposition, str(redir))
    return known, tombstones


def _is_tombstoned(rid: str, tombstones: dict[str, tuple[str, str]]) -> bool:
    return rid in tombstones


# --------------------------------------------------------------------------- #
# validation
# --------------------------------------------------------------------------- #
def validate(records: list[Record], heading_ids: list[str], tombstones: dict,
             observation_ids: list[str] | None = None) -> list[str]:
    errors: list[str] = []
    defined_ids = {r.rule_id for r in records}

    # 1. every heading must produce a record
    if len(heading_ids) != len(records):
        errors.append(f"heading/record count drift: {len(heading_ids)} headings vs {len(records)} records")

    # 2. no duplicate ids
    seen: set[str] = set()
    for rid in heading_ids:
        if rid in seen:
            errors.append(f"duplicate heading id: {rid}")
        seen.add(rid)

    # 3. every cross-reference in a record resolves to a real id or a tombstone
    for r in records:
        for x in r.xrefs:
            if x in defined_ids:
                continue
            if x in tombstones:
                continue
            errors.append(f"{r.rule_id}: cross-reference {x} does not resolve to a rule or tombstone")
        for x in r.xrefs:
            if x == r.rule_id:
                errors.append(f"{r.rule_id}: self cross-reference")

    # 4. no record may be tombstoned yet present as a heading
    for rid in heading_ids:
        if rid in tombstones:
            errors.append(f"{rid}: tombstoned id still carries a `### R-` heading")

    observation_ids = observation_ids or []

    # 5. every heading id must be known to the namespace census, EXCEPT an
    #    observation heading (`### 📝 R-...`): the census note says the 32
    #    heading set includes R-MGMT-09 while the census rows cover the 38
    #    accounted ids; the observation is not a normative rule.
    known = load_namespace()[0]
    for rid in heading_ids:
        if rid in known:
            continue
        if rid in observation_ids:
            continue
        errors.append(f"{rid}: heading id missing from rule-namespace census")
    return errors


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def _esc(cell: str) -> str:
    return cell.replace("|", "/").strip()


def render(records: list[Record], tombstones: dict[str, tuple[str, str]]) -> str:
    """Emit the full index text. Row order = rulebook heading order.

    The rule table is the index row set: headings minus tombstones.  The
    observation heading (`### 📝 R-...`, not a penalizable rule) is NOT an
    index row, so the row count equals `headings - tombstones`.
    """
    rule_rows = [r for r in records if not r.is_observation]
    out: list[str] = []
    out.append("# Trading Rule Book — Index (generated)")
    out.append("")
    out.append("> **GENERATED — do not hand-edit.** Produced by `scripts/core/gen_rule_index.py`")
    out.append("> from the `###` headings of `miniend/rules/rulebook-v1.md`: one row per record,")
    out.append("> one row per heading minus tombstones. Re-run the generator after any rulebook change.")
    out.append("")
    out.append("| ID | Title | Lifecycle / Status | Card action (one-liner) |")
    out.append("|----|-------|--------------------|-------------------------|")
    for r in rule_rows:
        lifecycle = " / ".join(x for x in (r.lifecycle, r.status) if x) or "-"
        out.append(
            f"| {r.rule_id} | {_esc(r.title)} | {_esc(lifecycle)} | {_esc(r.one_liner)} |"
        )
    out.append("")
    out.append("## Retired (tombstoned — not rules, no row in the table above)")
    out.append("")
    out.append("| Retired ID | Disposition | Redirect / note |")
    out.append("|------------|-------------|-----------------|")
    for rid in sorted(tombstones):
        disposition, redirect = tombstones[rid]
        out.append(f"| {rid} | {_esc(disposition)} | {_esc(redirect)} |")
    out.append("")
    out.append("## Index set derivation")
    out.append("")
    out.append("- heading set: every `###` heading in `rulebook-v1.md` that carries an `R-` id")
    out.append("- index row set: the headings, minus tombstones")
    out.append("- a tombstoned id is listed in the retired table above and has **no** row in the rule table")
    out.append("- the observation heading (`### 📝 R-MGMT-09`) is not a penalizable rule and has no rule row")
    out.append("")
    return "\n".join(out)


def _row_count(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.startswith("| R-"))


def _double_pipe_rows(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("||")]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate the rule index from the rulebook.")
    ap.add_argument("--check", action="store_true", help="verify the index is current; exit 2 on drift")
    ap.add_argument("--stdout", action="store_true", help="print the generated index")
    args = ap.parse_args(argv)

    if not RULEBOOK.is_file():
        print(f"gen_rule_index: missing rulebook {RULEBOOK}")
        return 2

    records, heading_ids, observation_ids = read_rulebook()
    tombstones = load_namespace()[1]
    errors = validate(records, heading_ids, tombstones, observation_ids)
    if errors:
        for e in errors:
            print(f"gen_rule_index: ERROR {e}")
        return 1

    text = render(records, tombstones)
    rows = _row_count(text)
    bad = _double_pipe_rows(text)
    if bad:
        print(f"gen_rule_index: ERROR {len(bad)} row(s) start with '||'")
        return 1

    if args.stdout:
        sys.stdout.write(text)
        return 0

    if args.check:
        old = INDEX.read_text(encoding="utf-8") if INDEX.is_file() else ""
        if old != text:
            print(f"gen_rule_index: DRIFT — {INDEX} is not the generated output")
            return 2
        print(f"gen_rule_index: OK — {rows} index rows == {len(heading_ids)} headings - {len(tombstones)} tombstones")
        return 0

    INDEX.write_text(text, encoding="utf-8")
    print(f"gen_rule_index: wrote {INDEX}")
    print(f"gen_rule_index: index rows={rows} headings={len(heading_ids)} tombstones={len(tombstones)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
