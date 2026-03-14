# test_camera_publisher.py — test image capture and message building (mocked deps)
import sys
from unittest.mock import MagicMock, patch

for _m in ["sensor_msgs", "sensor_msgs.msg", "std_msgs.msg", "builtin_interfaces.msg", "isaacsim", "isaacsim.sensors", "isaacsim.sensors.camera"]:
    sys.modules[_m] = MagicMock()

import numpy as np

from ur3e_sim.camera_publisher import get_rgb_from_camera, image_to_ros_msg


def test_get_rgb_from_camera_none_returns_none():
    assert get_rgb_from_camera(None) is None


def test_get_rgb_from_camera_mock_with_get_current_frame():
    mock_cam = MagicMock()
    mock_cam.get_current_frame.return_value = {"rgb": np.zeros((480, 640, 3), dtype=np.uint8)}
    mock_cam.get_resolution.return_value = (640, 480)
    rgb = get_rgb_from_camera(mock_cam)
    assert rgb is not None
    assert rgb.shape == (480, 640, 3)


def test_image_to_ros_msg_returns_none_when_ros2_unavailable():
    rgb = np.zeros((100, 100, 3), dtype=np.uint8)
    with patch("ur3e_sim.camera_publisher._ROS2_AVAILABLE", False):
        msg = image_to_ros_msg(rgb)
    assert msg is None


def test_image_to_ros_msg_builds_msg_when_ros2_available():
    rgb = np.zeros((60, 80, 3), dtype=np.uint8)
    rgb[0, 0, 0] = 255
    with patch("ur3e_sim.camera_publisher._ROS2_AVAILABLE", True):
        msg = image_to_ros_msg(rgb, frame_id="test", stamp_sec=1, stamp_nanosec=500)
    assert msg is not None
    assert msg.height == 60
    assert msg.width == 80
    assert msg.encoding == "rgb8"
    assert msg.step == 80 * 3
    assert len(msg.data) == 60 * 80 * 3
