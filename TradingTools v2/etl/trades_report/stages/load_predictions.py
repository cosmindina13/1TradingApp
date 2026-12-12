"""
load_predictions.py — source stage: load prediction fragments (markdown) into ctx.predictions.

Runs right after parse; trades pass through untouched (same list object).

Contract (spec: load_predictions stage):
  NAME == "load_predictions"; run(trades, ctx) -> trades (SAME list object).
  Input : ctx.fragment_paths (list[str]) — markdown files, in order.
          If absent/empty: leave ctx.predictions untouched, return trades.
  For each path (in order):
    - read_text(utf-8); on OSError -> ctx.held.append({"fingerprint": "load:<path>",
      "reason": "missing file"}) and continue.
    - Split the document into blocks at every "### ..." heading. A block whose heading
      matches the prediction pattern yields one prediction dict; any other heading
      (e.g. "### 🕕 ... — Observation logged") starts an ignored block, so observation
      content and "---" separators never leak into a prediction's values.
    - Parse labeled lines: "Status:", "Prediction (..):", "Entry rationale:",
      "Key levels:", "Scenario:", "Outcome:". A labeled line starts a value; subsequent
      non-blank, non-label, non-heading lines append to the current value joined by a
      single space. Values are stripped.
  Footer: a line containing "pred-meta" and JSON braces -> extract the substring from
          the first "{" to the last "}" on that line and json.loads it. Only the keys
          lock_start, outcome_at, planned_direction, max_trades, trade_ids are passed
          through. On a JSON error: a {"fingerprint": "load:<path>#<num>",
          "reason": "bad pred-meta"} held entry is appended and the footer is ignored.
  status: split on the first " — " (em dash with spaces) -> status + status_note;
          status_note is omitted when there is no remainder or it is empty.
  prediction: strip one surrounding pair of double quotes if the value starts and ends
          with one.
  Required: lock_time, status, prediction. A missing one -> skip the block and
          ctx.held.append({"fingerprint": "load:<path>#<num>",
                           "reason": "missing <field>"}).
  Dict keys only: lock_time, window (if present), status, status_note (if any),
          prediction, rationale/key_levels/scenario/outcome (only if the label was
          present), and footer passthrough keys. trade_ids is never added unless the
          footer contains it.
  Effect: ctx.predictions = the loaded list (in file order).
          ctx.notes.append("LOAD predictions=<n> sources=<files attempted count>").
"""

from __future__ import annotations

import json
import re
from pathlib import Path

NAME = "load_predictions"

#: Heading that starts a prediction block: "### Prediction #N — HH:MM UTC (window)".
_PREDICTION_HEADING = re.compile(
    r"^### Prediction #(\d+) — (\d{2}:\d{2}(?::\d{2})?) UTC(?: \((.*?)\))?\s*$"
)
#: Any level-3 heading (used to delimit blocks so observation blocks are skipped).
_ANY_HEADING = re.compile(r"^#{1,3} \S")
#: A line carrying a pred-meta footer.
_PRED_META = re.compile(r"pred-meta")
#: Labeled lines, in the fixed order they may appear in a block.
_LABELS = (
    ("Status:", "status"),
    ("Prediction (≤10 words):", "prediction"),
    ("Prediction (≤15 words):", "prediction"),
    ("Prediction:", "prediction"),
    ("Entry rationale:", "rationale"),
    ("Key levels:", "key_levels"),
    ("Scenario analysis:", "scenario"),
    ("Scenario:", "scenario"),
    ("Risk plan:", "risk_plan"),
    ("Rules checked:", "rules_checked"),
    ("Outcome:", "outcome"),
    ("Lock:", "lock"),
    ("Time:", "time"),
    ("Window:", "window"),
    ("User's read:", "user_read"),
    ("Locked read:", "locked_read"),
    ("Interpretation:", "interpretation"),
    ("Source:", "source"),
    ("Kind:", "kind"),
)
#: Keys carried through from the pred-meta footer (no others).
_PASSTHROUGH = ("lock_start", "outcome_at", "planned_direction", "max_trades", "trade_ids")
#: Observation heading: "### 🕕 HH:MM[-HH:MM] UTC — Observation logged ...".
_OBSERVATION_HEADING = re.compile(
    r"^### 🕕\s+(\d{2}:\d{2})(?:\s*[–-]\s*(\d{2}:\d{2}))?\s+UTC\s+—\s+Observation logged.*$"
)
#: Loose 🕕 headings (owner 2026-12-12): date-prefixed ranges + POST-SESSION / N/A tokens.
_OBSERVATION_HEADING_LOOSE = re.compile(
    r"^### 🕕\s+(?:\d{4}-\d{2}-\d{2}\s+)?(?:(\d{2}:\d{2})(?:\s*[–-]\s*(\d{2}:\d{2}))?|(POST-SESSION|N/A))\s+UTC\s+—\s+Observation logged.*$"
)
#: Phase-section clock ranges (07:00-14:30 only; no pre/post edge labels).
_WINDOW_RANGES = (
    (7 * 60, 9 * 60, "7-9am"), (9 * 60, 10 * 60, "9-10am"), (10 * 60, 11 * 60, "10-11am"),
    (11 * 60, 12 * 60, "11-12am"), (12 * 60, 13 * 60, "12-1pm"), (13 * 60, 14 * 60 + 30, "1-2:30pm"),
)


def window_for_lock(lock_time):
    """Fallback window label for a HH:MM[:SS] clock time, or None outside 07:00-14:30."""
    try:
        hh, mm = str(lock_time).split(":")[:2]
        minutes = int(hh) * 60 + int(mm)
    except (ValueError, TypeError):
        return None
    for lo, hi, label in _WINDOW_RANGES:
        if lo <= minutes < hi:
            return label
    return None


#: Unified status vocabulary (owner 2026-12-12): claim statuses are scored and
#: require a **Prediction:** line; observation statuses are unscored sector blocks.
CLAIM_STATUS_WORDS = ("PENDING", "CONFIRMED", "WRONG", "PARTIAL")
OBS_STATUS_WORDS = ("OBSERVATION", "NO ACTION", "POST-SESSION", "FILLS ONLY")
_STATUS_ICONS = {
    "PENDING": "\u23f3 PENDING",
    "OBSERVING": "\u23f3 PENDING",  # legacy claim status, retired (collided with OBSERVATION)
    "CONFIRMED": "\u2705 CONFIRMED",
    "WRONG": "\u274c WRONG",
    "PARTIAL": "\u26a0\ufe0f PARTIAL",
    "OBSERVATION": "\U0001f555 OBSERVATION",
    "NO ACTION": "\u23f8\ufe0f NO ACTION",
    "POST-SESSION": "\U0001f319 POST-SESSION",
    "FILLS ONLY": "\u26aa FILLS ONLY",
}


def _status_word(status):
    """Status word from a possibly-iconed token: leading icons stripped, uppercased."""
    text = str(status or "").strip()
    while text and not text[0].isalpha():
        text = text[1:].strip()
    return text.upper()


def _normalize_status(status):
    """Canonical icon+word for known statuses; unknown tokens pass through unchanged."""
    return _STATUS_ICONS.get(_status_word(status), str(status or "").strip())


#: Append-stub pattern (owner 2026-12-12, option (c)): bookkeeping blocks stamped when a
#: Grid-fill batch was appended to the hand report — N/A reads + count-only interpretation.
#: These are NOT observations: loader routes them to ctx.unclassified (DB unclassified_blocks),
#: never into ctx.observations/render. Substantive blocks never match (real user_read).
_APPEND_STUB_RE = re.compile(
    r"(\d+) new grid fills? appended to the Trades table \(([^)]+)\); session totals updated")


def _is_append_stub(obs):
    user_read = (obs.get("user_read") or "").strip().strip('"')
    locked = obs.get("locked_read") or ""
    return (user_read == "N/A" and locked.startswith("N/A")
            and bool(_APPEND_STUB_RE.search(obs.get("interpretation") or "")))


def _parse_observation(heading, content, start_token, end_token=None):
    """One 🕕 block -> observation dict (segment attaches trades; Source dropped)."""
    item = _parse_block(content, 0, "")
    obs = {"start_time": start_token}
    if end_token:
        obs["end_time"] = end_token
    window = (item.get("window") or "").strip()
    if window and window != "N/A":
        obs["window"] = window
    else:
        fallback = window_for_lock(start_token)
        if fallback:
            obs["window"] = fallback
    for key in ("user_read", "locked_read", "interpretation", "rationale",
                "key_levels", "scenario", "risk_plan", "rules_checked", "outcome", "kind"):
        if item.get(key):
            obs[key] = item[key]
    if item.get("prediction"):
        obs["prediction"] = _strip_quotes(item["prediction"])
    if item.get("status"):
        status, note = _split_status(item["status"])
        obs["status"] = _normalize_status(status)
        if note is not None:
            obs["status_note"] = note
    cm = re.search(r"\((\d+)\s+trades?\)", (item.get("time") or "") + " " + heading)
    if cm:
        obs["expected_count"] = int(cm.group(1))
    return obs


def _label_of(line: str):
    """Return (key, value) for a labeled line, or None. Accepts **bold** labels."""
    text = line[2:] if line.startswith("**") else line
    for label, key in _LABELS:
        if text.startswith(label):
            rest = text[len(label):]
            if rest.startswith("**"):
                rest = rest[2:]
            if rest == "" or rest[:1] in (" ", "\t"):
                return key, rest.strip()
            if label == "Prediction:" and rest.strip():
                return key, rest.strip()
    m = re.match(r"Prediction(?:\*\*)?(?:\s*\(.*?\))?(?:\*\*)?:\s", text)
    if m:
        return "prediction", text[m.end():].strip()
    return None


def _parse_block(lines, number, path):
    """Parse one prediction block's lines into a dict, or None (skipped).

    Returns (dict_or_None, held_message_or_None).
    """
    item = {}
    current_key = None
    for raw in lines:
        line = raw.rstrip("\n")
        if line.strip() == "":
            continue
        if line.strip() == "---":
            current_key = None
            continue
        if _ANY_HEADING.match(line):
            current_key = None
            continue
        pair = _label_of(line)
        if pair is not None:
            current_key = pair[0]
            item[current_key] = pair[1]
            continue
        # A pred-meta footer line.
        if _PRED_META.search(line):
            continue  # handled after the label loop
        if current_key is not None:
            item[current_key] = (item[current_key] + " " + line.strip()).strip()
    return item


def _footer_of(lines, number, path):
    """Extract and pass through the pred-meta footer, returning (dict, held_msg_or_None)."""
    for raw in lines:
        line = raw.rstrip("\n")
        if _PRED_META.search(line):
            first = line.find("{")
            last = line.rfind("}")
            if first == -1 or last == -1 or last < first:
                return None, {"fingerprint": "load:%s#%d" % (path, number),
                              "reason": "bad pred-meta"}
            try:
                data = json.loads(line[first : last + 1])
            except (ValueError, TypeError):
                return None, {"fingerprint": "load:%s#%d" % (path, number),
                              "reason": "bad pred-meta"}
            if not isinstance(data, dict):
                return None, {"fingerprint": "load:%s#%d" % (path, number),
                              "reason": "bad pred-meta"}
            passthrough = {}
            for key in _PASSTHROUGH:
                if key in data:
                    passthrough[key] = data[key]
            return passthrough, None
    return None, None


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    return value


def _split_status(status: str):
    """Split on the first ' — ' or ' → ' into (status, status_note_or_None)."""
    for sep in (" — ", " → "):
        idx = status.find(sep)
        if idx != -1:
            note = status[idx + len(sep):].strip()
            return status[:idx].strip(), (note if note else None)
    return status, None


def _load_file(path_str, held, notes, observations, unclassified, handoff):
    """Parse one markdown file; return the list of prediction dicts it yields."""
    path = Path(path_str)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        held.append({"fingerprint": "load:%s" % path_str, "reason": "missing file"})
        return []

    lines = text.split("\n")
    predictions = []

    # Split into blocks at every heading; each block is (heading_line, [content lines]).
    blocks = []  # list of (heading_line, content_lines)
    current = None
    for raw in lines:
        line = raw.rstrip("\n")
        if _ANY_HEADING.match(line):
            current = (line, [])
            blocks.append(current)
        elif current is not None:
            current[1].append(line)

    for heading, content in blocks:
        m = _PREDICTION_HEADING.match(heading)
        if not m:
            om = _OBSERVATION_HEADING.match(heading)
            lm = _OBSERVATION_HEADING_LOOSE.match(heading) if not om else None
            if om or lm:
                if om:
                    obs = _parse_observation(heading, content, om.group(1), om.group(2))
                else:
                    obs = _parse_observation(heading, content, lm.group(1) or lm.group(3), lm.group(2))
                word = _status_word(obs.get("status"))
                has_pred = bool(obs.get("prediction"))
                if has_pred and word in OBS_STATUS_WORDS:
                    held.append({"fingerprint": "load:%s#obs-%s" % (path_str, obs["start_time"]),
                                 "reason": "observation status with prediction"})
                elif not has_pred and word in CLAIM_STATUS_WORDS:
                    held.append({"fingerprint": "load:%s#obs-%s" % (path_str, obs["start_time"]),
                                 "reason": "claim status without prediction"})
                elif has_pred and not re.fullmatch(r"\d{2}:\d{2}(:\d{2})?", obs["start_time"]):
                    held.append({"fingerprint": "load:%s#obs-%s" % (path_str, obs["start_time"]),
                                 "reason": "prediction without lock time"})
                elif has_pred:
                    # Claim-bearing 🕕 block -> unified prediction dict (segment/wrap
                    # claim policy applies; end_time range is dropped on promotion).
                    pred = {"lock_time": obs["start_time"],
                            "status": obs.get("status") or "\u23f3 PENDING",
                            "prediction": obs["prediction"]}
                    if obs.get("window"):
                        pred["window"] = obs["window"]
                    if obs.get("status_note"):
                        pred["status_note"] = obs["status_note"]
                    rationale = obs.get("rationale") or obs.get("user_read")
                    if rationale:
                        pred["rationale"] = rationale
                    scenario = obs.get("scenario") or obs.get("interpretation")
                    if scenario:
                        pred["scenario"] = scenario
                    for key in ("key_levels", "outcome", "risk_plan", "rules_checked"):
                        if obs.get(key):
                            pred[key] = obs[key]
                    predictions.append(pred)
                else:
                    if "status" not in obs:
                        if obs["start_time"] == "POST-SESSION":
                            obs["status"] = "\U0001f319 POST-SESSION"
                        elif (obs["start_time"] == "N/A"
                                and obs.get("user_read", "N/A") == "N/A"
                                and obs.get("locked_read", "N/A") == "N/A"):
                            obs["status"] = "\u26aa FILLS ONLY"
                        else:
                            obs["status"] = "\U0001f555 OBSERVATION"
                    stub = _APPEND_STUB_RE.search(obs.get("interpretation") or "")
                    if obs.get("kind") == "handoff":
                        handoff.append(obs)
                    elif _is_append_stub(obs):
                        unclassified.append({
                            "fingerprint": "unclassified/%s/%s" % (obs["start_time"], stub.group(2)),
                            "heading": heading,
                            "content": obs.get("interpretation", ""),
                            "reason": "append-stub: %s new grid fills appended (%s); session totals updated"
                                      % (stub.group(1), stub.group(2)),
                            "payload": dict(obs, fills=int(stub.group(1)),
                                            fills_range=stub.group(2)),
                        })
                    else:
                        observations.append(obs)
            continue  # other headings (e.g. ## Trades) ignored
        number = int(m.group(1))
        lock_time = m.group(2)
        window = m.group(3)
        item = _parse_block(content, number, path_str)

        item["lock_time"] = lock_time
        if window is not None and window.strip():
            item["window"] = window.strip()
        else:
            fallback = window_for_lock(lock_time)
            if fallback:
                item["window"] = fallback

        # Required fields.
        missing = None
        for field in ("lock_time", "status", "prediction"):
            if field not in item or not item[field]:
                missing = field
                break
        if missing is not None:
            held.append({"fingerprint": "load:%s#%d" % (path_str, number),
                         "reason": "missing %s" % missing})
            continue

        # status / status_note split.
        status_raw = item["status"]
        status, note = _split_status(status_raw)
        item["status"] = _normalize_status(status)
        if _status_word(status) in OBS_STATUS_WORDS:
            held.append({"fingerprint": "load:%s#%d" % (path_str, number),
                         "reason": "observation status on prediction block"})
            continue
        if note is not None:
            item["status_note"] = note

        # prediction: strip one surrounding pair of double quotes.
        item["prediction"] = _strip_quotes(item["prediction"])

        # Footer passthrough.
        footer, held_msg = _footer_of(content, number, path_str)
        if held_msg is not None:
            held.append(held_msg)
        elif footer is not None:
            item.update(footer)

        for stray in ("time", "lock", "source", "user_read", "locked_read", "interpretation"):
            item.pop(stray, None)

        predictions.append(item)

    return predictions


def run(trades, ctx) -> list:
    """Source stage: load prediction fragments into ctx.predictions; trades pass through."""
    paths = list(getattr(ctx, "fragment_paths", []) or [])
    if not paths:
        return trades

    held = getattr(ctx, "held", None)
    if not isinstance(held, list):
        held = []
        setattr(ctx, "held", held)

    observations = getattr(ctx, "observations", None)
    if not isinstance(observations, list):
        observations = []
        setattr(ctx, "observations", observations)

    unclassified = getattr(ctx, "unclassified", None)
    if not isinstance(unclassified, list):
        unclassified = []
        setattr(ctx, "unclassified", unclassified)

    handoff = getattr(ctx, "handoff", None)
    if not isinstance(handoff, list):
        handoff = []
        setattr(ctx, "handoff", handoff)

    predictions = []
    for path_str in paths:
        predictions.extend(_load_file(path_str, held, getattr(ctx, "notes", None),
                                      observations, unclassified, handoff))

    ctx.predictions = predictions

    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)
    notes.append("LOAD predictions=%d sources=%d" % (len(predictions), len(paths)))

    return trades
