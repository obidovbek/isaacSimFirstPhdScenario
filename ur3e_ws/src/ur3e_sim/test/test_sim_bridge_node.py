# test_sim_bridge_node.py — mock rclpy and isaacsim so tests run without ROS2/Isaac Sim
import sys
from unittest.mock import MagicMock, patch

# Mock ROS2 and sensor_msgs so we can import sim_bridge_node and helpers
for _mod in [
    "rclpy",
    "rclpy.lifecycle",
    "rclpy.qos",
    "sensor_msgs",
    "sensor_msgs.msg",
    "std_msgs",
    "std_msgs.msg",
    "builtin_interfaces",
    "builtin_interfaces.msg",
]:
    sys.modules[_mod] = MagicMock()

# Mock sensor_msgs.msg Image and JointState as classes
sys.modules["sensor_msgs.msg"].Image = MagicMock
sys.modules["sensor_msgs.msg"].JointState = MagicMock
sys.modules["std_msgs.msg"].Header = MagicMock
sys.modules["builtin_interfaces.msg"].Time = MagicMock

# Mock isaacsim for camera_publisher and joint_state_publisher
for _mod in [
    "isaacsim",
    "isaacsim.core",
    "isaacsim.core.api",
    "isaacsim.core.api.controllers",
    "isaacsim.sensors",
    "isaacsim.sensors.camera",
]:
    sys.modules[_mod] = MagicMock()

import pytest

from ur3e_sim.sim_bridge_node import (
    SimBridgeNode,
    CAMERA_TOPIC,
    JOINT_STATE_TOPIC,
    create_sim_bridge_lifecycle_node,
)


def test_camera_and_joint_state_topic_names():
    assert CAMERA_TOPIC == "/ur3e/sim/camera/image"
    assert JOINT_STATE_TOPIC == "/ur3e/sim/joint_state"


def test_sim_bridge_node_no_node_is_no_op():
    bridge = SimBridgeNode(node=None)
    assert bridge.configure() is True
    bridge.activate()
    bridge.publish_after_step(None, None)
    bridge.deactivate()
    # No exceptions; with node=None, publish is no-op


def test_sim_bridge_node_configure_creates_publishers_with_correct_topics():
    mock_node = MagicMock()
    bridge = SimBridgeNode(node=mock_node)
    # Simulate rclpy available (we mocked it)
    with patch("ur3e_sim.sim_bridge_node._RCLPY_AVAILABLE", True):
        result = bridge.configure()
    assert result is True
    assert mock_node.create_publisher.call_count == 2
    calls = mock_node.create_publisher.call_args_list
    topics = [c[0][1] for c in calls]
    assert CAMERA_TOPIC in topics
    assert JOINT_STATE_TOPIC in topics


def test_sim_bridge_node_activate_deactivate():
    bridge = SimBridgeNode(node=None)
    bridge.activate()
    bridge.deactivate()
    assert bridge._active is False


def test_create_sim_bridge_lifecycle_node_returns_none_without_rclpy():
    with patch("ur3e_sim.sim_bridge_node._RCLPY_AVAILABLE", False):
        node = create_sim_bridge_lifecycle_node()
    assert node is None
