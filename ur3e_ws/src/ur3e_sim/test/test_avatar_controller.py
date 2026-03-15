"""
Unit tests for AvatarController, ScenarioConfig, Waypoint, and AnomalyEvent.

No Isaac Sim required.  sys.modules mocking for isaacsim.* is still needed
because scene_builder.py (in the same package) has try/except isaacsim
imports at module level — the mock must be installed before any ur3e_sim
import, even though avatar_controller.py itself has zero isaacsim imports.

Run (from ur3e_ws/ in WSL):
    PYTHONPATH=src/ur3e_sim pytest src/ur3e_sim/test/test_avatar_controller.py -v
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest

# ── isaacsim mock (required for package-level imports) ──────────────────────
for _mod in [
    'isaacsim', 'isaacsim.core', 'isaacsim.core.api', 'isaacsim.core.api.objects',
    'isaacsim.core.prims', 'isaacsim.core.utils', 'isaacsim.core.utils.stage',
    'isaacsim.storage', 'isaacsim.storage.native',
    'isaacsim.sensors', 'isaacsim.sensors.camera',
    'omni', 'omni.usd', 'pxr',
]:
    sys.modules[_mod] = MagicMock()

# ── package path ─────────────────────────────────────────────────────────────
_pkg_root = Path(__file__).parent.parent
if str(_pkg_root) not in sys.path:
    sys.path.insert(0, str(_pkg_root))

from ur3e_sim.avatar_controller import (  # noqa: E402
    AvatarController,
    AnomalyEvent,
    ScenarioConfig,
    Waypoint,
    VALID_ANOMALY_TYPES,
)

# ── paths to scenario YAML files ─────────────────────────────────────────────
_WORKSPACE_ROOT = Path(__file__).parent.parent.parent.parent.parent
_SCENARIOS_DIR = _WORKSPACE_ROOT / "experiments" / "scenarios"


def _scenario_path(filename: str) -> str:
    return str(_SCENARIOS_DIR / filename)


# ── helpers ──────────────────────────────────────────────────────────────────

def _make_controller_with_baseline() -> AvatarController:
    """Return a controller with the baseline_no_anomaly scenario loaded."""
    ctrl = AvatarController()
    ctrl.load_scenario(_scenario_path("baseline_no_anomaly.yaml"))
    return ctrl


def _make_controller_with_type_b() -> AvatarController:
    """Return a controller with the type_b_safety_at_cycle_8 scenario loaded."""
    ctrl = AvatarController()
    ctrl.load_scenario(_scenario_path("type_b_safety_at_cycle_8.yaml"))
    return ctrl


# ═════════════════════════════════════════════════════════════════════════════
# ScenarioConfig / dataclass tests
# ═════════════════════════════════════════════════════════════════════════════

class TestScenarioConfig:
    def test_default_random_seed_is_42(self):
        s = ScenarioConfig(name="test")
        assert s.random_seed == 42

    def test_default_loop_duration_steps_is_120(self):
        s = ScenarioConfig(name="test")
        assert s.loop_duration_steps == 120

    def test_default_anomaly_events_is_empty_list(self):
        s = ScenarioConfig(name="test")
        assert isinstance(s.anomaly_events, list)
        assert len(s.anomaly_events) == 0

    def test_default_waypoints_is_empty_list(self):
        s = ScenarioConfig(name="test")
        assert isinstance(s.waypoints, list)
        assert len(s.waypoints) == 0

    def test_valid_anomaly_types_contains_a_and_b(self):
        assert "A" in VALID_ANOMALY_TYPES
        assert "B" in VALID_ANOMALY_TYPES
        assert len(VALID_ANOMALY_TYPES) == 2


class TestWaypoint:
    def test_waypoint_fields(self):
        wp = Waypoint(step=10, position=[1.0, 2.0, 3.0])
        assert wp.step == 10
        assert wp.position == [1.0, 2.0, 3.0]


# ═════════════════════════════════════════════════════════════════════════════
# AvatarController.load_scenario() — all 4 YAMLs
# ═════════════════════════════════════════════════════════════════════════════

class TestAvatarControllerLoad:
    def setup_method(self):
        self.ctrl = AvatarController()

    def test_load_baseline_returns_scenario_config(self):
        sc = self.ctrl.load_scenario(_scenario_path("baseline_no_anomaly.yaml"))
        assert isinstance(sc, ScenarioConfig)

    def test_load_baseline_name(self):
        sc = self.ctrl.load_scenario(_scenario_path("baseline_no_anomaly.yaml"))
        assert sc.name == "baseline_no_anomaly"

    def test_load_baseline_anomaly_events_is_empty(self):
        sc = self.ctrl.load_scenario(_scenario_path("baseline_no_anomaly.yaml"))
        assert sc.anomaly_events == []

    def test_load_baseline_has_waypoints(self):
        sc = self.ctrl.load_scenario(_scenario_path("baseline_no_anomaly.yaml"))
        assert len(sc.waypoints) > 0

    def test_load_type_a_name(self):
        sc = self.ctrl.load_scenario(_scenario_path("type_a_efficiency.yaml"))
        assert sc.name == "type_a_efficiency"

    def test_load_type_a_has_anomaly_events(self):
        sc = self.ctrl.load_scenario(_scenario_path("type_a_efficiency.yaml"))
        assert len(sc.anomaly_events) > 0

    def test_load_type_b_name(self):
        sc = self.ctrl.load_scenario(_scenario_path("type_b_safety_at_cycle_8.yaml"))
        assert sc.name == "type_b_safety_at_cycle_8"

    def test_load_type_b_has_anomaly_at_cycle_8(self):
        sc = self.ctrl.load_scenario(_scenario_path("type_b_safety_at_cycle_8.yaml"))
        cycles = [e.cycle for e in sc.anomaly_events]
        assert 8 in cycles

    def test_load_type_b_anomaly_type_is_b(self):
        sc = self.ctrl.load_scenario(_scenario_path("type_b_safety_at_cycle_8.yaml"))
        types = [e.anomaly_type for e in sc.anomaly_events]
        assert "B" in types

    def test_load_mixed_has_both_types(self):
        sc = self.ctrl.load_scenario(_scenario_path("mixed_anomalies.yaml"))
        types = {e.anomaly_type for e in sc.anomaly_events}
        assert "A" in types
        assert "B" in types

    def test_load_mixed_has_cycle_3_and_cycle_8(self):
        sc = self.ctrl.load_scenario(_scenario_path("mixed_anomalies.yaml"))
        cycles = {e.cycle for e in sc.anomaly_events}
        assert 3 in cycles
        assert 8 in cycles

    def test_all_four_scenario_yamls_load_without_error(self):
        for fname in (
            "baseline_no_anomaly.yaml",
            "type_a_efficiency.yaml",
            "type_b_safety_at_cycle_8.yaml",
            "mixed_anomalies.yaml",
        ):
            sc = self.ctrl.load_scenario(_scenario_path(fname))
            assert sc.name != ""

    def test_load_nonexistent_file_raises_filenotfounderror(self):
        with pytest.raises(FileNotFoundError):
            self.ctrl.load_scenario("/nonexistent/path/scenario.yaml")


# ═════════════════════════════════════════════════════════════════════════════
# AvatarController.get_position() — interpolation and priority
# ═════════════════════════════════════════════════════════════════════════════

class TestAvatarControllerGetPosition:
    def setup_method(self):
        self.ctrl = _make_controller_with_baseline()

    def test_get_position_returns_ndarray(self):
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=0)
        assert isinstance(pos, np.ndarray)
        assert pos.shape == (3,)

    def test_get_position_at_step_0_equals_first_waypoint(self):
        # Baseline first waypoint: step=0, pos=[1.05, 0.05, 0.85]  (operator rest station)
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=0)
        np.testing.assert_allclose(pos, [1.05, 0.05, 0.85], atol=1e-6)

    def test_get_position_at_last_step_equals_last_waypoint(self):
        # Baseline last waypoint: step=120, pos=[1.05, 0.05, 0.85]  (back at rest station)
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=120)
        np.testing.assert_allclose(pos, [1.05, 0.05, 0.85], atol=1e-6)

    def test_get_position_at_exact_waypoint_step(self):
        # Waypoint at step=60: [0.50, 0.00, 0.77]  (at PCB working position, above surface)
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=60)
        np.testing.assert_allclose(pos, [0.50, 0.00, 0.77], atol=1e-6)

    def test_get_position_midpoint_interpolation(self):
        # Between step=0 [1.05,0.05,0.85] and step=20 [0.80,0.02,0.84]
        # At step=10 (t=0.5): x=0.925, y=0.035, z=0.845
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=10)
        np.testing.assert_allclose(pos, [0.925, 0.035, 0.845], atol=1e-6)

    def test_get_position_clamps_below_first_waypoint(self):
        # step < 0 should return first waypoint
        pos_neg = self.ctrl.get_position(cycle=1, step_in_cycle=-5)
        pos_zero = self.ctrl.get_position(cycle=1, step_in_cycle=0)
        np.testing.assert_allclose(pos_neg, pos_zero, atol=1e-9)

    def test_get_position_clamps_above_last_waypoint(self):
        # step > 120 should return last waypoint
        pos_over = self.ctrl.get_position(cycle=1, step_in_cycle=200)
        pos_last = self.ctrl.get_position(cycle=1, step_in_cycle=120)
        np.testing.assert_allclose(pos_over, pos_last, atol=1e-9)

    def test_get_position_is_deterministic(self):
        pos_a = self.ctrl.get_position(cycle=3, step_in_cycle=45)
        pos_b = self.ctrl.get_position(cycle=3, step_in_cycle=45)
        np.testing.assert_array_equal(pos_a, pos_b)

    def test_get_position_without_scenario_returns_zeros(self):
        ctrl = AvatarController()  # no scenario loaded
        pos = ctrl.get_position(cycle=1, step_in_cycle=0)
        np.testing.assert_array_equal(pos, np.zeros(3))


# ═════════════════════════════════════════════════════════════════════════════
# AvatarController.get_position() — interactive override
# ═════════════════════════════════════════════════════════════════════════════

class TestAvatarControllerInteractiveOverride:
    def setup_method(self):
        self.ctrl = _make_controller_with_baseline()

    def test_interactive_override_overrides_scripted_trajectory(self):
        self.ctrl.set_interactive_override([1.0, 2.0, 3.0])
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=60)
        np.testing.assert_allclose(pos, [1.0, 2.0, 3.0], atol=1e-9)

    def test_clear_interactive_override_resumes_scripted_trajectory(self):
        self.ctrl.set_interactive_override([1.0, 2.0, 3.0])
        self.ctrl.clear_interactive_override()
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=60)
        np.testing.assert_allclose(pos, [0.50, 0.00, 0.77], atol=1e-6)

    def test_interactive_override_returns_copy_not_reference(self):
        override = [1.0, 2.0, 3.0]
        self.ctrl.set_interactive_override(override)
        pos1 = self.ctrl.get_position(cycle=1, step_in_cycle=0)
        pos2 = self.ctrl.get_position(cycle=1, step_in_cycle=0)
        # Mutating one result must not affect the other
        pos1[0] = 99.0
        np.testing.assert_allclose(pos2, [1.0, 2.0, 3.0], atol=1e-9)


# ═════════════════════════════════════════════════════════════════════════════
# AvatarController — anomaly events
# ═════════════════════════════════════════════════════════════════════════════

class TestAvatarControllerAnomalyEvents:
    def setup_method(self):
        self.ctrl = _make_controller_with_type_b()

    def test_get_anomaly_events_for_cycle_8_returns_nonempty(self):
        events = self.ctrl.get_anomaly_events_for_cycle(8)
        assert len(events) > 0

    def test_get_anomaly_events_for_cycle_8_has_type_b(self):
        events = self.ctrl.get_anomaly_events_for_cycle(8)
        types = [e["anomaly_type"] for e in events]
        assert "B" in types

    def test_get_anomaly_events_for_cycle_1_returns_empty(self):
        events = self.ctrl.get_anomaly_events_for_cycle(1)
        assert events == []

    def test_get_anomaly_events_without_scenario_returns_empty(self):
        ctrl = AvatarController()
        assert ctrl.get_anomaly_events_for_cycle(8) == []

    def test_is_anomaly_active_at_start_step_returns_true(self):
        # Type B fires at cycle=8, start_step=40
        assert self.ctrl.is_anomaly_active(cycle=8, step_in_cycle=40) is True

    def test_is_anomaly_active_after_start_step_returns_true(self):
        assert self.ctrl.is_anomaly_active(cycle=8, step_in_cycle=50) is True

    def test_is_anomaly_active_before_start_step_returns_false(self):
        assert self.ctrl.is_anomaly_active(cycle=8, step_in_cycle=39) is False

    def test_is_anomaly_active_wrong_cycle_returns_false(self):
        assert self.ctrl.is_anomaly_active(cycle=1, step_in_cycle=40) is False

    def test_anomaly_override_changes_position_at_cycle_8_step_50(self):
        # At cycle 8 step 50 the override should be active.
        # Baseline at step 50 is between waypoints step=40 [0.55,0,0.81] and step=60 [0.50,0,0.77].
        # Override at offset step (50-40=10): [0.25, 0.00, 0.82]  (inside robot envelope)
        pos_override = self.ctrl.get_position(cycle=8, step_in_cycle=50)
        # Load a fresh baseline controller to compare
        baseline_ctrl = _make_controller_with_baseline()
        pos_baseline = baseline_ctrl.get_position(cycle=1, step_in_cycle=50)
        # They must differ — anomaly changes trajectory
        assert not np.allclose(pos_override, pos_baseline, atol=0.01)


# ═════════════════════════════════════════════════════════════════════════════
# AvatarController.reset()
# ═════════════════════════════════════════════════════════════════════════════

class TestAvatarControllerReset:
    def setup_method(self):
        self.ctrl = _make_controller_with_baseline()

    def test_reset_clears_interactive_override(self):
        self.ctrl.set_interactive_override([9.0, 9.0, 9.0])
        self.ctrl.reset()
        # After reset, scripted trajectory resumes at first waypoint
        pos = self.ctrl.get_position(cycle=1, step_in_cycle=0)
        np.testing.assert_allclose(pos, [1.05, 0.05, 0.85], atol=1e-6)

    def test_reset_preserves_loaded_scenario(self):
        # Scenario stays loaded across resets
        self.ctrl.reset()
        assert self.ctrl._scenario is not None
        assert self.ctrl._scenario.name == "baseline_no_anomaly"

    def test_position_after_reset_equals_position_before_reset(self):
        pos_before = self.ctrl.get_position(cycle=1, step_in_cycle=30)
        self.ctrl.reset()
        pos_after = self.ctrl.get_position(cycle=1, step_in_cycle=30)
        np.testing.assert_array_equal(pos_before, pos_after)


# ═════════════════════════════════════════════════════════════════════════════
# AvatarController.validate() — error cases
# ═════════════════════════════════════════════════════════════════════════════

class TestAvatarControllerValidate:
    def setup_method(self):
        self.ctrl = AvatarController()

    def _valid_data(self):
        return {
            "scenario": {"name": "test", "random_seed": 42},
            "trajectory": {"loop_duration_steps": 120, "waypoints": []},
            "anomaly_events": [],
        }

    def test_validate_valid_data_does_not_raise(self):
        self.ctrl.validate(self._valid_data())

    def test_validate_non_dict_raises_valueerror(self):
        with pytest.raises(ValueError):
            self.ctrl.validate("not_a_dict")

    def test_validate_missing_scenario_section_raises_valueerror(self):
        with pytest.raises(ValueError, match="scenario"):
            self.ctrl.validate({})

    def test_validate_missing_name_raises_valueerror_mentioning_name(self):
        with pytest.raises(ValueError, match="name"):
            self.ctrl.validate({"scenario": {"random_seed": 42}})

    def test_validate_empty_name_raises_valueerror(self):
        with pytest.raises(ValueError, match="name"):
            self.ctrl.validate({"scenario": {"name": ""}})

    def test_validate_invalid_anomaly_type_raises_valueerror(self):
        data = self._valid_data()
        data["anomaly_events"] = [{"cycle": 1, "type": "X", "start_step": 0}]
        with pytest.raises(ValueError, match="anomaly_events"):
            self.ctrl.validate(data)

    def test_validate_invalid_anomaly_type_message_lists_valid_options(self):
        data = self._valid_data()
        data["anomaly_events"] = [{"cycle": 1, "type": "Z", "start_step": 0}]
        with pytest.raises(ValueError) as exc_info:
            self.ctrl.validate(data)
        assert "A" in str(exc_info.value) or "B" in str(exc_info.value)
