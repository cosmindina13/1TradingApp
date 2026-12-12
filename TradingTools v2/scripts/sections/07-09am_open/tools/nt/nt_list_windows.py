"""Enumerate visible top-level windows. NT8 uses WPF+DirectComposition:
its chart window title does NOT contain 'NinjaTrader' - it reads 'Chart - NQ SEP26'.
Match on prefixes instead: chart / depth chart / superdom / workspace / ninjascript.
"""
import sys
import win32gui
import win32process

PREFIXES = ("chart", "depth chart", "superdom", "workspace", "ninjascript")
CONTAINS = ("ninjatrader",)


def describe(hwnd):
    title = win32gui.GetWindowText(hwnd)
    if not title.strip():
        return None
    try:
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    except Exception:
        return None
    width, height = right - left, bottom - top
    if width < 300 or height < 200:
        return None
    try:
        _tid, pid = win32process.GetWindowThreadProcessId(hwnd)
    except Exception:
        pid = 0
    return {
        "hwnd": hwnd,
        "pid": pid,
        "title": title,
        "rect": (left, top, width, height),
        "area": width * height,
        "nt_candidate": title.lower().startswith(PREFIXES)
        or any(c in title.lower() for c in CONTAINS),
    }


def main():
    found = []
    win32gui.EnumWindows(lambda h, r: r.append(describe(h)) or True, found)
    rows = [w for w in found if w]
    rows.sort(key=lambda w: w["area"], reverse=True)

    print(f"visible windows >= 300x200: {len(rows)}")
    nt = [w for w in rows if w["nt_candidate"]]
    for w in rows[:15]:
        flag = "  <== NT CANDIDATE" if w in nt else ""
        print(f"  hwnd={w['hwnd']:<10} pid={w['pid']:<7} {w['rect']} :: {w['title']}{flag}")

    print(f"\nNT candidates: {len(nt)}")
    for w in nt:
        print(f"  -> {w['title']}  hwnd={w['hwnd']}  rect={w['rect']}")
    return 0 if nt else 1


if __name__ == "__main__":
    sys.exit(main())