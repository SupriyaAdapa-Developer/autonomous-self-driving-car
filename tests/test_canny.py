"""Canny + ROI sanity tests."""
import numpy as np

from lane_detection.canny import (
    CannyConfig, adaptive_canny, apply_roi, trapezoid_roi_mask,
)


def test_adaptive_canny_returns_uint8_single_channel():
    img = np.full((100, 200, 3), 128, dtype=np.uint8)
    edges = adaptive_canny(img)
    assert edges.dtype == np.uint8
    assert edges.shape == (100, 200)


def test_canny_finds_edge_at_intensity_step():
    img = np.full((100, 200, 3), 50, dtype=np.uint8)
    img[:, 100:] = 200
    edges = adaptive_canny(img)
    # there should be edge pixels somewhere along x=100
    assert edges[:, 95:105].sum() > 0


def test_roi_mask_bottom_centre_is_inside():
    mask = trapezoid_roi_mask((360, 640))
    assert mask[340, 320] == 255
    # corners outside trapezoid
    assert mask[0, 0] == 0


def test_apply_roi_zeroes_outside_mask():
    edges = np.full((100, 100), 255, dtype=np.uint8)
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[40:60, 40:60] = 255
    out = apply_roi(edges, mask)
    assert out[10, 10] == 0
    assert out[50, 50] == 255


def test_clahe_does_not_crash_and_returns_valid_shape():
    """CLAHE-preprocessed Canny still returns the expected uint8 single-channel map."""
    img = np.zeros((120, 240, 3), dtype=np.uint8)
    # gradient that benefits from histogram equalisation
    for x in range(240):
        img[:, x] = (x % 80, x % 80, x % 80)
    img[40:80, 60:180] = 200
    edges = adaptive_canny(img, CannyConfig(use_clahe=True))
    assert edges.dtype == np.uint8
    assert edges.shape == (120, 240)
    assert edges.sum() > 0  # some edges detected


def test_canny_config_thresholds_are_sane():
    img = np.full((50, 50, 3), 128, dtype=np.uint8)
    cfg = CannyConfig(low_ratio=0.5, high_ratio=2.0)
    edges = adaptive_canny(img, cfg)
    assert edges.shape == (50, 50)
