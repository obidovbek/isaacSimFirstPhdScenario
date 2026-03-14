"""
Unit tests for TaskConfigurator and TaskConfig.
No Isaac Sim required. No sys.modules mocking needed (task_configurator.py
has zero isaacsim imports).

Run (from ur3e_ws/ in WSL):
    PYTHONPATH=src/ur3e_sim pytest src/ur3e_sim/test/test_task_configurator.py -v
"""
import sys
from pathlib import Path

import pytest

# Ensure ur3e_sim package is importable when running from workspace root.
# Walk up from test/ -> ur3e_sim (pkg root) -> src -> ur3e_ws -> project root
_pkg_root = Path(__file__).parent.parent
if str(_pkg_root) not in sys.path:
    sys.path.insert(0, str(_pkg_root))

# scene_builder imports isaacsim at module level (try/except).
# Mock the entire isaacsim namespace so the import succeeds in test environment.
from unittest.mock import MagicMock  # noqa: E402

for _mod in [
    'isaacsim', 'isaacsim.core', 'isaacsim.core.api', 'isaacsim.core.api.objects',
    'isaacsim.core.prims', 'isaacsim.core.utils', 'isaacsim.core.utils.stage',
    'isaacsim.storage', 'isaacsim.storage.native',
    'isaacsim.sensors', 'isaacsim.sensors.camera',
    'omni', 'omni.usd',
    'pxr',
]:
    sys.modules[_mod] = MagicMock()

from ur3e_sim.task_configurator import (  # noqa: E402
    TaskConfigurator,
    TaskConfig,
    VALID_WORKPIECE_TYPES,
)
from ur3e_sim.scene_builder import SceneConfig  # noqa: E402

# ---------------------------------------------------------------------------
# Resolve path to experiments/tasks/ relative to workspace root.
# Path chain: test/ -> ur3e_sim(pkg) -> src -> ur3e_ws -> project_root
# ---------------------------------------------------------------------------
_WORKSPACE_ROOT = Path(__file__).parent.parent.parent.parent.parent
_TASKS_DIR = _WORKSPACE_ROOT / "experiments" / "tasks"


def _task_path(filename: str) -> str:
    return str(_TASKS_DIR / filename)


# ---------------------------------------------------------------------------
# TaskConfig unit tests
# ---------------------------------------------------------------------------

class TestTaskConfig:
    def test_default_phase_is_1(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert t.phase == 1

    def test_default_fixture_position_has_3_coords(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert len(t.fixture_position) == 3

    def test_default_fixture_position_z_above_workbench_surface(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        # Workbench top surface is at ~0.25m; fixture must be above that
        assert t.fixture_position[2] > 0.2

    def test_default_task_sequence_is_empty_list(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert isinstance(t.task_sequence, list)
        assert len(t.task_sequence) == 0

    def test_default_workbench_override_is_none(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert t.workbench_position_override is None

    def test_default_camera_override_is_none(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert t.camera_position_override is None

    def test_valid_workpiece_types_contains_pcb(self):
        assert "pcb" in VALID_WORKPIECE_TYPES

    def test_valid_workpiece_types_contains_sensor_housing(self):
        assert "sensor_housing" in VALID_WORKPIECE_TYPES

    def test_valid_workpiece_types_contains_ecu_cable_harness(self):
        assert "ecu_cable_harness" in VALID_WORKPIECE_TYPES

    def test_valid_workpiece_types_has_exactly_three_entries(self):
        assert len(VALID_WORKPIECE_TYPES) == 3


# ---------------------------------------------------------------------------
# TaskConfigurator — load() and parsing
# ---------------------------------------------------------------------------

class TestTaskConfiguratorLoad:
    def setup_method(self):
        self.configurator = TaskConfigurator()

    def test_load_pcb_insertion_returns_taskconfig_instance(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert isinstance(task, TaskConfig)

    def test_load_pcb_name_is_pcb_insertion(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert task.name == "pcb_insertion"

    def test_load_pcb_workpiece_type_is_pcb(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert task.workpiece_type == "pcb"

    def test_load_pcb_phase_is_1(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert task.phase == 1

    def test_load_pcb_task_sequence_is_nonempty_list(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert isinstance(task.task_sequence, list)
        assert len(task.task_sequence) > 0

    def test_load_pcb_task_sequence_contains_only_strings(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert all(isinstance(s, str) for s in task.task_sequence)

    def test_load_pcb_task_sequence_starts_with_locate_fixture(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert task.task_sequence[0] == "locate_fixture"

    def test_load_pcb_fixture_position_has_3_coords(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert len(task.fixture_position) == 3

    def test_load_pcb_fixture_position_z_above_workbench(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert task.fixture_position[2] > 0.2

    def test_load_sensor_housing_workpiece_type(self):
        task = self.configurator.load(_task_path("sensor_housing.yaml"))
        assert task.workpiece_type == "sensor_housing"

    def test_load_sensor_housing_phase_is_2(self):
        task = self.configurator.load(_task_path("sensor_housing.yaml"))
        assert task.phase == 2

    def test_load_ecu_cable_harness_workpiece_type(self):
        task = self.configurator.load(_task_path("ecu_cable_harness.yaml"))
        assert task.workpiece_type == "ecu_cable_harness"

    def test_load_ecu_cable_harness_phase_is_2(self):
        task = self.configurator.load(_task_path("ecu_cable_harness.yaml"))
        assert task.phase == 2

    def test_all_three_task_yamls_load_without_error(self):
        for fname in (
            "pcb_insertion.yaml",
            "sensor_housing.yaml",
            "ecu_cable_harness.yaml",
        ):
            task = self.configurator.load(_task_path(fname))
            assert task.name != ""

    def test_load_nonexistent_file_raises_filenotfounderror(self):
        with pytest.raises(FileNotFoundError):
            self.configurator.load("/nonexistent/path/task.yaml")


# ---------------------------------------------------------------------------
# TaskConfigurator — apply()
# ---------------------------------------------------------------------------

class TestTaskConfiguratorApply:
    def setup_method(self):
        self.configurator = TaskConfigurator()

    def test_apply_no_overrides_returns_unchanged_workbench_position(self):
        task = TaskConfig(name="test", workpiece_type="pcb")
        scene = SceneConfig()
        original_pos = list(scene.workbench_position)
        modified = self.configurator.apply(scene, task)
        assert modified.workbench_position == original_pos

    def test_apply_with_workbench_override_returns_new_position(self):
        task = TaskConfig(
            name="test",
            workpiece_type="pcb",
            workbench_position_override=[0.5, 0.1, 0.225],
        )
        scene = SceneConfig()
        modified = self.configurator.apply(scene, task)
        assert modified.workbench_position == [0.5, 0.1, 0.225]

    def test_apply_does_not_mutate_original_scene_config(self):
        task = TaskConfig(
            name="test",
            workpiece_type="pcb",
            workbench_position_override=[0.5, 0.1, 0.225],
        )
        scene = SceneConfig()
        original_pos = list(scene.workbench_position)
        self.configurator.apply(scene, task)
        # Original must be untouched
        assert scene.workbench_position == original_pos

    def test_apply_with_camera_override_returns_new_camera_position(self):
        task = TaskConfig(
            name="test",
            workpiece_type="pcb",
            camera_position_override=[0.0, 0.0, 2.0],
        )
        scene = SceneConfig()
        modified = self.configurator.apply(scene, task)
        assert modified.camera_position == [0.0, 0.0, 2.0]

    def test_apply_returns_new_sceneconfig_object(self):
        task = TaskConfig(name="test", workpiece_type="pcb")
        scene = SceneConfig()
        modified = self.configurator.apply(scene, task)
        assert modified is not scene

    def test_apply_preserves_other_scene_fields(self):
        task = TaskConfig(
            name="test",
            workpiece_type="pcb",
            workbench_position_override=[0.5, 0.1, 0.225],
        )
        scene = SceneConfig()
        original_camera_pos = list(scene.camera_position)
        modified = self.configurator.apply(scene, task)
        # Camera position must be unchanged when only workbench override is set
        assert modified.camera_position == original_camera_pos


# ---------------------------------------------------------------------------
# TaskConfigurator — validate()
# ---------------------------------------------------------------------------

class TestTaskConfiguratorValidate:
    def setup_method(self):
        self.configurator = TaskConfigurator()

    def _valid_data(self):
        return {"task": {"name": "test_task", "workpiece_type": "pcb"}}

    def test_validate_valid_data_does_not_raise(self):
        self.configurator.validate(self._valid_data())  # should not raise

    def test_validate_missing_task_section_raises_valueerror(self):
        with pytest.raises(ValueError, match="task"):
            self.configurator.validate({})

    def test_validate_non_dict_task_section_raises_valueerror(self):
        with pytest.raises(ValueError, match="task"):
            self.configurator.validate({"task": "not_a_dict"})

    def test_validate_missing_name_raises_valueerror_mentioning_name(self):
        with pytest.raises(ValueError, match="name"):
            self.configurator.validate(
                {"task": {"workpiece_type": "pcb"}}
            )

    def test_validate_empty_name_raises_valueerror(self):
        with pytest.raises(ValueError, match="name"):
            self.configurator.validate(
                {"task": {"name": "", "workpiece_type": "pcb"}}
            )

    def test_validate_invalid_workpiece_type_raises_valueerror(self):
        with pytest.raises(ValueError, match="workpiece_type"):
            self.configurator.validate(
                {"task": {"name": "test", "workpiece_type": "invalid_type"}}
            )

    def test_validate_invalid_workpiece_type_message_lists_valid_options(self):
        with pytest.raises(ValueError) as exc_info:
            self.configurator.validate(
                {"task": {"name": "test", "workpiece_type": "bad"}}
            )
        assert "pcb" in str(exc_info.value)

    def test_validate_task_sequence_as_non_list_raises_valueerror(self):
        data = self._valid_data()
        data["task_sequence"] = "not_a_list"
        with pytest.raises(ValueError, match="task_sequence"):
            self.configurator.validate(data)

    def test_validate_task_sequence_as_list_is_accepted(self):
        data = self._valid_data()
        data["task_sequence"] = ["step1", "step2"]
        self.configurator.validate(data)  # should not raise

    def test_validate_root_non_dict_raises_valueerror(self):
        with pytest.raises(ValueError):
            self.configurator.validate("not_a_dict")
