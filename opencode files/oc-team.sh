#!/usr/bin/env bash
# oc-team.sh - dispatch the opencode supervisor, always on the LIVE free roster.
#
# VERSION A (auto): this wrapper syncs the free-model roster first, then dispatches.
# VERSION B (manual): `python "opencode files/sync_free_agents.py" --check` on a schedule,
#   and this wrapper's sync step simply finds nothing to do.
#
# USAGE
#   bash "opencode files/oc-team.sh" "<task brief>"
#   OC_MODEL=opencode/pulse-alpha-free bash "opencode files/oc-team.sh" "<task brief>"
#   OC_AGENT=traderwork OC_MODEL=opencode/mimo-v2.6-flash-free bash "opencode files/oc-team.sh" "<task>"
#
# MODEL SELECTION IS OPEN BY DESIGN: the supervisor/traderwork/dex agents carry no pinned model,
# so OC_MODEL (default: the top-level `model` in opencode.json) picks the model for the primary
# and every unpinned worker, per dispatch. Specialist workers (glm, crouton, pulse, mimo, beam,
# flint, nemotron-*) keep their own pins so one run can mix models on purpose.
set -uo pipefail

unset PWD
cd "$(dirname "$0")/.." || exit 3
ROOT="$(pwd)"
# Windows-native path for opencode workers: native Win32 binaries (cpython.exe,
# git.exe) spawned by workers cannot open MSYS paths like /e/...; they need
# E:/... form. $ROOT is already Unix-style from pwd; $WINROOT is the same path
# in E:/... form for native tools.
WINROOT="$(cd "$(dirname "$0")/.." && pwd -W)"
export ROOT WINROOT

OC="${HOME}/.opencode/bin/opencode.exe"
AGENT="${OC_AGENT:-supervisor}"
TASK="${1:-}"
if [ -z "$TASK" ]; then echo "usage: oc-team.sh \"<task brief>\"" >&2; exit 64; fi

echo "[oc-team] syncing free-model roster..."
if ! python "opencode files/sync_free_agents.py"; then
  echo "[oc-team] WARN: sync failed (exit $?) - dispatching on the EXISTING config" >&2
fi

ARGS=(run --auto --agent "$AGENT")
if [ -n "${OC_MODEL:-}" ]; then
  ARGS+=(--model "$OC_MODEL")
  echo "[oc-team] model pinned by OC_MODEL: $OC_MODEL"
else
  echo "[oc-team] model: inherited from opencode.json top-level"
fi
[ -n "${OC_CONTINUE:-}" ] && ARGS+=(--continue)

RUNS=".opencode/team/runs"
TMPOC="$(mktemp -d)" || exit 3
trap 'rm -rf "$TMPOC"' EXIT
BEFORE="$TMPOC/before"; AFTER="$TMPOC/after"; NEW="$TMPOC/new"; ROW="$TMPOC/row"

mkdir -p "$RUNS" 2>/dev/null
ls -1 "$RUNS" 2>/dev/null | sort > "$BEFORE"

echo "[oc-team] dispatching agent=$AGENT"
"$OC" "${ARGS[@]}" "$TASK"
RC=$?

# Retro after the fact: a failure here WARNS and never touches $RC.
retro_fail() { echo "[oc-team] WARN: retro failed ($1) - dispatch result preserved" >&2; }

if ! ls -1 "$RUNS" 2>/dev/null | sort > "$AFTER"; then
  retro_fail "run-dir snapshot"
elif ! comm -13 "$BEFORE" "$AFTER" > "$NEW"; then
  retro_fail "run-dir diff"
else
  if [ "$(grep -c . "$NEW" 2>/dev/null || true)" = "1" ]; then
    TASKID="$(head -n 1 "$NEW")"
  else
    TASKID="retro-$(date -u +%Y%m%d-%H%M%S)"
  fi
  RETRO="$RUNS/$TASKID/retro.md"
  if ! mkdir -p "$RUNS/$TASKID"; then
    retro_fail "mkdir $RUNS/$TASKID"
  elif ! python "opencode files/oc_retro.py" --latest --index-row --out "$RETRO" > "$ROW"; then
    retro_fail "oc_retro.py"
  elif [ ! -s "$ROW" ]; then
    retro_fail "empty index row"
  elif [ ! -f "opencode files/RETRO_INDEX.md" ]; then
    echo "[oc-team] WARN: RETRO_INDEX.md missing - row not indexed" >&2
  elif ! cat "$ROW" >> "opencode files/RETRO_INDEX.md"; then
    retro_fail "index append"
  fi
fi
exit "$RC"