# Story 1.4: Create Skeleton Launch Files and Parameter Configs

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want skeleton launch files in ur3e_bringup for the three comparison approaches and basic parameter YAML files,
So that I have the launch infrastructure ready as pipeline components are developed.

## Acceptance Criteria

1. **Given** ur3e_bringup package exists in the workspace
   **When** the launch files and parameter configs are created
   **Then** `full_pipeline.launch.py` exists with placeholder node declarations for all pipeline nodes

2. **And** `pure_ml.launch.py` exists configured to skip Maude verification

3. **And** `conservative_iso.launch.py` exists configured to skip AI nodes

4. **And** `sim_only.launch.py` exists for Isaac Sim testing without the pipeline

5. **And** `dashboard_only.launch.py` exists for dashboard development

6. **And** `config/ur3e_params.yaml` contains UR3e joint limits, velocity limits, and workspace boundaries

7. **And** `config/iso_params.yaml` contains ISO/TS 15066 parameters (max human acceleration 3.0 m/s², reaction time)

8. **And** `config/pipeline_params.yaml` contains Maude timeout (500ms), dashboard update rate (5Hz), and logging flush interval (5s)

9. **And** `colcon build --packages-select ur3e_bringup` succeeds

10. **And** `ros2 launch ur3e_bringup full_pipeline.launch.py` runs without errors (even though no real nodes exist yet — placeholders must be valid Python)

## Tasks / Subtasks

- [x] Task 1: Fix `setup.py` to install launch and config files (AC: #9, #10)
  - [x] 1.1: Add `import os` and `from glob import glob` to `setup.py`
  - [x] 1.2: Add `data_files` entries for launch/ and config/ directories
  - [x] 1.3: Build `ur3e_bringup` alone to confirm setup.py changes work: `colcon build --packages-select ur3e_bringup`
- [x] Task 2: Create 5 skeleton launch files in `ur3e_ws/src/ur3e_bringup/launch/` (AC: #1–5)
  - [x] 2.1: Create `full_pipeline.launch.py` with placeholders for all pipeline nodes
  - [x] 2.2: Create `pure_ml.launch.py` (skips Maude verification node)
  - [x] 2.3: Create `conservative_iso.launch.py` (skips AI anomaly detection and recovery nodes)
  - [x] 2.4: Create `sim_only.launch.py` (only Isaac Sim bridge node)
  - [x] 2.5: Create `dashboard_only.launch.py` (only dashboard node)
- [x] Task 3: Create 3 parameter YAML files in `ur3e_ws/src/ur3e_bringup/config/` (AC: #6–8)
  - [x] 3.1: Create `ur3e_params.yaml` with UR3e joint limits, velocity limits, workspace boundaries
  - [x] 3.2: Create `iso_params.yaml` with ISO/TS 15066 safety parameters
  - [x] 3.3: Create `pipeline_params.yaml` with Maude timeout, dashboard rate, logging interval
- [x] Task 4: Build and verify (AC: #9, #10)
  - [x] 4.1: `colcon build --packages-select ur3e_bringup` — must succeed with zero errors
  - [x] 4.2: `source install/setup.bash`
  - [x] 4.3: Verify launch files are installed: `ros2 pkg prefix ur3e_bringup` and check share/ directory
  - [x] 4.4: Test launch command executes without Python errors: `ros2 launch ur3e_bringup sim_only.launch.py` (Ctrl+C to stop)
- [x] Task 5: Regression check (AC: all)
  - [x] 5.1: Confirm 18 ur3e_msgs tests still pass
  - [x] 5.2: Confirm 65 workspace initialization tests still pass

## Dev Notes

### Previous Story Context (Stories 1.1–1.3)

- **Environment:** WSL2 Ubuntu 22.04 — all colcon/ros2 commands run in WSL, not Windows
- **Clock skew warnings** in WSL: harmless, ignore
- `ur3e_bringup` was created as `ament_python` with `launch/` and `config/` directories (both empty)
- `package.xml` currently has only `rclpy` as dependency — may need `launch` and `launch_ros` added
- Baseline tests: 18 ur3e_msgs tests + 65 workspace tests — must not regress
- All ur3e_msgs message/service types fully functional and importable

### Critical: `setup.py` `data_files` Fix

**This is the #1 pitfall for ament_python packages with launch files.** By default, `colcon build` does NOT install the `launch/` and `config/` directories. Without `data_files`, `ros2 launch ur3e_bringup full_pipeline.launch.py` will say the package is not found.

The generated `setup.py` from `ros2 pkg create` has a minimal `data_files`. Replace it with:

```python
import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'ur3e_bringup'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
        (os.path.join('share', package_name, 'config'),
            glob(os.path.join('config', '*.yaml'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Bekzod',
    maintainer_email='bekzod@todo.todo',
    description='Launch files and parameter configs for UR3eTestCase',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [],
    },
)
```

### `package.xml` Dependencies

Add `launch` and `launch_ros` as exec dependencies (needed for the Python launch API):

```xml
<exec_depend>launch</exec_depend>
<exec_depend>launch_ros</exec_depend>
```

### Launch File Templates

**All launch files use ROS2 Python launch API (ROS2 Humble standard).**

**`full_pipeline.launch.py`** — all pipeline nodes as placeholders:
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """Full neuro-symbolic pipeline: Sim + AI + Maude + Control + Dashboard."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),

        # TODO Epic 5: AI perception
        # Node(package='ur3e_ai', executable='perception_node', name='ai_perception'),

        # TODO Epic 5: AI anomaly detection
        # Node(package='ur3e_ai', executable='anomaly_node', name='ai_anomaly'),

        # TODO Epic 6: AI recovery generation
        # Node(package='ur3e_ai', executable='recovery_node', name='ai_recovery'),

        # TODO Epic 4: Maude formal verification service
        # Node(package='ur3e_maude', executable='verification_node', name='maude_verifier'),

        # TODO Epic 3: Safety controller
        # Node(package='ur3e_control', executable='controller_node', name='safety_controller'),

        # TODO Epic 7: Dashboard
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
```

**`pure_ml.launch.py`** — skips Maude (pure ML control):
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """Pure ML baseline: Sim + AI (no Maude verification)."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),

        # TODO Epic 5: AI perception
        # Node(package='ur3e_ai', executable='perception_node', name='ai_perception'),

        # TODO Epic 5: AI anomaly detection
        # Node(package='ur3e_ai', executable='anomaly_node', name='ai_anomaly'),

        # TODO Epic 6: AI recovery generation (direct, no Maude)
        # Node(package='ur3e_ai', executable='recovery_node', name='ai_recovery'),

        # NOTE: Maude verification node intentionally excluded for pure ML baseline
        # TODO Epic 3: Safety controller (bypass_maude mode)
        # Node(package='ur3e_control', executable='controller_node', name='safety_controller',
        #      parameters=[{'bypass_maude': True}]),

        # TODO Epic 7: Dashboard
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
```

**`conservative_iso.launch.py`** — skips AI (ISO-only control):
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """Conservative ISO baseline: Sim + fixed ISO/TS 15066 rules only (no AI)."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),

        # NOTE: AI perception, anomaly, recovery nodes intentionally excluded
        # TODO Epic 3: Safety controller (iso_only mode)
        # Node(package='ur3e_control', executable='controller_node', name='safety_controller',
        #      parameters=[{'mode': 'iso_only'}]),

        # TODO Epic 7: Dashboard
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
```

**`sim_only.launch.py`** — Isaac Sim only:
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """Simulation only: Isaac Sim bridge for scene testing."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),
    ])
```

**`dashboard_only.launch.py`** — dashboard only:
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """Dashboard only: for UI development against pre-recorded ROS2 bags."""
    return LaunchDescription([
        # TODO Epic 7: Dashboard node
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
```

### Parameter YAML File Content

**`config/ur3e_params.yaml`** — UR3e robot parameters:
```yaml
# UR3e Robot Parameters
# Source: Universal Robots UR3e Technical Specifications
ur3e:
  # Joint limits (radians) - all 6 joints have ±2π range
  joint_limits:
    shoulder_pan:   {min: -6.2832, max: 6.2832}   # ±360°
    shoulder_lift:  {min: -6.2832, max: 6.2832}
    elbow:          {min: -6.2832, max: 6.2832}
    wrist_1:        {min: -6.2832, max: 6.2832}
    wrist_2:        {min: -6.2832, max: 6.2832}
    wrist_3:        {min: -6.2832, max: 6.2832}

  # Velocity limits (rad/s) - UR3e max is π rad/s ≈ 180°/s per joint
  velocity_limits:
    max_joint_velocity: 3.1416       # π rad/s
    collaborative_max:  0.5236       # π/6 rad/s ≈ 30°/s (ISO/TS 15066 SSM limit)

  # Workspace boundaries (meters, relative to robot base)
  workspace:
    reach_radius: 0.5               # UR3e max reach: 500mm
    min_height: -0.15               # Below table surface
    max_height: 0.75                # Max working height

  # Physical properties
  payload_kg: 3.0                   # Max payload
  weight_kg: 11.2                   # Robot arm weight
```

**`config/iso_params.yaml`** — ISO/TS 15066 safety parameters:
```yaml
# ISO/TS 15066:2016 Safety Parameters
# Section 5.5.4 - Speed and Separation Monitoring (SSM)
iso_ts_15066:
  # Human biomechanical limits
  human:
    max_acceleration_ms2: 3.0       # Max human hand acceleration (m/s²)
    reaction_time_s: 0.5            # Operator reaction time (s)
    min_separation_m: 0.1           # Minimum safe separation distance (m)

  # Speed and Separation Monitoring (SSM)
  ssm:
    # Protective separation distance formula: Sp = (v_h + v_r) * T_r + C
    # C = minimum separation constant
    separation_constant_m: 0.1     # C in SSM formula (m)
    safety_factor: 1.5              # Additional safety margin multiplier

  # Power and Force Limiting (PFL) - for contact scenarios
  pfl:
    max_contact_force_n: 65.0       # Transient contact (N) - ISO/TS 15066 Table A.2
    max_static_force_n: 25.0        # Quasi-static contact (N)
    max_pressure_n_cm2: 110.0       # Max contact pressure (N/cm²)
```

**`config/pipeline_params.yaml`** — neuro-symbolic pipeline parameters:
```yaml
# UR3eTestCase Pipeline Parameters
pipeline:
  # Maude formal verification
  maude:
    timeout_ms: 500                 # Hard timeout for verification (500ms)
    soft_timeout_ms: 200            # Target latency (200ms)
    retry_count: 1                  # Retries before fallback
    spec_directory: "maude_specs/"  # Path to .maude spec files

  # Dashboard
  dashboard:
    update_rate_hz: 5.0             # Real-time panel refresh rate
    host: "localhost"
    port: 8050                      # Plotly Dash default port

  # Metrics and logging
  logging:
    flush_interval_s: 5.0           # CSV/JSON write flush interval
    metrics_dir: "experiments/results/"
    bags_dir: "experiments/bags/"

  # Anomaly detection thresholds (initial defaults, overridable per experiment)
  anomaly:
    type_a_velocity_threshold: 0.05  # Unnecessary deceleration threshold (m/s)
    type_b_proximity_threshold: 0.3  # Unsafe proximity threshold (m)
    baseline_window_cycles: 10       # Cycles needed to build baseline model
```

### Three-Way Comparison Architecture Reference

The three launch files implement the paper's experimental comparison:

| Launch File | Approach | AI Nodes | Maude | Use Case |
|---|---|---|---|---|
| `full_pipeline.launch.py` | **Neuro-Symbolic** | ✓ | ✓ | Primary research contribution |
| `pure_ml.launch.py` | **Pure ML** | ✓ | ✗ | Baseline: AI without formal verification |
| `conservative_iso.launch.py` | **Conservative ISO** | ✗ | ✗ | Baseline: fixed ISO/TS 15066 rules only |
| `sim_only.launch.py` | Sim only | ✗ | ✗ | Scene development/testing |
| `dashboard_only.launch.py` | Dashboard only | ✗ | ✗ | UI development |

### What NOT To Do

- **DO NOT** add any actual node implementations — this story creates only skeleton launch files with commented-out nodes
- **DO NOT** use `ament_cmake` patterns (CMakeLists install commands) — ur3e_bringup is ament_python, use setup.py `data_files`
- **DO NOT** add Isaac Sim-specific imports to launch files — those are deferred to Epic 2
- **DO NOT** create `launch/__init__.py` — Python launch files are not Python packages, they don't need `__init__.py`
- **DO NOT** run `colcon build` for all packages — just `--packages-select ur3e_bringup`

### Build and Verify Commands (WSL)

```bash
cd ur3e_ws
colcon build --packages-select ur3e_bringup
source install/setup.bash

# Verify launch files are installed
ls $(ros2 pkg prefix ur3e_bringup)/share/ur3e_bringup/launch/
# Expected: conservative_iso.launch.py  dashboard_only.launch.py
#           full_pipeline.launch.py  pure_ml.launch.py  sim_only.launch.py

# Verify config files are installed
ls $(ros2 pkg prefix ur3e_bringup)/share/ur3e_bringup/config/
# Expected: iso_params.yaml  pipeline_params.yaml  ur3e_params.yaml

# Test one launch file executes (no real nodes yet, so it just starts and waits)
ros2 launch ur3e_bringup sim_only.launch.py
# Ctrl+C after confirming no errors
```

### Project Structure Notes

Files to create/modify in this story:
```
ur3e_ws/
  src/
    ur3e_bringup/
      setup.py                              ← MODIFY (add data_files for launch/ and config/)
      package.xml                           ← MODIFY (add launch, launch_ros exec depends)
      launch/                               ← Already exists (empty from Story 1.1)
        full_pipeline.launch.py             ← CREATE
        pure_ml.launch.py                   ← CREATE
        conservative_iso.launch.py          ← CREATE
        sim_only.launch.py                  ← CREATE
        dashboard_only.launch.py            ← CREATE
      config/                               ← Already exists (empty from Story 1.1)
        ur3e_params.yaml                    ← CREATE
        iso_params.yaml                     ← CREATE
        pipeline_params.yaml                ← CREATE
```

Do NOT touch:
- Any `ur3e_msgs/` files — message contracts complete
- Any other package's `setup.py` or `package.xml`
- `test_workspace_initialization.py` or `test_message_types.py`

### References

- [Source: epics.md#Story 1.4: Create Skeleton Launch Files and Parameter Configs]
- [Source: architecture.md#Workspace Layout]
- [Source: architecture.md#ROS2 Naming Conventions]
- [Source: architecture.md#Enforcement Guidelines]
- [Source: prd.md#Non-Functional Requirements - Integration]
- [Source: Story 1.1 Completion Notes — ur3e_bringup structure, launch/ config/ dirs]
- [Source: Story 1.2 Completion Notes — data_files pattern for ament_python]
- [Source: ROS2 Humble - Creating launch files](https://docs.ros.org/en/humble/Tutorials/Intermediate/Launch/Creating-Launch-Files.html)

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

N/A

### Completion Notes List

✅ **Story 1.4 Implementation Completed**

- **Task 1:** Updated `setup.py` with `import os`, `from glob import glob`, and `data_files` for `launch/*launch.[pxy][yma]*` and `config/*.yaml`. Updated `package.xml` with `exec_depend` for `launch` and `launch_ros`. Build with `colcon build --packages-select ur3e_bringup` succeeded.
- **Task 2:** Created 5 skeleton launch files using ROS2 Python launch API: `full_pipeline.launch.py` (placeholders for Sim, AI perception/anomaly/recovery, Maude verifier, safety controller, dashboard), `pure_ml.launch.py` (skips Maude), `conservative_iso.launch.py` (skips AI nodes), `sim_only.launch.py` (Isaac Sim bridge only), `dashboard_only.launch.py` (dashboard only). All nodes commented out as placeholders.
- **Task 3:** Created `ur3e_params.yaml` (joint limits ±2π, velocity limits, workspace reach/height, payload), `iso_params.yaml` (human max_acceleration_ms2: 3.0, reaction_time_s, SSM and PFL params), `pipeline_params.yaml` (maude timeout_ms: 500, dashboard update_rate_hz: 5.0, logging flush_interval_s: 5.0, anomaly thresholds).
- **Task 4:** Build succeeded; launch and config files verified in install share directory; `ros2 launch ur3e_bringup sim_only.launch.py` and `full_pipeline.launch.py` run without Python errors.
- **Task 5:** 18 ur3e_msgs tests and 65 workspace initialization tests all pass.

### File List

**New files:**
- ur3e_ws/src/ur3e_bringup/launch/full_pipeline.launch.py
- ur3e_ws/src/ur3e_bringup/launch/pure_ml.launch.py
- ur3e_ws/src/ur3e_bringup/launch/conservative_iso.launch.py
- ur3e_ws/src/ur3e_bringup/launch/sim_only.launch.py
- ur3e_ws/src/ur3e_bringup/launch/dashboard_only.launch.py
- ur3e_ws/src/ur3e_bringup/config/ur3e_params.yaml
- ur3e_ws/src/ur3e_bringup/config/iso_params.yaml
- ur3e_ws/src/ur3e_bringup/config/pipeline_params.yaml

**Modified files:**
- ur3e_ws/src/ur3e_bringup/setup.py (data_files for launch and config, os/glob)
- ur3e_ws/src/ur3e_bringup/package.xml (exec_depend launch, launch_ros)
