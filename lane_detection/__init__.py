"""Lane detection: Canny + ROI + Hough averaging."""
from .canny import CannyConfig, adaptive_canny, apply_roi, trapezoid_roi_mask
from .hough import HoughConfig, Lane, average_lanes, detect_segments
from .lane_pipeline import FrameResult, LanePipeline
from .visualizer import draw_hud, draw_lane

__version__ = "2.1.0"
__all__ = [
    "CannyConfig", "adaptive_canny", "apply_roi", "trapezoid_roi_mask",
    "HoughConfig", "Lane", "average_lanes", "detect_segments",
    "FrameResult", "LanePipeline",
    "draw_hud", "draw_lane",
]
