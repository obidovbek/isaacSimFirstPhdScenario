"""
Helpers to read joint positions/velocities from Isaac Sim robot and build sensor_msgs/JointState.

Used by sim_bridge_node. Zero ROS2 imports in the read path; message construction needs rclpy.
"""
from __future__ import annotations

from typing import Any, List, Optional, Tuple

import numpy as np

try:
    from sensor_msgs.msg import JointState
    from std_msgs.msg import Header
    from builtin_interfaces.msg import Time
    _ROS2_AVAILABLE = True
except ImportError:
    JointState = None
    Header = None
    Time = None
    _ROS2_AVAILABLE = False

try:
    from isaacsim.core.api.controllers import ArticulationController
    _ISAAC_SIM_AVAILABLE = True
except ImportError:
    ArticulationController = None
    _ISAAC_SIM_AVAILABLE = False

# UR3e standard joint names (UR convention)
UR3E_JOINT_NAMES = [
    "shoulder_pan_joint",
    "shoulder_lift_joint",
    "elbow_joint",
    "wrist_1_joint",
    "wrist_2_joint",
    "wrist_3_joint",
]


def get_joint_state_from_robot(robot_prim: Any) -> Tuple[List[str], List[float], List[float]]:
    """
    Read joint names, positions (rad), and velocities (rad/s) from robot prim.

    Returns (names, positions, velocities). Positions/velocities length 6 for UR3e.
    If read fails, returns (UR3E_JOINT_NAMES, zeros, zeros).
    """
    names = list(UR3E_JOINT_NAMES)
    positions = [0.0] * 6
    velocities = [0.0] * 6
    if robot_prim is None:
        return (names, positions, velocities)
    try:
        if _ISAAC_SIM_AVAILABLE and ArticulationController is not None:
            controller = ArticulationController(robot_prim)
            pos = controller.get_joint_positions()
            vel = controller.get_joint_velocities()
            if pos is not None:
                pos = np.asarray(pos, dtype=float)
                if pos.size >= 6:
                    positions = pos.flatten()[:6].tolist()
            if vel is not None:
                vel = np.asarray(vel, dtype=float)
                if vel.size >= 6:
                    velocities = vel.flatten()[:6].tolist()
        elif hasattr(robot_prim, "get_joint_positions"):
            pos = robot_prim.get_joint_positions()
            if pos is not None:
                positions = np.asarray(pos, dtype=float).flatten()[:6].tolist()
        if hasattr(robot_prim, "get_joint_velocities"):
            vel = robot_prim.get_joint_velocities()
            if vel is not None:
                velocities = np.asarray(vel, dtype=float).flatten()[:6].tolist()
    except Exception:
        pass
    return (names, positions, velocities)


def joint_state_to_ros_msg(
    names: List[str],
    positions: List[float],
    velocities: List[float],
    frame_id: str = "",
    stamp_sec: int = 0,
    stamp_nanosec: int = 0,
) -> Any:
    """Build sensor_msgs/JointState from names, positions, velocities. Returns None if ROS2 unavailable."""
    if not _ROS2_AVAILABLE or JointState is None:
        return None
    msg = JointState()
    msg.header = Header()
    msg.header.frame_id = frame_id
    msg.header.stamp = Time(sec=stamp_sec, nanosec=stamp_nanosec)
    msg.name = list(names)
    msg.position = list(positions)
    msg.velocity = list(velocities)
    msg.effort = []
    return msg
