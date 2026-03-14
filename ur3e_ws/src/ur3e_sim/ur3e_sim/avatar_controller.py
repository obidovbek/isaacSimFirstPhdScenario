"""
YAML-based avatar trajectory controller for the UR3e assembly cell.
Zero ROS2 and Isaac Sim imports — computes hand positions only.
The caller (sim_bridge_node.py, Story 2.5) applies positions to SingleXFormPrim.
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

    step: int              # simulation step index within cycle (0-based)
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
    loop_duration_steps: int = 120   # steps per cycle; at 60 Hz -> 2 s/cycle
    waypoints: List[Waypoint] = field(default_factory=list)
    anomaly_events: List[AnomalyEvent] = field(default_factory=list)


class AvatarController:
    """
    Drives the human avatar hand along a scripted trajectory.

    Computes hand position from scenario YAML waypoints.  Does NOT call
    any Isaac Sim API — the caller (``sim_bridge_node.py``, Story 2.5) applies
    the returned position to the ``SingleXFormPrim`` in the scene.

    Usage::

        controller = AvatarController()
        scenario = controller.load_scenario(
            "experiments/scenarios/type_b_safety_at_cycle_8.yaml"
        )
        # In the simulation loop:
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
        Return the target hand position ``[x, y, z]`` for the given step.

        Priority (highest first):

        1. Interactive override (``set_interactive_override``) — developer FR4 mode
        2. Anomaly trajectory override, if active for this cycle+step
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
                override_step = step_in_cycle - event.start_step
                return self._interpolate(event.trajectory_override, override_step)

        # Baseline trajectory
        return self._interpolate(self._scenario.waypoints, step_in_cycle)

    def get_anomaly_events_for_cycle(self, cycle: int) -> List[dict]:
        """Return anomaly event dicts for the given cycle (empty list if none)."""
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
                    last_override_step = (
                        event.start_step + event.trajectory_override[-1].step
                    )
                    if step_in_cycle <= last_override_step:
                        return True
        return False

    def reset(self) -> None:
        """
        Clear per-run state.

        The loaded scenario persists for the next run.
        The interactive override is cleared so scripted trajectory resumes.
        """
        self._interactive_override = None

    def set_interactive_override(self, position: List[float]) -> None:
        """FR4: manually set avatar hand position, overriding the scripted trajectory."""
        self._interactive_override = np.array(position, dtype=float)

    def clear_interactive_override(self) -> None:
        """Disable interactive override; scripted trajectory resumes."""
        self._interactive_override = None

    # ------------------------------------------------------------------
    # Validation and parsing
    # ------------------------------------------------------------------

    def validate(self, data: dict) -> None:
        """Validate raw YAML dict; raise ``ValueError`` with a descriptive message."""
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
                "scenario.name is required and must be a non-empty string. "
                f"Got: {name!r}"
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
        """Convert a validated YAML dict to a ScenarioConfig."""
        scenario_section = data["scenario"]
        trajectory_section = data.get("trajectory", {})

        raw_waypoints = trajectory_section.get("waypoints", [])
        waypoints = [
            Waypoint(
                step=int(wp[0]),
                position=[float(wp[1]), float(wp[2]), float(wp[3])],
            )
            for wp in raw_waypoints
        ]

        raw_events = data.get("anomaly_events") or []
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

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _interpolate(self, waypoints: List[Waypoint], step: int) -> np.ndarray:
        """
        Linearly interpolate between waypoints at the given step.
        Clamps to first/last waypoint when step is outside the range.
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
