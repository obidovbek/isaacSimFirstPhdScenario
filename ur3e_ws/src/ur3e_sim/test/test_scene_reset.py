# test_scene_reset.py — mock isaacsim before any ur3e_sim imports
import sys
from unittest.mock import MagicMock, patch

for _mod in [
    "isaacsim",
    "isaacsim.core",
    "isaacsim.core.api",
    "isaacsim.core.api.controllers",
    "isaacsim.core.api.objects",
    "isaacsim.core.prims",
    "isaacsim.core.utils",
    "isaacsim.core.utils.stage",
    "isaacsim.storage",
    "isaacsim.storage.native",
    "isaacsim.sensors",
    "isaacsim.sensors.camera",
    "omni",
    "omni.usd",
    "pxr",
]:
    sys.modules[_mod] = MagicMock()

import numpy as np
import pytest

from ur3e_sim.scene_reset import (
    SceneReset,
    DEFAULT_ROBOT_HOME_POSITION,
    DEFAULT_AVATAR_POSITION,
)


def test_default_robot_home_position_is_six_joints():
    # Home pose is the elbow-up "ready" configuration, not all-zeros.
    assert len(DEFAULT_ROBOT_HOME_POSITION) == 6
    # Shoulder lift and wrist joints are non-zero for a realistic ready pose.
    assert any(x != 0.0 for x in DEFAULT_ROBOT_HOME_POSITION)


def test_default_avatar_position_matches_scene_config():
    # Hand starts above the PCB on the workbench, not at floor level.
    assert DEFAULT_AVATAR_POSITION[2] > 0.5   # z > 0.5 m (above table surface)


def test_reset_calls_avatar_controller_reset_when_provided():
    world = MagicMock()
    robot_mock = MagicMock()
    avatar_mock = MagicMock()
    builder = MagicMock()
    builder.get_component.side_effect = lambda n: {
        "robot": robot_mock,
        "avatar": avatar_mock,
    }.get(n)

    avatar_controller = MagicMock()
    avatar_controller.get_position.return_value = np.array([0.8, 0.0, 0.5])

    controller_mock = MagicMock()
    with patch("ur3e_sim.scene_reset.ArticulationController", return_value=controller_mock):
        with patch("ur3e_sim.scene_reset._ISAAC_SIM_AVAILABLE", True):
            resetter = SceneReset()
            resetter.reset(world, builder, avatar_controller=avatar_controller)

    avatar_controller.reset.assert_called_once()


def test_reset_sets_robot_joint_positions_to_home():
    world = MagicMock()
    robot_mock = MagicMock()
    avatar_mock = MagicMock()
    builder = MagicMock()
    builder.get_component.side_effect = lambda n: {
        "robot": robot_mock,
        "avatar": avatar_mock,
    }.get(n)

    # ArticulationController is mocked at import; robot gets wrapper that has set_joint_positions
    controller_mock = MagicMock()
    with patch("ur3e_sim.scene_reset.ArticulationController", return_value=controller_mock):
        with patch("ur3e_sim.scene_reset._ISAAC_SIM_AVAILABLE", True):
            resetter = SceneReset()
            resetter.reset(world, builder)

    controller_mock.set_joint_positions.assert_called_once()
    call_pos = controller_mock.set_joint_positions.call_args[0][0]
    np.testing.assert_array_almost_equal(call_pos, np.array(DEFAULT_ROBOT_HOME_POSITION))


def test_reset_sets_avatar_position_from_controller_when_provided():
    world = MagicMock()
    robot_mock = MagicMock()
    avatar_mock = MagicMock()
    builder = MagicMock()
    builder.get_component.side_effect = lambda n: {
        "robot": robot_mock,
        "avatar": avatar_mock,
    }.get(n)

    avatar_controller = MagicMock()
    start_pos = np.array([0.8, 0.0, 0.5])
    avatar_controller.get_position.return_value = start_pos

    controller_mock = MagicMock()
    with patch("ur3e_sim.scene_reset.ArticulationController", return_value=controller_mock):
        with patch("ur3e_sim.scene_reset._ISAAC_SIM_AVAILABLE", True):
            resetter = SceneReset()
            resetter.reset(world, builder, avatar_controller=avatar_controller)

    avatar_controller.get_position.assert_called_once_with(0, 0)
    avatar_mock.set_world_pose.assert_called_once()
    call_kw = avatar_mock.set_world_pose.call_args[1]
    np.testing.assert_array_almost_equal(call_kw["position"], start_pos)


def test_reset_sets_avatar_position_to_default_when_no_controller():
    world = MagicMock()
    robot_mock = MagicMock()
    avatar_mock = MagicMock()
    builder = MagicMock()
    builder.get_component.side_effect = lambda n: {
        "robot": robot_mock,
        "avatar": avatar_mock,
    }.get(n)

    controller_mock = MagicMock()
    with patch("ur3e_sim.scene_reset.ArticulationController", return_value=controller_mock):
        with patch("ur3e_sim.scene_reset._ISAAC_SIM_AVAILABLE", True):
            resetter = SceneReset()
            resetter.reset(world, builder)

    avatar_mock.set_world_pose.assert_called_once()
    np.testing.assert_array_almost_equal(
        avatar_mock.set_world_pose.call_args[1]["position"],
        np.array(DEFAULT_AVATAR_POSITION),
    )


def test_reset_no_op_when_workpiece_and_fixture_not_present():
    world = MagicMock()
    robot_mock = MagicMock()
    avatar_mock = MagicMock()
    builder = MagicMock()
    builder.get_component.side_effect = lambda n: {
        "robot": robot_mock,
        "avatar": avatar_mock,
    }.get(n)

    controller_mock = MagicMock()
    with patch("ur3e_sim.scene_reset.ArticulationController", return_value=controller_mock):
        with patch("ur3e_sim.scene_reset._ISAAC_SIM_AVAILABLE", True):
            resetter = SceneReset()
            resetter.reset(world, builder, task_config=MagicMock())

    # get_component only called for robot and avatar (workpiece/fixture return None)
    assert builder.get_component.call_count >= 2


def test_reset_accepts_custom_robot_home_position():
    world = MagicMock()
    robot_mock = MagicMock()
    avatar_mock = MagicMock()
    builder = MagicMock()
    builder.get_component.side_effect = lambda n: {
        "robot": robot_mock,
        "avatar": avatar_mock,
    }.get(n)

    custom_home = [0.1, 0.0, 0.0, 0.0, 0.0, 0.0]
    controller_mock = MagicMock()
    with patch("ur3e_sim.scene_reset.ArticulationController", return_value=controller_mock):
        with patch("ur3e_sim.scene_reset._ISAAC_SIM_AVAILABLE", True):
            resetter = SceneReset()
            resetter.reset(world, builder, robot_home_position=custom_home)

    np.testing.assert_array_almost_equal(
        controller_mock.set_joint_positions.call_args[0][0],
        np.array(custom_home),
    )


def test_use_world_reset_calls_world_reset():
    world = MagicMock()
    builder = MagicMock()
    builder.get_component.return_value = None

    resetter = SceneReset()
    resetter.reset(world, builder, use_world_reset=True)

    world.reset.assert_called_once()
    builder.get_component.assert_not_called()
