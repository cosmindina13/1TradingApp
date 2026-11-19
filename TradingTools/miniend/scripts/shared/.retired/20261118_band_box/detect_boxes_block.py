# ---------------------------------------------------------------------------
# BOX / flag: drop -> shelf -> recover
# ---------------------------------------------------------------------------
def detect_boxes(rows: Sequence[Sequence[Any]], cfg: BoxConfig) -> list[dict[str, Any]]:
    """Detect drop -> horizontal shelf -> recover structures.

    The shelf is a BAND, not a run of individually-flat bars: price must stay
    within `box_band_pt` points including wicks. The box terminates at the first
    bar that breaks the band, not at the bar cap. Without a recovery back out of
    the band this is continued selling, not a box.
    """
    boxes: list[dict[str, Any]] = []
    n = len(rows)
    i = 0
    while i < n:
        drop_net = 0.0
        drop_start = i
        drop_end: int | None = None
        prev_close = rows[i][1]
        for s in range(i, min(i + cfg.max_drop_bars, n)):
            drop_net += (rows[s][4] - prev_close) / TICK
            prev_close = rows[s][4]
            if drop_net <= cfg.drop_ticks:
                drop_end = s
                break
        if drop_end is None:
            i += 1
            continue

        band_min = min(rows[t][3] for t in range(drop_start, drop_end + 1))
        band_max = max(rows[t][2] for t in range(drop_start, drop_end + 1))

        j = drop_end + 1
        body: list[tuple[Any, float, float, float]] = []
        broke_at = None
        while j < n and (j - (drop_end + 1)) < cfg.max_body_bars:
            hi, lo = rows[j][2], rows[j][3]
            new_min, new_max = min(band_min, lo), max(band_max, hi)
            if (new_max - new_min) > cfg.box_band_pt:
                broke_at = j          # band broken -> box ends here, not at the cap
                break
            band_min, band_max = new_min, new_max
            body.append((rows[j][0], rows[j][2], rows[j][3], rows[j][4]))
            j += 1

        if len(body) < cfg.chop_min_bars:
            i = drop_end + 1
            continue

        k = j
        recover_net = 0.0
        while k < n and (k - j) < cfg.recover_window:
            recover_net += (rows[k][4] - rows[k][1]) / TICK
            if recover_net > cfg.recover_ticks:
                break
            k += 1

        if recover_net > cfg.recover_ticks and k < n:
            boxes.append({
                "drop_start_utc": rows[drop_start][0].strftime("%H:%M"),
                "drop_end_utc": rows[drop_end][0].strftime("%H:%M"),
                "body_start_utc": rows[drop_end + 1][0].strftime("%H:%M"),
                "body_end_utc": rows[j - 1][0].strftime("%H:%M"),
                "recover_utc": rows[k][0].strftime("%H:%M"),
                "drop_ticks": round(drop_net, 1),
                "body_bars": len(body),
                "box_height_pt": round(band_max - band_min, 1),
                "recover_ticks": round(recover_net, 1),
                "band_broken_at_utc": rows[broke_at][0].strftime("%H:%M") if broke_at is not None else None,
                "total_bars": j - drop_start,
                "box_floor": round(band_min, 2),
                "box_top": round(band_max, 2),
            })
            i = max(k, drop_end + 1)
        else:
            i = drop_end + 1
    return boxes
