"""Per-frame -> single-view aggregation: median across accepted frames,
after dropping values more than `mad_outlier_multiplier` x MAD from the
per-key median.
"""
import statistics


def aggregate_frames(frame_measurements: list[dict], mad_outlier_multiplier: float) -> tuple[dict, int]:
    """`frame_measurements` is one {key: float} dict per accepted frame, all
    sharing the same keys. Returns (aggregated, surviving_count) --
    `surviving_count` is the smallest number of frames that survived outlier
    removal across all keys (each key's outliers are independent), so
    callers can compare it against `min_valid_frames` to decide whether this
    view needs a retake.
    """
    keys = frame_measurements[0].keys()
    aggregated: dict = {}
    surviving_count = len(frame_measurements)

    for key in keys:
        values = [frame[key] for frame in frame_measurements]
        median = statistics.median(values)
        mad = statistics.median([abs(v - median) for v in values])

        if mad == 0:
            survivors = values
        else:
            survivors = [v for v in values if abs(v - median) <= mad_outlier_multiplier * mad]

        aggregated[key] = statistics.median(survivors) if survivors else median
        surviving_count = min(surviving_count, len(survivors))

    return aggregated, surviving_count
