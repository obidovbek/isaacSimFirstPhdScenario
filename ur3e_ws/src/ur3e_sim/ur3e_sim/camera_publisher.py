"""
Helpers to capture RGB from Isaac Sim Camera prim and build sensor_msgs/Image.

Used by sim_bridge_node. Zero ROS2 imports in the capture path so capture logic
can be tested without rclpy. ROS message construction requires rclpy when publishing.
"""
from __future__ import annotations

from typing import Any, Optional, Tuple

import numpy as np

# Optional: build Image msg when rclpy available (used by sim_bridge_node)
try:
    from sensor_msgs.msg import Image
    from std_msgs.msg import Header
    from builtin_interfaces.msg import Time
    _ROS2_AVAILABLE = True
except ImportError:
    Image = None
    Header = None
    Time = None
    _ROS2_AVAILABLE = False

# Isaac Sim Camera: get_rgb() or get_current_frame()['rgb']
try:
    from isaacsim.sensors.camera import Camera as _Camera
    _ISAAC_SIM_AVAILABLE = True
except ImportError:
    _Camera = None
    _ISAAC_SIM_AVAILABLE = False


def get_rgb_from_camera(camera_prim: Any) -> Optional[np.ndarray]:
    """
    Get current RGB image from Isaac Sim Camera prim.

    Returns (height, width, 3) uint8 array in row-major order, or None if unavailable.
    """
    if camera_prim is None:
        return None
    try:
        if _ISAAC_SIM_AVAILABLE and hasattr(camera_prim, "get_current_frame"):
            frame = camera_prim.get_current_frame(clone=True)
            if isinstance(frame, dict) and "rgb" in frame:
                rgb = frame["rgb"]
                if hasattr(rgb, "numpy"):
                    rgb = rgb.numpy()
                rgb = np.asarray(rgb, dtype=np.uint8)
                if rgb.ndim == 2:
                    return None  # unexpected
                if rgb.ndim == 3:
                    return rgb  # (H, W, 3)
                if rgb.ndim == 1 or (rgb.ndim == 2 and rgb.shape[1] == 3):
                    # Flattened (H*W, 3) — need height/width from camera
                    if hasattr(camera_prim, "get_resolution"):
                        res = camera_prim.get_resolution()
                        h, w = res[1], res[0]
                    else:
                        return None
                    return rgb.reshape((h, w, 3))
                return None
        if hasattr(camera_prim, "get_rgb"):
            rgb = camera_prim.get_rgb(device="cpu")
            if hasattr(rgb, "numpy"):
                rgb = rgb.numpy()
            rgb = np.asarray(rgb, dtype=np.uint8)
            if rgb.ndim == 3:
                return rgb
            if rgb.ndim == 2 and rgb.shape[1] == 3:
                if hasattr(camera_prim, "get_resolution"):
                    res = camera_prim.get_resolution()
                    h, w = res[1], res[0]
                    return rgb.reshape((h, w, 3))
            return None
    except Exception:
        pass
    return None


def image_to_ros_msg(
    rgb: np.ndarray,
    frame_id: str = "camera_optical_frame",
    stamp_sec: int = 0,
    stamp_nanosec: int = 0,
) -> Any:
    """
    Build sensor_msgs/Image from RGB numpy array (H, W, 3) uint8.

    Requires rclpy (sensor_msgs). Returns None if ROS2 not available.
    """
    if not _ROS2_AVAILABLE or Image is None or rgb is None:
        return None
    rgb = np.asarray(rgb, dtype=np.uint8)
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        return None
    height, width = rgb.shape[0], rgb.shape[1]
    msg = Image()
    msg.header = Header()
    msg.header.frame_id = frame_id
    msg.header.stamp = Time(sec=stamp_sec, nanosec=stamp_nanosec)
    msg.height = height
    msg.width = width
    msg.encoding = "rgb8"
    msg.is_bigendian = 0
    msg.step = width * 3
    msg.data = rgb.tobytes()
    return msg
