"""
ROS2 lifecycle node that publishes camera frames and robot joint state from Isaac Sim.

Topic: /ur3e/sim/camera/image (sensor_msgs/Image, BEST_EFFORT, VOLATILE, ≥30fps)
Topic: /ur3e/sim/joint_state (sensor_msgs/JointState, RELIABLE, TRANSIENT_LOCAL, 60Hz)

Designed to run in the same process as the simulation loop: after each world.step(),
the main script calls node.publish_after_step(camera_prim, robot_prim).
"""
from __future__ import annotations

import time
from typing import Any, Optional

try:
    import rclpy
    from rclpy.lifecycle import Node as LifecycleNode
    from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
    from sensor_msgs.msg import Image, JointState
    _RCLPY_AVAILABLE = True
except ImportError:
    rclpy = None
    LifecycleNode = None
    Image = None
    JointState = None
    _RCLPY_AVAILABLE = False

from ur3e_sim.camera_publisher import get_rgb_from_camera, image_to_ros_msg
from ur3e_sim.joint_state_publisher import get_joint_state_from_robot, joint_state_to_ros_msg

CAMERA_TOPIC = "/ur3e/sim/camera/image"
JOINT_STATE_TOPIC = "/ur3e/sim/joint_state"
# Publish joint state every step (60Hz); camera every 2 steps (30fps)
CAMERA_PUBLISH_EVERY_N_STEPS = 2


class SimBridgeNode:
    """
    ROS2 lifecycle-style bridge: publishes camera and joint state when active.

    Use configure() then activate(); then each simulation step call
    publish_after_step(camera_prim, robot_prim, step_index).
    Use deactivate() then destroy() to shut down.
    """

    def __init__(self, node: Optional[Any] = None):
        """
        Args:
            node: Optional rclpy lifecycle node or plain node. If None, no ROS2 publishing (no-op mode).
        """
        self._node = node
        self._camera_pub = None
        self._joint_state_pub = None
        self._active = False
        self._step_index = 0

    def configure(self) -> bool:
        """Create publishers. Returns True if configured (or no-op when rclpy unavailable)."""
        if not _RCLPY_AVAILABLE or self._node is None:
            return True
        try:
            # Camera: BEST_EFFORT, VOLATILE
            qos_camera = QoSProfile(
                depth=2,
                reliability=ReliabilityPolicy.BEST_EFFORT,
                durability=DurabilityPolicy.VOLATILE,
                history=HistoryPolicy.KEEP_LAST,
            )
            self._camera_pub = self._node.create_publisher(Image, CAMERA_TOPIC, qos_camera)
            # Joint state: RELIABLE, TRANSIENT_LOCAL
            qos_js = QoSProfile(
                depth=2,
                reliability=ReliabilityPolicy.RELIABLE,
                durability=DurabilityPolicy.TRANSIENT_LOCAL,
                history=HistoryPolicy.KEEP_LAST,
            )
            self._joint_state_pub = self._node.create_publisher(JointState, JOINT_STATE_TOPIC, qos_js)
            self._log("info", "Publishers created: " + CAMERA_TOPIC + ", " + JOINT_STATE_TOPIC)
            return True
        except Exception as e:
            self._log("error", f"Configure failed: {e}")
            return False

    def activate(self) -> None:
        """Start publishing (publish_after_step will actually send)."""
        self._active = True
        self._step_index = 0
        self._log("info", "Bridge active")

    def deactivate(self) -> None:
        """Stop publishing."""
        self._active = False
        self._log("info", "Bridge inactive")

    def publish_after_step(
        self,
        camera_prim: Optional[Any],
        robot_prim: Optional[Any],
        step_index: Optional[int] = None,
    ) -> None:
        """
        Call after each world.step(). Publishes joint state at 60Hz and camera at ~30fps.
        """
        if not self._active or self._node is None:
            return
        if step_index is not None:
            self._step_index = step_index
        stamp_sec = int(time.time())
        stamp_nanosec = int((time.time() % 1) * 1e9)

        # Joint state every step (60Hz)
        names, positions, velocities = get_joint_state_from_robot(robot_prim)
        js_msg = joint_state_to_ros_msg(names, positions, velocities, stamp_sec=stamp_sec, stamp_nanosec=stamp_nanosec)
        if js_msg is not None and self._joint_state_pub is not None:
            self._joint_state_pub.publish(js_msg)

        # Camera every N steps (~30fps)
        if self._step_index % CAMERA_PUBLISH_EVERY_N_STEPS == 0:
            rgb = get_rgb_from_camera(camera_prim)
            img_msg = image_to_ros_msg(rgb, stamp_sec=stamp_sec, stamp_nanosec=stamp_nanosec) if rgb is not None else None
            if img_msg is not None and self._camera_pub is not None:
                self._camera_pub.publish(img_msg)

        self._step_index += 1

    def _log(self, level: str, msg: str) -> None:
        prefix = "[SIM_BRIDGE] "
        if self._node is not None and hasattr(self._node, "get_logger"):
            log = self._node.get_logger()
            if level == "info":
                log.info(prefix + msg)
            elif level == "error":
                log.error(prefix + msg)
            else:
                log.info(prefix + msg)
        else:
            print(prefix + msg)


def create_sim_bridge_lifecycle_node(node_name: str = "sim_bridge_node") -> Optional[Any]:
    """
    Create an rclpy lifecycle node instance for use with SimBridgeNode.

    Returns node instance or None if rclpy/sensor_msgs unavailable.
    """
    if not _RCLPY_AVAILABLE or LifecycleNode is None:
        return None
    try:
        return LifecycleNode(node_name)
    except Exception:
        return None
