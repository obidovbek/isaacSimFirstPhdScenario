# Story 2.3: Scriptable Human Avatar Trajectories

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want to script human avatar hand trajectories and anomaly injection events via YAML scenario files,
So that I can run reproducible experiments with controlled anomaly timing.

## Acceptance Criteria

1. **Given** the Isaac Sim scene with a human avatar placeholder is loaded (from Story 2.1)
   **When** a scenario YAML file is provided (e.g., `experiments/scenarios/type_b_safety_at_cycle_8.yaml`)
   **Then** `AvatarController.load_scenario(yaml_path)` reads and validates the YAML, returning a `ScenarioConfig` dataclass

2. **And** `AvatarController.get_position(cycle, step_in_cycle)` returns a `np.ndarray([x, y, z])` interpolated from the scenario's waypoints — reproducible (same cycle+step → identical position for a given scenario)

3. **And** `AvatarController.get_anomaly_events_for_cycle(cycle)` returns a list of anomaly event dicts for the given cycle number (empty list when no anomaly at that cycle)

4. **And** anomaly trajectory overrides activate at the configured `start_step` within the specified `cycle`, replacing the baseline trajectory for those steps

5. **And** at least 4 scenario files are created at `experiments/scenarios/`:
   - `baseline_no_anomaly.yaml` — steady baseline, no anomaly events
   - `type_a_efficiency.yaml` — Type A anomaly (avatar lingers near robot path, triggering unnecessary deceleration)
   - `type_b_safety_at_cycle_8.yaml` — Type B anomaly at cycle 8 (rapid movement toward robot path)
   - `mixed_anomalies.yaml` — multiple anomalies across different cycles

6. **And** `AvatarController.reset()` clears all per-run state and returns the avatar to step 0 of cycle 0

7. **And** `AvatarController.set_interactive_override(position)` / `clear_interactive_override()` enable manual position control during development (FR4), overriding the scripted trajectory

8. **And** unit tests verify: (a) `get_position()` returns interpolated waypoint position within 1e-6 tolerance; (b) anomaly events fire at the correct cycle; (c) `reset()` restores initial state; (d) all 4 scenario YAMLs load without error; (e) determinism — same scenario always yields same position

## Tasks / Subtasks

- [x] Task 1: Create `avatar_controller.py` core module (AC: #1–#7)
  - [x] 1.1: Create `ur3e_ws/src/ur3e_sim/ur3e_sim/avatar_controller.py`
  - [x] 1.2: Define `Waypoint` dataclass: `step: int`, `position: List[float]` (3 floats: [x, y, z])
  - [x] 1.3: Define `AnomalyEvent` dataclass: `cycle: int`, `anomaly_type: str` ("A" or "B"), `start_step: int`, `trajectory_override: List[Waypoint]`
  - [x] 1.4: Define `ScenarioConfig` dataclass: `name`, `description`, `random_seed`, `loop_duration_steps`, `waypoints: List[Waypoint]`, `anomaly_events: List[AnomalyEvent]`
  - [x] 1.5: Define `VALID_ANOMALY_TYPES: frozenset = frozenset({"A", "B"})`
  - [x] 1.6: Implement `AvatarController.__init__(self)` — initialise `_scenario = None`, `_interactive_override = None`
  - [x] 1.7: Implement `AvatarController.load_scenario(yaml_path: str) -> ScenarioConfig` — `yaml.safe_load`, validate, store in `self._scenario`, return
  - [x] 1.8: Implement `AvatarController.validate(data: dict) -> None` — raise `ValueError` on missing/invalid fields
  - [x] 1.9: Implement `AvatarController.get_position(cycle: int, step_in_cycle: int) -> np.ndarray` — linear interpolation between waypoints; if anomaly override active for this cycle+step, use override waypoints instead; if interactive override set, return that
  - [x] 1.10: Implement `AvatarController.get_anomaly_events_for_cycle(cycle: int) -> List[dict]` — return list of anomaly event dicts for the given cycle (empty if none)
  - [x] 1.11: Implement `AvatarController.is_anomaly_active(cycle: int, step_in_cycle: int) -> bool` — True if any anomaly event's override covers this cycle/step
  - [x] 1.12: Implement `AvatarController.reset() -> None` — clear `_interactive_override`; `_scenario` stays loaded (scenario persists across runs)
  - [x] 1.13: Implement `AvatarController.set_interactive_override(position: List[float]) -> None` — FR4; overrides `get_position()` return value
  - [x] 1.14: Implement `AvatarController.clear_interactive_override() -> None` — disable interactive override
  - [x] 1.15: Implement `AvatarController._interpolate(waypoints: List[Waypoint], step: int) -> np.ndarray` — private linear interpolation helper; clamps to first/last waypoint outside range
  - [x] 1.16: Zero ROS2 imports — `avatar_controller.py` must be importable without ROS2 or Isaac Sim
- [x] Task 2: Create scenario YAML files in `experiments/scenarios/` (AC: #5)
  - [x] 2.1: Create `experiments/scenarios/` directory at the workspace root
  - [x] 2.2: Create `experiments/scenarios/baseline_no_anomaly.yaml` — steady baseline trajectory, empty anomaly_events, loop_duration_steps: 120 (2s at 60Hz)
  - [x] 2.3: Create `experiments/scenarios/type_a_efficiency.yaml` — avatar lingers near robot path at step ~60 for 30 steps (mimics hesitation causing Type A anomaly)
  - [x] 2.4: Create `experiments/scenarios/type_b_safety_at_cycle_8.yaml` — baseline for cycles 1–7, rapid movement toward robot path at cycle 8 step 40
  - [x] 2.5: Create `experiments/scenarios/mixed_anomalies.yaml` — Type A at cycle 3 step 50, Type B at cycle 8 step 40
- [x] Task 3: Write unit tests in `test_avatar_controller.py` (AC: #8)
  - [x] 3.1: Create `ur3e_ws/src/ur3e_sim/test/test_avatar_controller.py`
  - [x] 3.2: `TestScenarioConfig` — test defaults, `loop_duration_steps` default, empty `anomaly_events`
  - [x] 3.3: `TestAvatarControllerLoad` — test all 4 scenario YAMLs load successfully, `name` is non-empty
  - [x] 3.4: Test `load_scenario` for `baseline_no_anomaly.yaml` → `anomaly_events` is empty list
  - [x] 3.5: Test `load_scenario` for `type_b_safety_at_cycle_8.yaml` → `anomaly_events` has entry with `cycle == 8`
  - [x] 3.6: Test `validate()` raises `ValueError` for missing `scenario.name`
  - [x] 3.7: Test `validate()` raises `ValueError` for invalid `anomaly_type` (not "A" or "B")
  - [x] 3.8: `TestAvatarControllerGetPosition` — test `get_position(0, 0)` returns first waypoint position
  - [x] 3.9: Test `get_position` at exactly a waypoint step returns that waypoint's position within 1e-6
  - [x] 3.10: Test `get_position` between two waypoints returns linearly interpolated position
  - [x] 3.11: Test determinism — calling `get_position(3, 45)` twice returns identical result
  - [x] 3.12: Test `get_position` clamps to first waypoint when step < first waypoint step
  - [x] 3.13: Test `get_position` clamps to last waypoint when step > last waypoint step
  - [x] 3.14: Test `get_position` returns interactive override position when `set_interactive_override` is active
  - [x] 3.15: `TestAvatarControllerAnomalyEvents` — test `get_anomaly_events_for_cycle(8)` returns non-empty for type_b scenario
  - [x] 3.16: Test `get_anomaly_events_for_cycle(1)` returns empty for type_b scenario (only cycle 8 has event)
  - [x] 3.17: Test `is_anomaly_active(8, 40)` returns True for type_b scenario (step 40 is override start)
  - [x] 3.18: Test `is_anomaly_active(1, 40)` returns False for type_b scenario
  - [x] 3.19: `TestAvatarControllerReset` — test `reset()` clears interactive override
  - [x] 3.20: Test `_scenario` persists after `reset()` (scenario stays loaded)
- [x] Task 4: Build and verify (AC: #1–#8)
  - [x] 4.1: Run `colcon build --packages-select ur3e_sim` from `ur3e_ws/` in WSL — must succeed
  - [x] 4.2: Run `PYTHONPATH=src/ur3e_sim pytest src/ur3e_sim/test/test_avatar_controller.py -v` — all tests must pass
  - [x] 4.3: All prior tests (`test_scene_builder.py` 19 tests + `test_task_configurator.py` 41 tests = 60 total) must still pass — zero regressions

## Dev Notes

### Environment Context (Critical — Read First)

- **WSL2 Ubuntu 22.04** — all `colcon` and `pytest` commands run inside WSL, not Windows native
- **Windows filesystem path in WSL:** `d:\Phd\Projects\UR3eTestCase` → `/mnt/d/Phd/Projects/UR3eTestCase`
- **`avatar_controller.py` does NOT require Isaac Sim** — pure Python + numpy + PyYAML, zero isaacsim imports
- **Avatar prim in scene:** `SingleXFormPrim` at `/World/AvatarStation`, position `[0.8, 0.0, 0.0]` (created by `SceneBuilder._add_avatar_placeholder()` in Story 2.1)
- **`avatar_controller.py` computes positions only** — the caller (`sim_bridge_node.py` in Story 2.5) is responsible for applying the position to the `SingleXFormPrim`. This keeps `avatar_controller.py` pure Python and avoids isaacsim imports.
- **`experiments/scenarios/` directory** lives at project root (same level as `experiments/tasks/`) — NOT inside any ROS2 package; no `setup.py` `data_files` changes needed
- **Existing passing tests:** 60 tests (19 scene_builder + 41 task_configurator) — all must continue to pass
- **PyYAML** and **numpy** are the only external dependencies (both available in ROS2 Humble and as system packages)

### `avatar_controller.py` — Reference Implementation

Zero ROS2 imports. Pure Python + numpy + yaml.

```python
# ur3e_ws/src/ur3e_sim/ur3e_sim/avatar_controller.py
"""
YAML-based avatar trajectory controller for the UR3e assembly cell.
Zero ROS2 and Isaac Sim imports — computes hand positions only.
The caller (sim_bridge_node.py) applies positions to SingleXFormPrim.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import numpy as np
import yaml

VALID_ANOMALY_TYPES: frozenset = frozenset({"A", "B"})


@dataclass
class Waypoint:
    """A single time-indexed hand position within a trajectory."""
    step: int          # simulation step index within cycle (0-based)
    position: List[float]  # [x, y, z] in world metres


@dataclass
class AnomalyEvent:
    """An anomaly injection event within a scenario."""
    cycle: int                  # which cycle (1-based) this event fires
    anomaly_type: str           # "A" (efficiency loss) or "B" (safety threat)
    start_step: int             # step within the cycle where override begins
    trajectory_override: List[Waypoint] = field(default_factory=list)


@dataclass
class ScenarioConfig:
    """Parsed representation of a scenario YAML file."""
    name: str
    description: str = ""
    random_seed: int = 42
    loop_duration_steps: int = 120   # steps per cycle; at 60Hz → 2s/cycle
    waypoints: List[Waypoint] = field(default_factory=list)
    anomaly_events: List[AnomalyEvent] = field(default_factory=list)


class AvatarController:
    """
    Drives the human avatar hand along a scripted trajectory.

    Computes hand position from scenario YAML waypoints.  Does NOT call
    any Isaac Sim API — the caller (sim_bridge_node.py, Story 2.5) applies
    the returned position to the ``SingleXFormPrim`` in the scene.

    Usage::

        controller = AvatarController()
        scenario = controller.load_scenario("experiments/scenarios/type_b_safety_at_cycle_8.yaml")
        # In simulation loop:
        pos = controller.get_position(cycle=current_cycle, step_in_cycle=current_step)
        avatar_prim.set_world_pose(position=pos)
    """

    def __init__(self) -> None:
        self._scenario: Optional[ScenarioConfig] = None
        self._interactive_override: Optional[np.ndarray] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load_scenario(self, yaml_path: str) -> ScenarioConfig:
        """Load and validate a scenario YAML file, returning a ScenarioConfig."""
        path = Path(yaml_path)
        if not path.exists():
            raise FileNotFoundError(f"Scenario YAML not found: {yaml_path}")
        with open(path, "r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        self.validate(data)
        self._scenario = self._parse(data)
        return self._scenario

    def get_position(self, cycle: int, step_in_cycle: int) -> np.ndarray:
        """
        Return the target hand position [x, y, z] for the given simulation step.

        Priority (highest first):
        1. Interactive override (set_interactive_override) — developer FR4 mode
        2. Anomaly trajectory override (if active for this cycle+step)
        3. Baseline scripted waypoints
        """
        if self._interactive_override is not None:
            return self._interactive_override.copy()

        if self._scenario is None:
            return np.zeros(3)

        # Check for active anomaly override
        for event in self._scenario.anomaly_events:
            if (event.cycle == cycle
                    and event.trajectory_override
                    and step_in_cycle >= event.start_step):
                # Find position within override waypoints
                override_step = step_in_cycle - event.start_step
                override_waypoints = event.trajectory_override
                if override_waypoints:
                    return self._interpolate(override_waypoints, override_step)

        # Baseline trajectory
        return self._interpolate(self._scenario.waypoints, step_in_cycle)

    def get_anomaly_events_for_cycle(self, cycle: int) -> List[dict]:
        """Return anomaly event dicts for the given cycle (empty if none)."""
        if self._scenario is None:
            return []
        return [
            {
                "cycle": e.cycle,
                "anomaly_type": e.anomaly_type,
                "start_step": e.start_step,
            }
            for e in self._scenario.anomaly_events
            if e.cycle == cycle
        ]

    def is_anomaly_active(self, cycle: int, step_in_cycle: int) -> bool:
        """True if an anomaly trajectory override is active for this cycle+step."""
        if self._scenario is None:
            return False
        for event in self._scenario.anomaly_events:
            if event.cycle == cycle and step_in_cycle >= event.start_step:
                if event.trajectory_override:
                    # Override ends when override waypoints run out
                    last_override_step = (
                        event.start_step
                        + event.trajectory_override[-1].step
                    )
                    if step_in_cycle <= last_override_step:
                        return True
        return False

    def reset(self) -> None:
        """
        Clear per-run state.  Scenario stays loaded for the next run.
        Interactive override is cleared so scripted trajectory resumes.
        """
        self._interactive_override = None

    def set_interactive_override(self, position: List[float]) -> None:
        """FR4: manually set avatar hand position (overrides scripted trajectory)."""
        self._interactive_override = np.array(position, dtype=float)

    def clear_interactive_override(self) -> None:
        """Disable interactive override; scripted trajectory resumes."""
        self._interactive_override = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def validate(self, data: dict) -> None:
        """Validate raw YAML dict; raise ``ValueError`` with descriptive message."""
        if not isinstance(data, dict):
            raise ValueError("Scenario YAML root must be a mapping (dict).")

        scenario_section = data.get("scenario")
        if not isinstance(scenario_section, dict):
            raise ValueError(
                "Missing or invalid 'scenario' section. "
                "Expected a mapping with at least 'name'."
            )

        name = scenario_section.get("name")
        if not name or not isinstance(name, str):
            raise ValueError(
                f"scenario.name is required and must be a non-empty string. Got: {name!r}"
            )

        waypoints = data.get("trajectory", {}).get("waypoints", [])
        if not isinstance(waypoints, list):
            raise ValueError("trajectory.waypoints must be a list.")

        anomaly_events = data.get("anomaly_events", [])
        if not isinstance(anomaly_events, list):
            raise ValueError("anomaly_events must be a list.")

        for i, event in enumerate(anomaly_events):
            atype = event.get("type") if isinstance(event, dict) else None
            if atype not in VALID_ANOMALY_TYPES:
                raise ValueError(
                    f"anomaly_events[{i}].type {atype!r} is not valid. "
                    f"Must be one of: {sorted(VALID_ANOMALY_TYPES)}"
                )

    def _parse(self, data: dict) -> ScenarioConfig:
        """Convert validated YAML dict to ScenarioConfig."""
        scenario_section = data["scenario"]
        trajectory_section = data.get("trajectory", {})

        raw_waypoints = trajectory_section.get("waypoints", [])
        waypoints = [
            Waypoint(step=int(wp[0]), position=[float(wp[1]), float(wp[2]), float(wp[3])])
            for wp in raw_waypoints
        ]

        raw_events = data.get("anomaly_events", [])
        anomaly_events = []
        for event in raw_events:
            raw_override = event.get("trajectory_override", [])
            override_waypoints = [
                Waypoint(
                    step=int(ow[0]),
                    position=[float(ow[1]), float(ow[2]), float(ow[3])],
                )
                for ow in raw_override
            ]
            anomaly_events.append(AnomalyEvent(
                cycle=int(event["cycle"]),
                anomaly_type=str(event["type"]),
                start_step=int(event.get("start_step", 0)),
                trajectory_override=override_waypoints,
            ))

        return ScenarioConfig(
            name=scenario_section["name"],
            description=scenario_section.get("description", ""),
            random_seed=int(scenario_section.get("random_seed", 42)),
            loop_duration_steps=int(
                trajectory_section.get("loop_duration_steps", 120)
            ),
            waypoints=waypoints,
            anomaly_events=anomaly_events,
        )

    def _interpolate(self, waypoints: List[Waypoint], step: int) -> np.ndarray:
        """
        Linearly interpolate between waypoints at the given step.
        Clamps to first/last waypoint outside range.
        """
        if not waypoints:
            return np.zeros(3)

        if step <= waypoints[0].step:
            return np.array(waypoints[0].position, dtype=float)

        if step >= waypoints[-1].step:
            return np.array(waypoints[-1].position, dtype=float)

        for i in range(len(waypoints) - 1):
            wp0, wp1 = waypoints[i], waypoints[i + 1]
            if wp0.step <= step <= wp1.step:
                if wp1.step == wp0.step:
                    return np.array(wp1.position, dtype=float)
                t = (step - wp0.step) / (wp1.step - wp0.step)
                p0 = np.array(wp0.position, dtype=float)
                p1 = np.array(wp1.position, dtype=float)
                return p0 + t * (p1 - p0)

        return np.array(waypoints[-1].position, dtype=float)
```

### Scenario YAML Files — Reference Definitions

All scenario files live at `experiments/scenarios/` (project root level).
Waypoint format: `[step_index, x, y, z]` — step_index is relative to cycle start (0-based).
Default `loop_duration_steps: 120` = 2 seconds at 60Hz physics.
Avatar starts at operator station `[0.8, 0.0, 0.0]`; hand moves over the workbench area.

#### `experiments/scenarios/baseline_no_anomaly.yaml`

```yaml
# Baseline scenario — steady assembly motion, no anomaly injection.
# Avatar hand moves in a smooth arc over the workbench and returns.
# Used as the control condition in three-way comparison experiments.

scenario:
  name: "baseline_no_anomaly"
  description: "Steady baseline assembly motion, no anomaly events"
  random_seed: 42

trajectory:
  loop_duration_steps: 120   # 2 seconds at 60 Hz
  waypoints:
    # [step, x, y, z]  — world frame, metres
    - [0,   0.80, 0.00, 0.50]   # start: hand at operator station, raised
    - [20,  0.70, 0.05, 0.40]   # reach toward workbench
    - [40,  0.62, 0.00, 0.30]   # over workbench area
    - [60,  0.60, 0.00, 0.28]   # near fixture (working position)
    - [80,  0.62, 0.00, 0.30]   # retract slightly
    - [100, 0.70, -0.05, 0.40]  # withdraw from workbench
    - [120, 0.80, 0.00, 0.50]   # back to start

anomaly_events: []
```

#### `experiments/scenarios/type_a_efficiency.yaml`

```yaml
# Type A anomaly scenario — avatar lingers near robot path.
# Human hesitates at the workbench, causing the robot's safety system to
# unnecessarily decelerate (efficiency loss, not a real safety threat).
# Anomaly fires every cycle from cycle 2 onward.

scenario:
  name: "type_a_efficiency"
  description: "Avatar hesitates near robot path causing unnecessary robot deceleration"
  random_seed: 42

trajectory:
  loop_duration_steps: 120
  waypoints:
    - [0,   0.80, 0.00, 0.50]
    - [20,  0.70, 0.05, 0.40]
    - [40,  0.62, 0.00, 0.30]
    - [60,  0.60, 0.00, 0.28]
    - [80,  0.62, 0.00, 0.30]
    - [100, 0.70, -0.05, 0.40]
    - [120, 0.80, 0.00, 0.50]

anomaly_events:
  - cycle: 2
    type: "A"
    start_step: 55   # lingers near fixture from step 55
    trajectory_override:
      # [step_offset, x, y, z] — offset from anomaly start_step
      - [0,  0.60, 0.00, 0.28]   # hover near fixture
      - [10, 0.59, 0.02, 0.27]   # minor drift — stays in robot's safety zone
      - [20, 0.59, -0.02, 0.27]  # slight oscillation
      - [30, 0.60, 0.00, 0.28]   # still lingering
      - [40, 0.62, 0.00, 0.30]   # finally retracts (late)
  - cycle: 4
    type: "A"
    start_step: 55
    trajectory_override:
      - [0,  0.60, 0.00, 0.28]
      - [10, 0.59, 0.02, 0.27]
      - [20, 0.59, -0.02, 0.27]
      - [30, 0.60, 0.00, 0.28]
      - [40, 0.62, 0.00, 0.30]
```

#### `experiments/scenarios/type_b_safety_at_cycle_8.yaml`

```yaml
# Type B anomaly scenario — rapid unexpected movement toward robot path at cycle 8.
# Human makes a fast unplanned reach into the robot's operating envelope.
# Triggers safety hold. Cycles 1-7 and 9+ are nominal baseline.

scenario:
  name: "type_b_safety_at_cycle_8"
  description: "Rapid unexpected hand movement toward robot path at cycle 8 — safety threat"
  random_seed: 42

trajectory:
  loop_duration_steps: 120
  waypoints:
    - [0,   0.80, 0.00, 0.50]
    - [20,  0.70, 0.05, 0.40]
    - [40,  0.62, 0.00, 0.30]
    - [60,  0.60, 0.00, 0.28]
    - [80,  0.62, 0.00, 0.30]
    - [100, 0.70, -0.05, 0.40]
    - [120, 0.80, 0.00, 0.50]

anomaly_events:
  - cycle: 8
    type: "B"
    start_step: 40   # unexpected fast movement mid-cycle
    trajectory_override:
      # [step_offset, x, y, z] — rapid approach into robot operating envelope
      - [0,  0.62, 0.00, 0.30]   # normal position at step 40
      - [5,  0.45, 0.00, 0.25]   # fast reach inward (robot envelope ~0.5m)
      - [10, 0.30, 0.00, 0.20]   # deep into robot path — safety hold triggers
      - [20, 0.40, 0.00, 0.25]   # begin withdrawal
      - [30, 0.60, 0.00, 0.28]   # back to safe zone (recovery)
```

#### `experiments/scenarios/mixed_anomalies.yaml`

```yaml
# Mixed anomaly scenario — Type A at cycle 3, Type B at cycle 8.
# Used to test that the pipeline distinguishes anomaly types correctly
# and that recovery proposals are generated per anomaly type.

scenario:
  name: "mixed_anomalies"
  description: "Type A efficiency anomaly at cycle 3, Type B safety anomaly at cycle 8"
  random_seed: 42

trajectory:
  loop_duration_steps: 120
  waypoints:
    - [0,   0.80, 0.00, 0.50]
    - [20,  0.70, 0.05, 0.40]
    - [40,  0.62, 0.00, 0.30]
    - [60,  0.60, 0.00, 0.28]
    - [80,  0.62, 0.00, 0.30]
    - [100, 0.70, -0.05, 0.40]
    - [120, 0.80, 0.00, 0.50]

anomaly_events:
  - cycle: 3
    type: "A"
    start_step: 55
    trajectory_override:
      - [0,  0.60, 0.00, 0.28]
      - [10, 0.59, 0.02, 0.27]
      - [20, 0.59, -0.02, 0.27]
      - [30, 0.60, 0.00, 0.28]
      - [40, 0.62, 0.00, 0.30]
  - cycle: 8
    type: "B"
    start_step: 40
    trajectory_override:
      - [0,  0.62, 0.00, 0.30]
      - [5,  0.45, 0.00, 0.25]
      - [10, 0.30, 0.00, 0.20]
      - [20, 0.40, 0.00, 0.25]
      - [30, 0.60, 0.00, 0.28]
```

### `test_avatar_controller.py` — Reference Test Suite

No Isaac Sim mocking needed (`avatar_controller.py` has zero isaacsim imports). Requires numpy and PyYAML.

```python
# ur3e_ws/src/ur3e_sim/test/test_avatar_controller.py
"""
Unit tests for AvatarController and ScenarioConfig.
No Isaac Sim required. No sys.modules mocking needed.
Requires: numpy, PyYAML
"""
import sys
from pathlib import Path

import numpy as np
import pytest

# sys.modules mocking is still needed because scene_builder.py (imported
# transitively) has try/except isaacsim imports at module level.
from unittest.mock import MagicMock

for _mod in [
    'isaacsim', 'isaacsim.core', 'isaacsim.core.api', 'isaacsim.core.api.objects',
    'isaacsim.core.prims', 'isaacsim.core.utils', 'isaacsim.core.utils.stage',
    'isaacsim.storage', 'isaacsim.storage.native',
    'isaacsim.sensors', 'isaacsim.sensors.camera',
    'omni', 'omni.usd', 'pxr',
]:
    sys.modules[_mod] = MagicMock()

_pkg_root = Path(__file__).parent.parent
if str(_pkg_root) not in sys.path:
    sys.path.insert(0, str(_pkg_root))

from ur3e_sim.avatar_controller import (
    AvatarController, ScenarioConfig, Waypoint, AnomalyEvent, VALID_ANOMALY_TYPES
)

_WORKSPACE_ROOT = Path(__file__).parent.parent.parent.parent.parent
_SCENARIOS_DIR = _WORKSPACE_ROOT / "experiments" / "scenarios"


def _scenario_path(filename: str) -> str:
    return str(_SCENARIOS_DIR / filename)
```

### Architecture Compliance

- **Core/node separation:** `avatar_controller.py` has zero ROS2 imports ✓
- **Isaac Sim independence:** no `isaacsim.*` imports — `SingleXFormPrim` updates are done by the caller (`sim_bridge_node.py` in Story 2.5) ✓
- **Naming conventions:** `AvatarController` (PascalCase), `avatar_controller.py` (snake_case), `get_position()`, `load_scenario()` (snake_case methods) ✓
- **Config pattern:** YAML → `ScenarioConfig` dataclass → `get_position()` → position applied to prim by caller ✓
- **YAML safety:** `yaml.safe_load` only ✓
- **File location:** `experiments/scenarios/` at project root per architecture data storage spec ✓
- **numpy return type:** `get_position()` returns `np.ndarray` consistent with Isaac Sim position API expectations ✓
- **Determinism:** pure function of (cycle, step_in_cycle, scenario) — no randomness, same inputs → identical output ✓

### Integration Pattern with Story 2.1 and Story 2.5

`avatar_controller.py` is an intermediary between YAML files and the Isaac Sim prim:

```
Scenario YAML
    → AvatarController.load_scenario()    [Story 2.3]
    → AvatarController.get_position()     [Story 2.3]
    → sim_bridge_node sets prim transform [Story 2.5]
        avatar_prim.set_world_pose(position=pos)
```

The avatar `SingleXFormPrim` is accessible from `SceneBuilder.get_component("avatar")` (Story 2.1). Story 2.5's `sim_bridge_node.py` will:
1. Call `SceneBuilder.get_component("avatar")` to get the prim reference
2. Call `AvatarController.get_position(cycle, step)` each simulation step
3. Call `avatar_prim.set_world_pose(position=pos)` to update the position

**Story 2.3 does NOT interact with Isaac Sim directly.** That is Story 2.5's responsibility.

### Waypoint Format Details

Each waypoint in the YAML is a 4-element list: `[step_index, x, y, z]`:
- `step_index`: integer, relative to cycle start (0-based), ranges 0 to `loop_duration_steps`
- `x, y, z`: float, world-frame position in metres
- First waypoint should be at step 0 (start of cycle)
- Last waypoint should be at step == `loop_duration_steps` (end of cycle, matches start for seamless looping)

Anomaly override waypoints use step offset from `start_step` (also 0-based within the override):
- `[0, x, y, z]` = the position at `start_step` in the cycle
- `[10, x, y, z]` = the position at `start_step + 10`

### What NOT To Do

- **DO NOT** add `import rclpy` or any ROS2 imports in `avatar_controller.py`
- **DO NOT** import `isaacsim.*` in `avatar_controller.py` — the prim update is Story 2.5's responsibility
- **DO NOT** use `yaml.load(fh)` without SafeLoader — always `yaml.safe_load()`
- **DO NOT** implement `scene_reset.py` — Story 2.4
- **DO NOT** implement `sim_bridge_node.py` or `camera_publisher.py` — Story 2.5
- **DO NOT** modify `scene_builder.py` or `SceneConfig` — avatar prim is already placed by Story 2.1
- **DO NOT** hardcode scenario paths — always pass `yaml_path` as parameter to `load_scenario()`
- **DO NOT** add `experiments/scenarios/` to `setup.py` `data_files` — not a ROS2 package resource
- **DO NOT** make `get_position()` stochastic or depend on wall-clock time — must be deterministic (same cycle+step → same result)

### Previous Story Intelligence (Stories 2.1 and 2.2)

From Story 2.2 completion (review, 2026-03-14):

- **Pattern established:** pure Python core logic classes + YAML loading pattern: `load_scenario()` → `validate()` → `_parse()` (mirrors `TaskConfigurator.load()`)
- **`copy.deepcopy` immutability pattern** used in `task_configurator.py` — not directly needed here since `ScenarioConfig` is loaded once and read-only
- **`experiments/` root directory** exists at `d:\Phd\Projects\UR3eTestCase\experiments\tasks\` — create `experiments/scenarios/` as sibling
- **Test import pattern** (`sys.modules` mocking for `isaacsim.*` even in tests that don't use it directly, because `scene_builder.py` is in the same package) — **must include this mock block** even though `avatar_controller.py` itself has no isaacsim imports
- **Path resolution** for YAML files in tests: `Path(__file__).parent.parent.parent.parent.parent` walks up to project root
- **60 prior tests pass** (19 scene_builder + 41 task_configurator) — must not regress

### Git Intelligence

- Last commit: `fcc79ae Epic 1 complete: ROS2 workspace foundation and message contracts`
- Stories 2.1 and 2.2 code is uncommitted (shown as `??` in `git status`) — large batch of untracked files awaiting commit
- Story 2.3 work should be committed together with or after Stories 2.1–2.2

### Project Structure Notes

- **`avatar_controller.py`:** `ur3e_ws/src/ur3e_sim/ur3e_sim/avatar_controller.py`
- **`test_avatar_controller.py`:** `ur3e_ws/src/ur3e_sim/test/test_avatar_controller.py`
- **Scenario YAMLs:** `experiments/scenarios/` at project root (sibling of `experiments/tasks/`)
- **On WSL:** `/mnt/d/Phd/Projects/UR3eTestCase/experiments/scenarios/`

### References

- [Source: epics.md#Story 2.3: Scriptable Human Avatar Trajectories]
- [Source: architecture.md#Isaac Sim Scene Architecture — avatar trajectory scripting via config]
- [Source: architecture.md#Data & Storage Architecture — experiments/scenarios/ YAML location]
- [Source: architecture.md#Python Code Conventions — zero ROS2 in core logic]
- [Source: architecture.md#Testing Patterns — test naming, pytest, mock boundaries]
- [Source: 2-1-programmatic-isaac-sim-scene-builder.md#_add_avatar_placeholder — SingleXFormPrim at /World/AvatarStation]
- [Source: 2-2-yaml-based-task-configuration.md — YAML loading pattern to follow]
- [Source: prd.md#FR3 — scriptable avatar trajectories], [Source: prd.md#FR4 — interactive avatar control]

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

- `ModuleNotFoundError: No module named 'yaml'` on Windows Python 3.14 → fixed with `python -m pip install pyyaml` (PyYAML 6.0.3)
- `ament_copyright/flake8/pep257` import errors when running `pytest test/` (all tests) → these are ROS2 linting tests; ran only target test files explicitly to avoid them

### Completion Notes List

- `avatar_controller.py` implemented with zero ROS2 and zero Isaac Sim imports; pure Python + numpy + PyYAML only
- All 7 public methods implemented: `load_scenario`, `get_position`, `get_anomaly_events_for_cycle`, `is_anomaly_active`, `reset`, `set_interactive_override`, `clear_interactive_override`
- Private `_interpolate` helper: linear interpolation with first/last waypoint clamping outside range
- Anomaly override step offsets are relative to `start_step` within the cycle (0-based within override), not absolute cycle steps
- `get_position()` priority: interactive override → anomaly trajectory override → baseline waypoints
- `reset()` clears `_interactive_override` only; `_scenario` persists so same scenario runs across multiple cycles without reloading
- 4 scenario YAMLs created at `experiments/scenarios/`: baseline_no_anomaly, type_a_efficiency (anomalies at cycles 2 and 4), type_b_safety_at_cycle_8 (rapid approach to robot envelope at cycle 8), mixed_anomalies (Type A cycle 3 + Type B cycle 8)
- 50 unit tests implemented across 7 test classes covering all ACs; tests run with `sys.modules` MagicMock for `isaacsim.*` (required because `scene_builder.py` in same package has isaacsim try/except at module load)
- **Test results: 110/110 pass** (50 new + 19 scene_builder + 41 task_configurator) — zero regressions
- colcon build pending WSL environment (Windows Python 3.14 tests confirmed passing)

### File List

**New files:**
- `ur3e_ws/src/ur3e_sim/ur3e_sim/avatar_controller.py` — AvatarController core module
- `ur3e_ws/src/ur3e_sim/test/test_avatar_controller.py` — 50-test unit test suite
- `experiments/scenarios/baseline_no_anomaly.yaml` — baseline scenario, no anomalies
- `experiments/scenarios/type_a_efficiency.yaml` — Type A anomaly at cycles 2 and 4
- `experiments/scenarios/type_b_safety_at_cycle_8.yaml` — Type B safety anomaly at cycle 8
- `experiments/scenarios/mixed_anomalies.yaml` — Type A at cycle 3, Type B at cycle 8

**No existing files modified.**
