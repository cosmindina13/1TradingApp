// Removing a line: detach every instance from its chart, drop it from the registry,
// then refresh the picker and the saved state.
//
// Each instance is torn down defensively - a line may already be detached if its pane
// was removed first, and that is not an error worth surfacing.
export function initLines(CTX) {
  const { lines, lineById, rebuildLineSelect, scheduleState } = CTX;

function removeLine(rec) {
  const i = lines.indexOf(rec);
  if (i >= 0) lines.splice(i, 1);
  lineById.delete(rec.id);
  for (const inst of rec.instances) {
    try {
      inst.line.timeChanged().destroy();
      inst.chart.__close.detachPrimitive(inst.line);
    } catch (e) { /* already detached */ }
  }
  rec.instances = [];
  rebuildLineSelect();
  scheduleState();
}

  return { removeLine };
}
