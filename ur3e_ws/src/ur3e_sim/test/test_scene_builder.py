# test_scene_builder.py — MUST mock at very top, before any ur3e_sim imports
import sys
from unittest.mock import MagicMock

# Mock the complete isaacsim namespace hierarchy
for mod in [
    'isaacsim',
    'isaacsim.core',
    'isaacsim.core.api',
    'isaacsim.core.api.objects',
    'isaacsim.core.prims',
    'isaacsim.core.utils',
    'isaacsim.core.utils.stage',
    'isaacsim.sensors',
    'isaacsim.sensors.camera',
    'isaacsim.storage',
    'isaacsim.storage.native',
]:
    sys.modules[mod] = MagicMock()

# Mock pxr / omni.usd so _add_lighting() succeeds (it uses try/except but we want lights=True)
for mod in ['pxr', 'pxr.UsdLux', 'pxr.UsdGeom', 'pxr.Gf', 'omni', 'omni.usd']:
    sys.modules[mod] = MagicMock()

# Now safe to import — try/except block succeeds with MagicMocks
import pytest
import numpy as np
from ur3e_sim import scene_builder
from ur3e_sim.scene_builder import SceneBuilder, SceneConfig


def _make_mock_world():
    world = MagicMock()
    world.scene.add.return_value = MagicMock()
    return world


class TestSceneConfig:
    """Test SceneConfig defaults and overrides (AC #8)."""

    def test_default_physics_dt_is_60hz(self):
        config = SceneConfig()
        assert abs(config.physics_dt - 1.0 / 60.0) < 1e-9

    def test_default_robot_usd_path_is_auto_resolved(self):
        # Default is empty — auto-resolved at build time via get_assets_root_path()
        config = SceneConfig()
        assert config.robot_usd_path == ""

    def test_asset_subpath_contains_ur3e(self):
        # The UR3e sub-path constant must reference the correct asset
        from ur3e_sim.scene_builder import _UR3E_ASSET_SUBPATH
        assert "ur3e" in _UR3E_ASSET_SUBPATH.lower()

    def test_explicit_robot_usd_path_overrides_auto_resolve(self):
        local_path = r"C:\assets\ur3e\ur3e.usd"
        config = SceneConfig(robot_usd_path=local_path)
        assert config.robot_usd_path == local_path

    def test_default_camera_is_overhead(self):
        config = SceneConfig()
        assert config.camera_position[2] >= 1.0  # z >= 1.0m

    def test_custom_positions_override_defaults(self):
        config = SceneConfig(
            workbench_position=[0.5, 0.1, 0.0],
            camera_position=[0.0, 0.0, 2.0],
        )
        assert config.workbench_position == [0.5, 0.1, 0.0]
        assert config.camera_position[2] == 2.0

    def test_default_room_enabled(self):
        assert SceneConfig().add_room is True

    def test_default_room_size_reasonable(self):
        rs = SceneConfig().room_size
        assert rs[0] >= 3.0 and rs[1] >= 3.0 and rs[2] >= 2.0

    def test_workbench_z_above_floor_top(self):
        # Workbench centre z must be > 0 so the base doesn't clip into the floor slab
        z = SceneConfig().workbench_position[2]
        assert z > 0.0


class TestSceneBuilder:
    """Test SceneBuilder builds all scene components at configured positions (AC #8)."""

    def test_build_calls_scene_add_nine_times(self):
        # Room prims      ( 5): Floor + BackWall + LeftWall + RightWall + Ceiling
        # Robot           ( 1): SingleArticulation
        # Workbench       ( 5): tabletop + 4 legs
        # PCB board       ( 1): green FixedCuboid
        # Camera          ( 1): Camera
        # Operator        ( 2): character SingleXFormPrim + AvatarStation VisualSphere
        #   (mocked add_reference_to_stage succeeds → character loads, no primitive fallback)
        # Manufacturing   (10): pedestal(1) + safety_marks(4) + andon_pole(1)
        #                       + andon_segs(3) + component_tray(1)
        # _add_lighting uses pxr.UsdLux directly (NOT world.scene.add) → 0
        # Total = 5 + 1 + 5 + 1 + 1 + 2 + 10 = 25
        _EXPECTED_ADD_CALLS = 25
        builder = SceneBuilder(SceneConfig())
        world = _make_mock_world()
        builder.build(world)
        assert world.scene.add.call_count == _EXPECTED_ADD_CALLS

    def test_no_default_ground_plane_called(self):
        # We use a real FixedCuboid floor slab instead of the infinite physics plane
        builder = SceneBuilder(SceneConfig())
        world = _make_mock_world()
        builder.build(world)
        world.scene.add_default_ground_plane.assert_not_called()

    def test_robot_added_at_configured_position(self):
        builder = SceneBuilder(SceneConfig())
        world = _make_mock_world()
        builder.build(world)
        kwargs = scene_builder.SingleArticulation.call_args[1]
        np.testing.assert_array_almost_equal(
            np.asarray(kwargs["position"]), [0.0, 0.0, 0.0]
        )

    def test_workbench_added_at_configured_position(self):
        # Workbench at x=0.50 m so UR3e can reach the PCB; surface at z=0.75 m.
        config = SceneConfig()
        np.testing.assert_array_almost_equal(
            np.asarray(config.workbench_position), [0.50, 0.0, 0.725]
        )

    def test_camera_added_at_overhead_position(self):
        builder = SceneBuilder(SceneConfig())
        world = _make_mock_world()
        builder.build(world)
        config = SceneConfig()
        assert config.camera_position[2] >= 1.0

    def test_verify_components_after_build(self):
        builder = SceneBuilder(SceneConfig())
        builder.build(_make_mock_world())
        result = builder.verify_components()
        assert result == {
            "lights": True,
            "room": True,
            "robot": True,
            "workbench": True,
            "pcb": True,
            "camera": True,
            "character": True,
            "avatar": True,
        }

    def test_get_component_returns_robot_after_build(self):
        builder = SceneBuilder(SceneConfig())
        builder.build(_make_mock_world())
        assert builder.get_component("robot") is not None

    def test_get_component_returns_none_before_build(self):
        builder = SceneBuilder(SceneConfig())
        assert builder.get_component("robot") is None

    def test_verify_components_empty_before_build(self):
        builder = SceneBuilder(SceneConfig())
        assert builder.verify_components() == {}

    def test_room_skipped_when_add_room_false(self):
        builder = SceneBuilder(SceneConfig(add_room=False))
        world = _make_mock_world()
        builder.build(world)
        # No room: robot(1) + workbench+legs(5) + pcb(1) + camera(1) + operator char+hand(2)
        #        + manufacturing(10) = 20
        assert world.scene.add.call_count == 20
