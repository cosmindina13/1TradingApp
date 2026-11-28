// Line-id allocation. A single mutable counter shared by createLine (which allocates)
// and clearAll (which resets so a reload is byte-reproducible).
//
// It lives in its own module because a bare `let` cannot cross a module boundary: a
// destructured copy would freeze, so the counter must be OWNED here and reached only
// through these functions.
export function makeLineIds() {
  let seq = 0;
  return {
    //: Allocate the next id. 'L1', 'L2', ...
    next: () => 'L' + (++seq),
    //: Free the id space so a reload produces the same ids as the original load.
    reset: () => { seq = 0; },
    //: How many ids have been handed out since the last reset (read-only).
    count: () => seq,
  };
}
