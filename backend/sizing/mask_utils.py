"""Segmentation-mask cleanup and row-scanning helpers shared by scale.py,
geometry.py, and capture_state.py.
"""
import cv2
import numpy as np


def clean_mask(raw_mask: np.ndarray) -> np.ndarray:
    """Thresholds a float 0..1 segmentation mask at 0.5, morphologically
    closes then opens it (5x5 kernel, 2 iterations each) to remove holes and
    noise, then keeps only the largest connected component.

    Returns a uint8 mask (each pixel 0 or 255).
    """
    binary = (raw_mask > 0.5).astype(np.uint8) * 255
    kernel = np.ones((5, 5), np.uint8)
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel, iterations=2)

    num_labels, labels = cv2.connectedComponents(opened)
    if num_labels <= 1:
        return opened  # no foreground survived cleanup

    sizes = [int(np.sum(labels == i)) for i in range(1, num_labels)]
    largest_label = 1 + sizes.index(max(sizes))
    return np.where(labels == largest_label, 255, 0).astype(np.uint8)


def vertical_extent(mask: np.ndarray) -> tuple[int, int] | None:
    """Returns (top_row, bottom_row) of foreground pixels, or None if `mask`
    has no foreground at all.
    """
    rows = np.where(mask.any(axis=1))[0]
    if rows.size == 0:
        return None
    return int(rows[0]), int(rows[-1])


def row_run_through_x(mask: np.ndarray, row: int, center_x: int, row_band: int = 2) -> tuple[int, int] | None:
    """Averages `mask` over rows [row-row_band, row+row_band] into one
    majority-vote boolean row, then returns (left_x, right_x) of the
    contiguous foreground run containing `center_x`.

    Returns None if `row` is out of bounds, the band has no foreground, or
    `center_x` doesn't fall inside a foreground run.
    """
    h = mask.shape[0]
    r0, r1 = max(row - row_band, 0), min(row + row_band + 1, h)
    if r0 >= r1:
        return None

    row_mask = (mask[r0:r1] > 0).mean(axis=0) >= 0.5

    if not (0 <= center_x < row_mask.shape[0]) or not row_mask[center_x]:
        return None

    left = center_x
    while left > 0 and row_mask[left - 1]:
        left -= 1
    right = center_x
    while right < row_mask.shape[0] - 1 and row_mask[right + 1]:
        right += 1
    return left, right
