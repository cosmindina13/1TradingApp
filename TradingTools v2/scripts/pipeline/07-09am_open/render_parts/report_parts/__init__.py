"""Report parts for 07-09am_large_event_french_market_v4.md

SPLIT 2026-10-02. The renderer was 1,016 lines with sections emitted from
wherever they happened to sit in the source, so reordering meant editing line
ranges by hand. Three attempts at that each destroyed verified content - once
570 lines and six whole sections.

Each part now owns ONE report section and nothing else. Order lives in
ORDER below, so reordering is a list edit that cannot reach any other section.

    common.py       owns the NUMBERS
    *_*.py          own the WORDING and layout only
"""