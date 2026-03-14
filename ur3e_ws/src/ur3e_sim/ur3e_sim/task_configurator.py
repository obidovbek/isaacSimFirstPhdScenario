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

    Usage::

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
        Validate raw YAML data dict.

        Raises ``ValueError`` with a descriptive message on the first
        validation failure encountered.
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
                f"task.workpiece_type {wtype!r} is not valid. "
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
