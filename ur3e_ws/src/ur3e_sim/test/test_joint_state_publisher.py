# test_joint_state_publisher.py — test joint state read and message building (mocked deps)
import sys
from unittest.mock import MagicMock, patch

for _m in ["sensor_msgs", "sensor_msgs.msg", "std_msgs.msg", "builtin_interfaces.msg", "isaacsim", "isaacsim.core", "isaacsim.core.api", "isaacsim.core.api.controllers"]:
    sys.modules[_m] = MagicMock()

from ur3e_sim.joint_state_publisher import (
    get_joint_state_from_robot,
    joint_state_to_ros_msg,
    UR3E_JOINT_NAMES,
)


def test_ur3e_joint_names_six():
    assert len(UR3E_JOINT_NAMES) == 6
    assert "shoulder_pan_joint" in UR3E_JOINT_NAMES


def test_get_joint_state_from_robot_none_returns_defaults():
    names, positions, velocities = get_joint_state_from_robot(None)
    assert names == UR3E_JOINT_NAMES
    assert positions == [0.0] * 6
    assert velocities == [0.0] * 6


def test_joint_state_to_ros_msg_returns_none_without_ros2():
    with patch("ur3e_sim.joint_state_publisher._ROS2_AVAILABLE", False):
        msg = joint_state_to_ros_msg(["j1"], [0.0], [0.0])
    assert msg is None


def test_joint_state_to_ros_msg_builds_with_ros2():
    with patch("ur3e_sim.joint_state_publisher._ROS2_AVAILABLE", True):
        msg = joint_state_to_ros_msg(
            UR3E_JOINT_NAMES,
            [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
            [0.01, 0.02, 0.03, 0.04, 0.05, 0.06],
            stamp_sec=1,
            stamp_nanosec=0,
        )
    assert msg is not None
    assert msg.name == UR3E_JOINT_NAMES
    assert msg.position == [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    assert msg.velocity == [0.01, 0.02, 0.03, 0.04, 0.05, 0.06]
