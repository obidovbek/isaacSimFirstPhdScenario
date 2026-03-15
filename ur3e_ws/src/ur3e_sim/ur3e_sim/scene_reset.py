"""
Scene reset for the UR3e assembly cell — robot home, avatar start, workpiece/fixture.

Zero ROS2 imports. Used between assembly cycles for batch experiments.
Runs inside Isaac Sim's embedded Python when called from run_ur3e_scene.py.

Manual position reset only (no world.reset() by default) to meet 500ms budget (AC #4).
Use world.reset() only when explicitly requested or when physics is corrupted.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional

import numpy as np

# Try/except block — allows import outside Isaac Sim (enables unit testing with mocks)
try:
    from isaacsim.core.api.controllers import ArticulationController
    _ISAAC_SIM_AVAILABLE = True
except ImportError:
    ArticulationController = None  # type: ignore[misc, assignment]
    _ISAAC_SIM_AVAILABLE = False

if TYPE_CHECKING:
    pass  # for builder, world type hints without importing isaacsim at runtime when unavailable

# UR3e has 6 revolute joints.
# Default matches SceneConfig.robot_home_joint_positions — classic "elbow-up ready" pose.
# All-zeros leaves the arm collapsed; this keeps batch cycles visually consistent.
DEFAULT_ROBOT_HOME_POSITION: List[float] = [0.0, -1.0, 1.4, -1.97, -1.5708, 0.0]

# Default avatar hand start position (matches SceneConfig.avatar_position — hand above PCB).
DEFAULT_AVATAR_POSITION: List[float] = [0.60, 0.0, 0.90]


class SceneReset:
    """
    Resets the assembly cell scene between cycles: robot to home, avatar to start,
    and optionally workpiece/fixture to initial config.

    Does NOT call world.reset() by default — manual position reset only (faster, <500ms).
    """

    def reset(
        self,
        world: Any,
        builder: Any,
        avatar_controller: Optional[Any] = None,
        task_config: Optional[Any] = None,
        robot_home_position: Optional[List[float]] = None,
        use_world_reset: bool = False,
    ) -> None:
        """
        Reset robot, avatar, and any workpiece/fixture to initial state.

        Args:
            world: Isaac Sim World (used only if use_world_reset=True).
            builder: SceneBuilder instance; must have been build(world) already.
            avatar_controller: Optional AvatarController; if provided, reset() is
                called and start position is taken from get_position(0, 0).
            task_config: Optional TaskConfig for workpiece/fixture initial pose (MVP: no-op).
            robot_home_position: Optional 6-element list (radians). Default: all zeros.
            use_world_reset: If True, call world.reset() to reinit physics (slower).
        """
        if robot_home_position is None:
            robot_home_position = list(DEFAULT_ROBOT_HOME_POSITION)

        if use_world_reset:
            world.reset()
            return

        # 1. Avatar controller state reset (clear interactive override)
        if avatar_controller is not None:
            avatar_controller.reset()

        # 2. Robot to home position
        robot = builder.get_component("robot") if builder else None
        if robot is not None:
            self._reset_robot(robot, robot_home_position)

        # 3. Avatar prim to start position
        avatar = builder.get_component("avatar") if builder else None
        if avatar is not None:
            if avatar_controller is not None:
                start_pos = avatar_controller.get_position(0, 0)
                if hasattr(start_pos, "tolist"):
                    start_pos = start_pos.tolist()
                else:
                    start_pos = list(start_pos)
            else:
                start_pos = list(DEFAULT_AVATAR_POSITION)
            self._reset_avatar(avatar, start_pos)

        # 4. Workpiece/fixture (MVP: no such components; no-op)
        for name in ("workpiece", "fixture"):
            comp = builder.get_component(name) if builder else None
            if comp is not None and task_config is not None:
                self._reset_workpiece_or_fixture(comp, task_config, name)

    def _reset_robot(self, robot: Any, home_position: List[float]) -> None:
        """Drive robot joints to home position (radians)."""
        if not _ISAAC_SIM_AVAILABLE or ArticulationController is None:
            return
        try:
            controller = ArticulationController(robot)
            positions = np.array(home_position, dtype=float)
            controller.set_joint_positions(positions)
        except Exception as exc:
            # Fallback: some 5.x APIs expose set_joint_positions on the articulation
            if hasattr(robot, "set_joint_positions"):
                robot.set_joint_positions(np.array(home_position, dtype=float))
            else:
                raise RuntimeError(
                    f"[SceneReset] Failed to set robot home position: {exc}"
                ) from exc

    def _reset_avatar(self, avatar: Any, position: List[float]) -> None:
        """Set avatar prim world position to start."""
        pos_array = np.array(position, dtype=float)
        if not hasattr(avatar, "set_world_pose"):
            raise RuntimeError("[SceneReset] Avatar prim has no set_world_pose (SingleXFormPrim expected)")
        avatar.set_world_pose(position=pos_array)

    def _reset_workpiece_or_fixture(self, comp: Any, task_config: Any, name: str) -> None:
        """Reset workpiece or fixture prim to task_config initial pose (MVP: no-op)."""
        if not hasattr(task_config, "fixture_position"):
            return
        pos = getattr(task_config, "fixture_position", None)
        if pos is None or not hasattr(comp, "set_world_pose"):
            return
        try:
            comp.set_world_pose(position=np.array(pos, dtype=float))
        except Exception:
            pass
