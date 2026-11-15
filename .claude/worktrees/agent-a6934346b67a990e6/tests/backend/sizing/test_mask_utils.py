import numpy as np

from backend.sizing.mask_utils import clean_mask, row_run_through_x, vertical_extent


def test_clean_mask_keeps_largest_component_and_drops_noise():
    raw = np.zeros((200, 200), dtype=np.float32)
    raw[40:160, 60:140] = 1.0  # a big "body" blob, 120x80
    raw[5:8, 5:8] = 1.0  # a tiny isolated noise speck

    cleaned = clean_mask(raw)

    assert cleaned[6, 6] == 0  # noise speck removed
    assert cleaned[100, 100] == 255  # body blob kept
    assert np.sum(cleaned == 255) >= 120 * 80 * 0.9  # body blob mostly intact


def test_vertical_extent_matches_known_band():
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[50:150, :] = 255

    assert vertical_extent(mask) == (50, 149)


def test_vertical_extent_returns_none_for_empty_mask():
    mask = np.zeros((300, 200), dtype=np.uint8)

    assert vertical_extent(mask) is None


def test_row_run_through_x_returns_the_contiguous_run():
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[100:105, 40:160] = 255

    assert row_run_through_x(mask, row=102, center_x=100) == (40, 159)


def test_row_run_through_x_returns_none_when_center_outside_any_run():
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[100:105, 40:160] = 255

    assert row_run_through_x(mask, row=102, center_x=10) is None
