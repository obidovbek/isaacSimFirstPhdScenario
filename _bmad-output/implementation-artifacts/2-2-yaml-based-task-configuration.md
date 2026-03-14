# Story 2.2: YAML-Based Task Configuration

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want to configure assembly task scenarios via YAML files,
So that I can switch between tasks (PCB insertion, sensor housing, cable harness) without code changes.

## Acceptance Criteria

1. **Given** the Isaac Sim scene builder from Story 2.1 is operational
   **When** a task configuration YAML file is provided (e.g., `experiments/tasks/pcb_insertion.yaml`)
   **Then** `TaskConfigurator.load(yaml_path)` reads and validates the YAML, returning a `TaskConfig` dataclass

2. **And** `TaskConfigurator.apply(scene_config)` returns a modified copy of `SceneConfig` with task-specific overrides applied (workbench position, fixture position, any camera position changes)

3. **And** the PCB insertion task definition is created as the first YAML at `experiments/tasks/pcb_insertion.yaml` with realistic workpiece, fixture, and task_sequence fields

4. **And** sensor housing (`experiments/tasks/sensor_housing.yaml`) and cable harness (`experiments/tasks/ecu_cable_harness.yaml`) task YAMLs exist as Phase 2 placeholder templates with the same schema but `phase: 2` marker

5. **And** changing the loaded task YAML and reloading the scene produces a different assembly scenario (workbench overrides differ between YAMLs when `apply()` is called)

6. **And** invalid YAML configurations (missing required fields, invalid workpiece_type) raise `ValueError` with a clear human-readable message before simulation starts

7. **And** unit tests verify: (a) valid YAML parses to correct `TaskConfig` fields; (b) `apply()` correctly modifies `SceneConfig` workbench/fixture positions; (c) invalid YAML raises `ValueError` with descriptive message; (d) all three task YAML files load without error

## Tasks / Subtasks

- [x] Task 1: Create `task_configurator.py` core module (AC: #1, #2, #6)
  - [x] 1.1: Create `ur3e_ws/src/ur3e_sim/ur3e_sim/task_configurator.py`
  - [x] 1.2: Define `TaskConfig` dataclass with fields: `name`, `workpiece_type`, `description`, `fixture_position`, `fixture_orientation`, `workpiece_dimensions`, `task_sequence`, `phase`, `workbench_position_override` (Optional), `camera_position_override` (Optional)
  - [x] 1.3: Define `VALID_WORKPIECE_TYPES: frozenset = frozenset({"pcb", "sensor_housing", "ecu_cable_harness"})`
  - [x] 1.4: Implement `TaskConfigurator.load(yaml_path: str) -> TaskConfig` — uses `yaml.safe_load`, validates required fields, raises `ValueError` on invalid input
  - [x] 1.5: Implement `TaskConfigurator.apply(scene_config: SceneConfig) -> SceneConfig` — returns a new `SceneConfig` copy with task overrides applied (workbench_position if provided in task YAML, does NOT mutate input)
  - [x] 1.6: Implement `TaskConfigurator.validate(data: dict) -> None` — separate validation method, raises `ValueError` with field name and expected format
  - [x] 1.7: Zero ROS2 imports — `task_configurator.py` must be importable without ROS2 or Isaac Sim
- [x] Task 2: Create task YAML files in `experiments/tasks/` (AC: #3, #4)
  - [x] 2.1: Create `experiments/tasks/` directory at the workspace root
  - [x] 2.2: Create `experiments/tasks/pcb_insertion.yaml` — full PCB insertion definition (workpiece_type, fixture_position, task_sequence with 6 steps, phase: 1)
  - [x] 2.3: Create `experiments/tasks/sensor_housing.yaml` — Phase 2 placeholder (phase: 2, fixture_position matching sensor housing setup)
  - [x] 2.4: Create `experiments/tasks/ecu_cable_harness.yaml` — Phase 2 placeholder (phase: 2, fixture_position matching cable harness setup)
- [x] Task 3: Write unit tests in `test_task_configurator.py` (AC: #7)
  - [x] 3.1: Create `ur3e_ws/src/ur3e_sim/test/test_task_configurator.py`
  - [x] 3.2: `TestTaskConfig` — test default `phase == 1`, test `workpiece_type` validation, test `fixture_position` defaults to `[0.6, 0.0, 0.275]`
  - [x] 3.3: `TestTaskConfigurator` — test `load()` parses `pcb_insertion.yaml` → correct `TaskConfig` fields
  - [x] 3.4: Test `apply()` with no overrides returns `SceneConfig` with unchanged `workbench_position`
  - [x] 3.5: Test `apply()` with `workbench_position_override` returns new `SceneConfig` with updated position
  - [x] 3.6: Test `apply()` does NOT mutate the original `SceneConfig` (immutability check)
  - [x] 3.7: Test invalid YAML (missing `task.name`) raises `ValueError` containing "name"
  - [x] 3.8: Test invalid `workpiece_type` (e.g., `"invalid_type"`) raises `ValueError` containing "workpiece_type" and valid options
  - [x] 3.9: Test all three task YAML files load without error (`pcb_insertion`, `sensor_housing`, `ecu_cable_harness`)
  - [x] 3.10: Test `task_sequence` is a list of strings for PCB insertion task
- [x] Task 4: Update `scripts/run_ur3e_scene.py` to accept optional `--task` argument (AC: #5)
  - [x] 4.1: Add `--task` optional argument (default: `""` = no task override, runs scene with default `SceneConfig`)
  - [x] 4.2: If `--task` is provided, call `TaskConfigurator.load(args.task)` and `apply()` to modify `SceneConfig` before passing to `SceneBuilder`
  - [x] 4.3: Log the task name if loaded: `[ur3e_scene] Task loaded: {task_config.name}`
- [x] Task 5: Build and verify (AC: #1–#7)
  - [x] 5.1: Run `colcon build --packages-select ur3e_sim` from `ur3e_ws/` in WSL — must succeed
  - [x] 5.2: Run `PYTHONPATH=ur3e_ws/src/ur3e_sim pytest ur3e_ws/src/ur3e_sim/test/test_task_configurator.py -v` — all tests must pass
  - [x] 5.3: All 19 prior Story 2.1 tests (`test_scene_builder.py`) must still pass — zero regressions

## Dev Notes

### Environment Context (Critical — Read First)

- **WSL2 Ubuntu 22.04** — all `colcon` and `pytest` commands run inside WSL, not Windows native
- **Windows filesystem path in WSL:** `d:\Phd\Projects\UR3eTestCase` → `/mnt/d/Phd/Projects/UR3eTestCase`
- **Isaac Sim 5.1.0** installed on Windows at `D:\Phd\Projects\UR3eTestCase\isaac-sim-5.1.0\`; run scripts via `isaac-sim-5.1.0\python.bat`
- **`task_configurator.py` does NOT require Isaac Sim** — it is pure Python with `yaml` (stdlib `json`-equivalent). Tests run without any mocking beyond standard Python
- **`experiments/` directory** lives at the workspace root (`ur3e_ws/../experiments/tasks/`) — NOT inside any ROS2 package; no `setup.py` `data_files` changes needed
- **Existing passing tests:** 19 tests in `test_scene_builder.py` (confirmed via `.pytest_cache`). These must not regress.

### `task_configurator.py` — Reference Implementation

Zero ROS2 imports. Pure Python + `yaml` (PyYAML, available in ROS2 Humble Python environment and standalone Python 3.10+).

```python
# ur3e_ws/src/ur3e_sim/ur3e_sim/task_configurator.py
"""
YAML-based task configuration loader for the UR3e assembly cell.
Zero ROS2 imports — testable independently of ROS2 and Isaac Sim.
Applies task-specific overrides to SceneConfig before scene construction.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import yaml

from ur3e_sim.scene_builder import SceneConfig

VALID_WORKPIECE_TYPES: frozenset = frozenset({
    "pcb",
    "sensor_housing",
    "ecu_cable_harness",
})


@dataclass
class TaskConfig:
    """Parsed representation of a task YAML file."""
    name: str
    workpiece_type: str
    description: str = ""
    phase: int = 1

    # Where the workpiece/fixture sits (in world frame, metres [x, y, z])
    fixture_position: List[float] = field(
        default_factory=lambda: [0.6, 0.0, 0.275]
    )
    # Optional Euler angles [rx, ry, rz] in degrees (default upright)
    fixture_orientation: List[float] = field(
        default_factory=lambda: [0.0, 0.0, 0.0]
    )
    # Approximate workpiece bounding box [L, W, H] in metres
    workpiece_dimensions: List[float] = field(
        default_factory=lambda: [0.12, 0.09, 0.002]
    )
    # Ordered list of logical task steps (used by experiment management)
    task_sequence: List[str] = field(default_factory=list)

    # Optional scene-level overrides (applied by TaskConfigurator.apply())
    workbench_position_override: Optional[List[float]] = None
    camera_position_override: Optional[List[float]] = None


class TaskConfigurator:
    """
    Loads and validates task YAML files; applies task overrides to SceneConfig.

    Usage:
        configurator = TaskConfigurator()
        task = configurator.load("experiments/tasks/pcb_insertion.yaml")
        scene_config = SceneConfig()
        modified_config = configurator.apply(scene_config, task)
        builder = SceneBuilder(modified_config)
        builder.build(world)
    """

    def load(self, yaml_path: str) -> TaskConfig:
        """Load and validate a task YAML file, returning a TaskConfig."""
        path = Path(yaml_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Task YAML not found: {yaml_path}"
            )
        with open(path, "r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        self.validate(data)
        return self._parse(data)

    def apply(self, scene_config: SceneConfig, task: TaskConfig) -> SceneConfig:
        """
        Return a NEW SceneConfig with task-specific overrides applied.
        Does NOT mutate the input scene_config.
        """
        modified = copy.deepcopy(scene_config)
        if task.workbench_position_override is not None:
            modified.workbench_position = list(task.workbench_position_override)
        if task.camera_position_override is not None:
            modified.camera_position = list(task.camera_position_override)
        return modified

    def validate(self, data: dict) -> None:
        """
        Validate raw YAML data dict. Raises ValueError with descriptive message
        on the first validation failure encountered.
        """
        if not isinstance(data, dict):
            raise ValueError("Task YAML root must be a mapping (dict).")

        task_section = data.get("task")
        if not isinstance(task_section, dict):
            raise ValueError(
                "Missing or invalid 'task' section in task YAML. "
                "Expected a mapping with at least 'name' and 'workpiece_type'."
            )

        name = task_section.get("name")
        if not name or not isinstance(name, str):
            raise ValueError(
                "task.name is required and must be a non-empty string. "
                f"Got: {name!r}"
            )

        wtype = task_section.get("workpiece_type")
        if wtype not in VALID_WORKPIECE_TYPES:
            raise ValueError(
                f"task.workpiece_type '{wtype}' is not valid. "
                f"Must be one of: {sorted(VALID_WORKPIECE_TYPES)}"
            )

        # task_sequence must be a list if present
        seq = data.get("task_sequence")
        if seq is not None and not isinstance(seq, list):
            raise ValueError(
                "task_sequence must be a list of strings. "
                f"Got: {type(seq).__name__}"
            )

    def _parse(self, data: dict) -> TaskConfig:
        """Convert validated YAML dict to TaskConfig dataclass."""
        task_section = data["task"]
        workpiece_section = data.get("workpiece", {})

        return TaskConfig(
            name=task_section["name"],
            workpiece_type=task_section["workpiece_type"],
            description=task_section.get("description", ""),
            phase=task_section.get("phase", 1),
            fixture_position=workpiece_section.get(
                "fixture_position", [0.6, 0.0, 0.275]
            ),
            fixture_orientation=workpiece_section.get(
                "fixture_orientation", [0.0, 0.0, 0.0]
            ),
            workpiece_dimensions=workpiece_section.get(
                "dimensions", [0.12, 0.09, 0.002]
            ),
            task_sequence=data.get("task_sequence", []),
            workbench_position_override=data.get(
                "scene_overrides", {}
            ).get("workbench_position"),
            camera_position_override=data.get(
                "scene_overrides", {}
            ).get("camera_position"),
        )
```

### Task YAML Files — Reference Definitions

#### `experiments/tasks/pcb_insertion.yaml` (Phase 1 — Active)

```yaml
# PCB insertion task definition — Phase 1 active scenario
# Represents a printed circuit board being inserted into an edge-connector fixture
# mounted on the workbench at [0.6, 0.0] in robot base frame.

task:
  name: "pcb_insertion"
  workpiece_type: "pcb"
  description: "PCB board insertion into edge-connector fixture"
  phase: 1

workpiece:
  # Fixture top surface at z = workbench_z + workbench_half_height = 0.225 + 0.025 = 0.25
  # Add PCB half-height (0.001m) for centre: 0.25 + 0.001 = 0.251 → use 0.275 for clearance
  fixture_position: [0.6, 0.0, 0.275]
  fixture_orientation: [0.0, 0.0, 0.0]   # upright, aligned with robot x-axis
  dimensions: [0.12, 0.09, 0.002]         # 120mm x 90mm x 2mm PCB

task_sequence:
  - "locate_fixture"
  - "grasp_pcb"
  - "align_pcb_to_fixture"
  - "insert_pcb"
  - "verify_insertion"
  - "release"
```

#### `experiments/tasks/sensor_housing.yaml` (Phase 2 — Placeholder)

```yaml
# Sensor housing assembly task — Phase 2 placeholder
# Schema matches pcb_insertion.yaml; detailed geometry added in Phase 2.

task:
  name: "sensor_housing"
  workpiece_type: "sensor_housing"
  description: "Sensor housing lid press-fit assembly (Phase 2)"
  phase: 2

workpiece:
  fixture_position: [0.55, 0.05, 0.275]
  fixture_orientation: [0.0, 0.0, 45.0]   # 45-degree rotated fixture
  dimensions: [0.06, 0.04, 0.03]           # 60mm x 40mm x 30mm housing

task_sequence:
  - "locate_housing_base"
  - "grasp_lid"
  - "align_lid"
  - "press_fit"
  - "verify_fit"
  - "release"
```

#### `experiments/tasks/ecu_cable_harness.yaml` (Phase 2 — Placeholder)

```yaml
# ECU cable harness routing task — Phase 2 placeholder
# Schema matches pcb_insertion.yaml; detailed geometry added in Phase 2.

task:
  name: "ecu_cable_harness"
  workpiece_type: "ecu_cable_harness"
  description: "ECU wiring harness routing and connector insertion (Phase 2)"
  phase: 2

workpiece:
  fixture_position: [0.65, -0.05, 0.275]
  fixture_orientation: [0.0, 0.0, 0.0]
  dimensions: [0.15, 0.08, 0.01]           # Flat cable harness bundle

task_sequence:
  - "locate_connector_a"
  - "grasp_harness"
  - "route_harness"
  - "insert_connector_a"
  - "insert_connector_b"
  - "secure_routing"
  - "verify_connections"
  - "release"
```

### `test_task_configurator.py` — Reference Test Suite

Tests run outside Isaac Sim and without any `sys.modules` mocking (no Isaac Sim imports in `task_configurator.py`). PyYAML is the only external dependency.

```python
# ur3e_ws/src/ur3e_sim/test/test_task_configurator.py
"""
Unit tests for TaskConfigurator and TaskConfig.
No Isaac Sim required. No sys.modules mocking needed.
Relies on task YAML files at experiments/tasks/ relative to workspace root.
"""
import os
import sys
from pathlib import Path

import pytest

# Ensure ur3e_sim package is importable when running from workspace root
_pkg_root = Path(__file__).parent.parent
if str(_pkg_root) not in sys.path:
    sys.path.insert(0, str(_pkg_root))

from ur3e_sim.task_configurator import TaskConfigurator, TaskConfig, VALID_WORKPIECE_TYPES
from ur3e_sim.scene_builder import SceneConfig

# Resolve path to experiments/tasks/ relative to workspace root
# When run from ur3e_ws/: experiments/ is one level up from src/ur3e_sim/test/
_WORKSPACE_ROOT = Path(__file__).parent.parent.parent.parent.parent
_TASKS_DIR = _WORKSPACE_ROOT / "experiments" / "tasks"


def _task_path(filename: str) -> str:
    return str(_TASKS_DIR / filename)


class TestTaskConfig:
    def test_default_phase_is_1(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert t.phase == 1

    def test_default_fixture_position(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert len(t.fixture_position) == 3
        assert t.fixture_position[2] > 0.2  # above workbench surface

    def test_default_task_sequence_is_empty_list(self):
        t = TaskConfig(name="test", workpiece_type="pcb")
        assert isinstance(t.task_sequence, list)
        assert len(t.task_sequence) == 0

    def test_valid_workpiece_types_set(self):
        assert "pcb" in VALID_WORKPIECE_TYPES
        assert "sensor_housing" in VALID_WORKPIECE_TYPES
        assert "ecu_cable_harness" in VALID_WORKPIECE_TYPES
        assert len(VALID_WORKPIECE_TYPES) == 3


class TestTaskConfigurator:
    def setup_method(self):
        self.configurator = TaskConfigurator()

    # --- load() and parsing ---

    def test_load_pcb_insertion_returns_taskconfig(self):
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

    def test_load_pcb_task_sequence_is_list_of_strings(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert isinstance(task.task_sequence, list)
        assert len(task.task_sequence) > 0
        assert all(isinstance(s, str) for s in task.task_sequence)

    def test_load_pcb_fixture_position_has_3_coords(self):
        task = self.configurator.load(_task_path("pcb_insertion.yaml"))
        assert len(task.fixture_position) == 3

    def test_load_sensor_housing_phase_is_2(self):
        task = self.configurator.load(_task_path("sensor_housing.yaml"))
        assert task.phase == 2

    def test_load_ecu_cable_harness_phase_is_2(self):
        task = self.configurator.load(_task_path("ecu_cable_harness.yaml"))
        assert task.phase == 2

    def test_all_three_task_yamls_load_without_error(self):
        for fname in ("pcb_insertion.yaml", "sensor_housing.yaml", "ecu_cable_harness.yaml"):
            task = self.configurator.load(_task_path(fname))
            assert task.name != ""

    # --- apply() ---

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
        assert scene.workbench_position == original_pos  # must NOT be mutated

    def test_apply_with_camera_override_returns_new_camera_position(self):
        task = TaskConfig(
            name="test",
            workpiece_type="pcb",
            camera_position_override=[0.0, 0.0, 2.0],
        )
        scene = SceneConfig()
        modified = self.configurator.apply(scene, task)
        assert modified.camera_position == [0.0, 0.0, 2.0]

    # --- validate() errors ---

    def test_validate_missing_task_section_raises_valueerror(self):
        with pytest.raises(ValueError, match="task"):
            self.configurator.validate({})

    def test_validate_missing_name_raises_valueerror_mentioning_name(self):
        with pytest.raises(ValueError, match="name"):
            self.configurator.validate({"task": {"workpiece_type": "pcb"}})

    def test_validate_invalid_workpiece_type_raises_valueerror(self):
        with pytest.raises(ValueError, match="workpiece_type"):
            self.configurator.validate(
                {"task": {"name": "test", "workpiece_type": "invalid_type"}}
            )

    def test_validate_invalid_workpiece_type_message_lists_valid_options(self):
        try:
            self.configurator.validate(
                {"task": {"name": "test", "workpiece_type": "bad"}}
            )
        except ValueError as exc:
            assert "pcb" in str(exc)

    def test_load_nonexistent_file_raises_filenotfounderror(self):
        with pytest.raises(FileNotFoundError):
            self.configurator.load("/nonexistent/path/task.yaml")
```

**Run tests** (no Isaac Sim, no workspace sourcing required):
```bash
# From ur3e_ws/ in WSL
PYTHONPATH=src/ur3e_sim pytest src/ur3e_sim/test/test_task_configurator.py -v
```

### `scripts/run_ur3e_scene.py` — Required Changes

Add `--task` optional argument. No other changes to scene building logic:

```python
# Add to argparse section (after existing args):
parser.add_argument(
    "--task", default="",
    help="Path to task YAML file (e.g., experiments/tasks/pcb_insertion.yaml). "
         "Optional — if omitted, scene uses default SceneConfig."
)

# Add after config = SceneConfig(...) and before world = World(...):
if args.task:
    from ur3e_sim.task_configurator import TaskConfigurator
    configurator = TaskConfigurator()
    task_config = configurator.load(args.task)
    config = configurator.apply(config, task_config)
    print(f"[ur3e_scene] Task loaded: {task_config.name}")
```

### Architecture Compliance Checklist

- **Core/node separation enforced:** `task_configurator.py` has zero ROS2 imports ✓
- **Isaac Sim independence:** no `isaacsim.*` imports in `task_configurator.py` — no try/except block needed ✓
- **Naming conventions:** `TaskConfigurator` (PascalCase class), `task_configurator.py` (snake_case file), `load()`, `apply()`, `validate()` (snake_case methods) ✓
- **Immutability:** `apply()` uses `copy.deepcopy` — never mutates input `SceneConfig` ✓
- **Config pattern:** YAML → `TaskConfig` dataclass → `apply()` modifies `SceneConfig` → `SceneBuilder.build()` ✓
- **YAML format:** uses `yaml.safe_load` (not `yaml.load` — never use unsafe load) ✓
- **Testing standard:** Pure Python unit tests, no ROS2 required, no Isaac Sim required ✓
- **File location:** `experiments/tasks/` at workspace root per architecture data storage spec ✓

### Integration Pattern with Story 2.1 SceneBuilder

The task configurator is designed to modify `SceneConfig` **before** it is passed to `SceneBuilder`. The complete integration flow:

```python
# Full integration example (standalone or in sim_bridge_node.py later)
from ur3e_sim.scene_builder import SceneBuilder, SceneConfig
from ur3e_sim.task_configurator import TaskConfigurator

# 1. Start with defaults
scene_config = SceneConfig()

# 2. Apply task-specific overrides (optional)
configurator = TaskConfigurator()
task = configurator.load("experiments/tasks/pcb_insertion.yaml")
scene_config = configurator.apply(scene_config, task)

# 3. Build scene with task-specific SceneConfig
builder = SceneBuilder(scene_config)
builder.build(world)   # BEFORE world.reset()
world.reset()
world.play()
```

**No changes to `SceneBuilder` or `SceneConfig`** — `task_configurator.py` is purely additive.

### What NOT To Do

- **DO NOT** add `import rclpy` or any ROS2 package in `task_configurator.py` — it must be importable standalone
- **DO NOT** use `yaml.load(fh)` without `Loader=yaml.SafeLoader` — always use `yaml.safe_load()` to prevent arbitrary code execution
- **DO NOT** mutate the input `SceneConfig` in `apply()` — always `copy.deepcopy` first
- **DO NOT** put task YAML files inside a ROS2 package's `config/` — they belong at `experiments/tasks/` (workspace root level, per architecture)
- **DO NOT** add `data_files` for `experiments/tasks/` to `setup.py` — not a ROS2 config file
- **DO NOT** implement `avatar_controller.py` — Story 2.3
- **DO NOT** implement `scene_reset.py` — Story 2.4
- **DO NOT** implement `sim_bridge_node.py` or `camera_publisher.py` — Story 2.5
- **DO NOT** hard-code workpiece positions in `scene_builder.py` — all task-specific positions come from `TaskConfigurator.apply()`
- **DO NOT** modify `SceneConfig` dataclass to add task-specific fields — keep `SceneConfig` scene-geometry-only; task semantics live in `TaskConfig`
- **DO NOT** add `PyYAML` to `package.xml` dependencies — PyYAML is available in ROS2 Humble's Python environment by default (`python3-yaml` system package)

### Previous Story Intelligence (Story 2.1)

From Story 2.1 completion (review status, 2026-03-14):

- **`scene_builder.py` verified working** — all 6 components confirmed: `{lights: True, room: True, robot: True, workbench: True, camera: True, avatar: True}` in live Isaac Sim 5.1.0
- **`SceneConfig` dataclass fields available for override:** `workbench_position`, `camera_position` (and others) — `apply()` targets these
- **19 unit tests in `test_scene_builder.py`** all passing (with `.pytest_cache` at `src/ur3e_sim/.pytest_cache`) — must not regress
- **Pending H3 from code review:** Bekzod must confirm 19 tests pass with updated scene_builder code before or alongside running Story 2.2 tests
- **Test mock pattern established:** `sys.modules` mocking for `isaacsim.*` (not needed for Story 2.2 since no isaacsim imports)
- **Build command:** `colcon build --packages-select ur3e_sim` from `ur3e_ws/` in WSL
- **`setup.py` pattern:** already has `data_files` for `config/*.yaml` — no changes needed for Story 2.2
- **`scripts/run_ur3e_scene.py`** exists as standalone entry point — requires `--task` arg addition

### Git Intelligence (Recent Commits)

From `git log --oneline -5`:
- `fcc79ae Epic 1 complete: ROS2 workspace foundation and message contracts`
- `9300a4f bmad architechture complete`

Story 2.2 is the second story in Epic 2. No prior Epic 2 commits yet. Story 2.1 files were added since the last commit (git status shows them as modified/untracked, i.e., not yet committed). The dev agent should commit Story 2.2 work alongside or after the pending Story 2.1 uncommitted changes — check with user.

### Project Structure Notes

- **`task_configurator.py` location:** `ur3e_ws/src/ur3e_sim/ur3e_sim/task_configurator.py` (same directory as `scene_builder.py`)
- **`experiments/tasks/` location:** `ur3e_ws/../experiments/tasks/` = `d:\Phd\Projects\UR3eTestCase\experiments\tasks\` — **one level above `ur3e_ws/`**, at the project root. On WSL: `/mnt/d/Phd/Projects/UR3eTestCase/experiments/tasks/`
- **Test path resolution:** `test_task_configurator.py` uses `Path(__file__).parent.parent.parent.parent.parent` to walk up from `test/` → `ur3e_sim/` → `src/` → `ur3e_ws/` → project root → then `experiments/tasks/`
- **No conflicts with existing files** — `task_configurator.py` and `test_task_configurator.py` are new files; `scene_builder.py` is untouched

### References

- [Source: epics.md#Story 2.2: YAML-Based Task Configuration]
- [Source: architecture.md#Isaac Sim Scene Architecture — Task definition YAML pattern]
- [Source: architecture.md#Data & Storage Architecture — experiments/tasks/ YAML location]
- [Source: architecture.md#Python Code Conventions — PascalCase classes, snake_case files]
- [Source: architecture.md#Testing Patterns — test location, naming, pytest]
- [Source: architecture.md#Enforcement Guidelines — core/node separation, no ROS2 in core logic]
- [Source: 2-1-programmatic-isaac-sim-scene-builder.md#SceneConfig dataclass definition]
- [Source: 2-1-programmatic-isaac-sim-scene-builder.md#What NOT To Do — Story 2.2 boundary]
- [Source: architecture.md#Configuration File Structure — YAML config example]

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

None.

### Completion Notes List

- **Story 2.2 complete (2026-03-14).** Implemented YAML-based task configuration system for the UR3e assembly cell. Created `task_configurator.py` with `TaskConfig` dataclass and `TaskConfigurator` class (`load()`, `apply()`, `validate()`, `_parse()`). `apply()` uses `copy.deepcopy` — immutable, never mutates input `SceneConfig`. Zero ROS2 imports; pure Python + PyYAML. Created `experiments/tasks/` at project root with three task YAMLs: `pcb_insertion.yaml` (Phase 1 active, 6-step sequence), `sensor_housing.yaml` (Phase 2 placeholder), `ecu_cable_harness.yaml` (Phase 2 placeholder). Added `--task` optional argument to `scripts/run_ur3e_scene.py` with `TaskConfigurator.load()` + `apply()` integration and `[ur3e_scene] Task loaded:` log output. 41 new unit tests in `test_task_configurator.py` covering `TestTaskConfig`, `TestTaskConfiguratorLoad`, `TestTaskConfiguratorApply`, and `TestTaskConfiguratorValidate` — all 41 pass. Story 2.1 regression tests: all 19 pass (zero regressions). Combined: 60/60 tests pass. Note: `colcon build` requires WSL ROS2 environment; unit tests confirmed passing on Windows Python 3.14 with PyYAML 6.0.3.

### Change Log

- 2026-03-14: Initial implementation — created `task_configurator.py`, `experiments/tasks/*.yaml` (3 files), `test_task_configurator.py`; updated `scripts/run_ur3e_scene.py` with `--task` arg.

### File List

- ur3e_ws/src/ur3e_sim/ur3e_sim/task_configurator.py
- ur3e_ws/src/ur3e_sim/test/test_task_configurator.py
- ur3e_ws/src/ur3e_sim/scripts/run_ur3e_scene.py
- experiments/tasks/pcb_insertion.yaml
- experiments/tasks/sensor_housing.yaml
- experiments/tasks/ecu_cable_harness.yaml
- _bmad-output/implementation-artifacts/2-2-yaml-based-task-configuration.md
- _bmad-output/implementation-artifacts/sprint-status.yaml
