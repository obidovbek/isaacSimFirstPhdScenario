---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
lastStep: 8
status: 'complete'
completedAt: '2026-03-08'
inputDocuments: [prd.md, product-brief-UR3eTestCase-2026-03-05.md]
workflowType: 'architecture'
project_name: 'UR3eTestCase'
user_name: 'Bekzod'
date: '2026-03-08'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
39 FRs across 7 capability areas — Simulation Environment (5), AI Observation & Detection (5), AI Recovery Generation (5), Formal Verification (7), Robot Control & Safety (4), Experiment Management (5), Monitoring & Dashboard (3), Data & Reporting (5). The heaviest architectural area is Formal Verification (FR16-FR22) with 7 requirements including in-framework Maude editing (FR21) and comprehensive verification logging (FR22).

**Non-Functional Requirements:**
19 NFRs across 4 categories — Performance (6), Reliability & Safety (5), Integration (4), Reproducibility (4). The architecture is primarily shaped by: real-time pipeline latency budget of 800ms (NFR4), Maude verification within 200ms target / 500ms hard timeout (NFR1-2), zero collision guarantee through fallback chains (NFR7), and 6GB VRAM constraint (NFR15).

**Scale & Complexity:**

- Primary domain: Cyber-physical robotics (ROS2 distributed system)
- Complexity level: High — safety-critical with formal verification
- Estimated architectural components: 10+ (7 ROS2 nodes, Isaac Sim integration, Maude verification service, dashboard, metrics infrastructure)

### Technical Constraints & Dependencies

- **Language:** Python (all components) — simplifies integration but requires attention to real-time performance
- **Middleware:** ROS2 — dictates inter-component communication patterns (topics for streaming data, services for request-response like Maude verification)
- **Simulation:** NVIDIA Isaac Sim with isaac_ros_bridge — constrains sensor data formats and robot control interfaces
- **Formal Verification:** Maude 3.x — external process, stateless verification, requires serialization/deserialization layer
- **Hardware:** 6GB VRAM budget forces lightweight AI models and potential headless Isaac Sim operation
- **Phase 2 portability:** Architecture must support swapping Isaac Sim for real UR3e driver (ur_robot_driver) without pipeline changes

### Cross-Cutting Concerns Identified

1. **Safety State Machine** — Collaborative Working / Human Safety Hold / Recovery Execution states affect robot controller, Maude verification, AI pipeline, and fallback logic simultaneously
2. **Fallback Chain** — Multiple independent failure triggers (AI crash, Maude timeout, ROS2 node death) must all route to the same safe conservative ISO behavior
3. **Metrics & Observability** — Every component must publish to the metrics pipeline; dashboard consumes aggregated data in real-time
4. **Experiment Reproducibility** — Configuration management, deterministic seeding, and versioning cut across all components
5. **VRAM Resource Sharing** — Isaac Sim and AI models compete for the same 6GB GPU memory; architecture must manage this constraint

## Starter Template Evaluation

### Primary Technology Domain

ROS2-based cyber-physical robotics system. No web/mobile starter template applies. The "starter" is the ROS2 colcon workspace structure with package conventions.

### Technology Stack Decisions

- **ROS2 Distribution:** Humble Hawksbill (LTS)
- **Build System:** colcon
- **Python Version:** 3.10+ (Humble default); Isaac Sim 5.1.0 uses Python 3.11 internally
- **Simulation:** NVIDIA Isaac Sim 5.1.0 with isaacsim.ros2.bridge
- **Formal Verification:** Maude 3.x
- **Testing:** pytest + launch_testing (ROS2 integration)
- **Linting:** ruff + mypy
- **Configuration:** YAML (ROS2 parameters + experiment configs)

### Selected Structure: Multi-Package Colcon Workspace

**Rationale:** 8 ROS2 packages balancing modularity with solo-researcher manageability. Each package has clear FR ownership, independent testing, and minimal cross-dependencies through the shared `ur3e_msgs` package.

### Package Architecture

| Package | Responsibility | Dependencies |
|---|---|---|
| `ur3e_msgs` | Custom message/service type definitions | rclpy (base only) |
| `ur3e_sim` | Isaac Sim scene, camera, avatar, ROS2 bridge | ur3e_msgs, isaac_ros |
| `ur3e_ai` | Perception, anomaly detection, recovery generation | ur3e_msgs, PyTorch/OpenCV |
| `ur3e_maude` | Maude subprocess wrapper, ROS2 verification service | ur3e_msgs, Maude 3.x |
| `ur3e_control` | Safety state machine, robot command execution, fallback | ur3e_msgs |
| `ur3e_experiment` | Config loading, three-way comparison, batch orchestration | ur3e_msgs |
| `ur3e_dashboard` | Real-time monitoring, metrics logging, CSV/JSON export | ur3e_msgs |
| `ur3e_bringup` | Launch files, parameter YAML, experiment configs | All packages |

### Workspace Layout

```
ur3e_ws/
  src/
    ur3e_msgs/          # Message/service definitions
    ur3e_sim/           # Isaac Sim integration
    ur3e_ai/            # AI pipeline (perception + anomaly + recovery)
    ur3e_maude/         # Formal verification service
    ur3e_control/       # Robot controller + safety state machine
    ur3e_experiment/    # Experiment management
    ur3e_dashboard/     # Monitoring + metrics
    ur3e_bringup/       # Launch files + configs
  maude_specs/          # Maude .maude specification files (outside ROS2)
  experiments/          # Experiment configs + results (YAML, CSV, JSON)
  docs/                 # Documentation
```

### Initialization Command

```bash
mkdir -p ur3e_ws/src
cd ur3e_ws/src
ros2 pkg create ur3e_msgs --build-type ament_python
ros2 pkg create ur3e_sim --build-type ament_python --dependencies rclpy ur3e_msgs
ros2 pkg create ur3e_ai --build-type ament_python --dependencies rclpy ur3e_msgs
ros2 pkg create ur3e_maude --build-type ament_python --dependencies rclpy ur3e_msgs
ros2 pkg create ur3e_control --build-type ament_python --dependencies rclpy ur3e_msgs
ros2 pkg create ur3e_experiment --build-type ament_python --dependencies rclpy ur3e_msgs
ros2 pkg create ur3e_dashboard --build-type ament_python --dependencies rclpy ur3e_msgs
ros2 pkg create ur3e_bringup --build-type ament_python --dependencies rclpy
mkdir -p ../maude_specs ../experiments
```

**Note:** Project initialization using these commands should be the first implementation story.

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
1. ROS2 communication patterns (topics/services/QoS) — defines all inter-component contracts
2. Isaac Sim programmatic scene creation via Python API — determines simulation infrastructure
3. Safety state machine design — affects every component's failure handling
4. Maude interface protocol — defines the formal verification integration

**Important Decisions (Shape Architecture):**
5. AI model choices (MediaPipe, LSTM, optimization-based recovery) — MVP simplicity
6. File-based storage strategy — experiment reproducibility
7. Dashboard technology (Plotly Dash) — monitoring capability

**Deferred Decisions (Post-MVP):**
- Advanced AI models (diffusion models, learned recovery generation) — Phase 2
- Real UR3e driver integration details — Phase 2
- OpenVLA voice command integration — Phase 2
- Per-operator adaptation model architecture — Phase 2

### Isaac Sim Scene Architecture

All scenes created programmatically via Python (`isaacsim.core.api` API), not GUI drag-and-drop.

| Component | Approach | Rationale |
|---|---|---|
| Scene creation | Python API (`isaacsim.core.api`) | Reproducible, parameterized, git-versioned |
| Task definition | YAML config files → Python scene builder | Switch tasks without code changes |
| Avatar trajectories | Python scripting via config | Reproducible anomaly injection (FR3) |
| Camera setup | Programmatic placement + ROS2 publish | Consistent camera position across runs |
| Scene reset | Python API reset between cycles | Batch experiments without restart |
| Robot control | Isaac Sim `SingleArticulation` + `ArticulationController` via ROS2 bridge | Standard approach for sim-to-real portability |

### Isaac Sim 5.1.0 API Compatibility Notes

**MANDATORY reading for every agent implementing any `ur3e_sim` story.**

Isaac Sim 5.1.0 introduced breaking API changes from 4.x. All `omni.isaac.*` namespaces were removed. The verified working imports (confirmed against real Isaac Sim 5.1.0 on this machine) are documented below. Using old `omni.isaac.*` imports will cause immediate `ImportError`.

#### Verified Working Import Table

| Purpose | Correct 5.1.0 Import | Common Wrong Import (4.x — DO NOT USE) |
|---|---|---|
| World management | `from isaacsim.core.api import World` | `from omni.isaac.core import World` |
| Robot articulation | `from isaacsim.core.prims import SingleArticulation` | `from omni.isaac.core.robots import Robot` |
| Transform placeholder | `from isaacsim.core.prims import SingleXFormPrim` | `from isaacsim.core.prims import XformPrim` (class does not exist in 5.x) |
| Static geometry | `from isaacsim.core.api.objects import FixedCuboid, DynamicCuboid` | `from omni.isaac.core.objects import ...` |
| Camera sensor | `from isaacsim.sensors.camera import Camera` | `from omni.isaac.sensor import Camera` |
| Asset root path | `from isaacsim.storage.native import get_assets_root_path` | `from omni.isaac.core.utils.nucleus import get_assets_root_path` |
| Stage reference load | `from isaacsim.core.utils.stage import add_reference_to_stage` | `from omni.isaac.core.utils.stage import add_reference_to_stage` |
| Articulation controller | `from isaacsim.core.api.controllers import ArticulationController` | `from omni.isaac.core.controllers import ArticulationController` |
| ROS2 bridge extension | `isaacsim.ros2.bridge` (enable via extension manager) | `omni.isaac.ros2_bridge` |
| Simulation entry point | `from isaacsim import SimulationApp` | `from omni.isaac.kit import SimulationApp` |

#### Critical Robot Loading Pattern (Isaac Sim 5.x)

`SingleArticulation` does **not** accept a `usd_path` constructor argument in 5.x. The USD must be added to the stage first:

```python
# CORRECT (verified working in 5.1.0)
from isaacsim.core.utils.stage import add_reference_to_stage
from isaacsim.core.prims import SingleArticulation

add_reference_to_stage(usd_path=resolved_path, prim_path="/World/UR3e")
robot = world.scene.add(SingleArticulation(
    prim_path="/World/UR3e", name="ur3e",
    position=np.array([0.0, 0.0, 0.0]),
))

# WRONG — raises TypeError in 5.x
robot = world.scene.add(SingleArticulation(
    prim_path="/World/UR3e", usd_path="...", name="ur3e",
))
```

#### Asset Root Resolution (Verified on This Machine)

```python
from isaacsim.storage.native import get_assets_root_path

# Returns: https://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/Isaac/5.1
assets_root = get_assets_root_path()
ur3e_usd = assets_root + "/Isaac/Robots/UniversalRobots/ur3e/ur3e.usd"
```

#### Camera Is Not a SceneObject in 5.x

`Camera` cannot be passed to `world.scene.add()`. Use direct instantiation:

```python
from isaacsim.sensors.camera import Camera

camera = Camera(
    prim_path="/World/OverheadCamera",
    position=np.array([0.3, 0.0, 1.5]),
    resolution=(640, 480),
)
try:
    camera = world.scene.add(camera)   # may succeed in some 5.x sub-versions
except TypeError:
    camera.initialize()                 # fallback if Camera is not a SceneObject
```

#### Floor — Use FixedCuboid Slab, Not Infinite Ground Plane

`world.scene.add_default_ground_plane()` creates an infinite physics plane at z=0. When robot/workbench geometry also starts at z=0, PhysX creates degenerate contacts causing visual clipping. Use a finite `FixedCuboid` slab instead:

```python
# Top face at z=0, bottom face at z=-floor_thickness
world.scene.add(FixedCuboid(
    prim_path="/World/Room/Floor",
    position=np.array([0.0, 0.0, -floor_thickness / 2]),
    scale=np.array([room_width, room_depth, floor_thickness]),
    color=np.array([0.28, 0.28, 0.30]),
))
```

#### Lighting — Required for RTX Renderer

Isaac Sim's RTX renderer renders black during `world.play()` if no explicit lights exist. Always add lights using `pxr.UsdLux` (available inside Isaac Sim's embedded Python):

```python
import omni.usd
from pxr import UsdLux, UsdGeom, Gf

stage = omni.usd.get_context().get_stage()
dome = UsdLux.DomeLight.Define(stage, "/World/Lights/DomeLight")
dome.CreateIntensityAttr(800.0)
key = UsdLux.DistantLight.Define(stage, "/World/Lights/KeyLight")
key.CreateIntensityAttr(4000.0)
UsdGeom.Xformable(key).AddRotateXYZOp().Set(Gf.Vec3f(-60.0, 30.0, 0.0))
```

#### Unit Test Mock List — Must Include All Modules

Tests run outside Isaac Sim with `sys.modules` mocking. Include **every** module that appears in any `try/except` import block, including their parents:

```python
for mod in [
    'isaacsim', 'isaacsim.core', 'isaacsim.core.api', 'isaacsim.core.api.objects',
    'isaacsim.core.prims', 'isaacsim.core.utils', 'isaacsim.core.utils.stage',
    'isaacsim.storage', 'isaacsim.storage.native',
    'isaacsim.sensors', 'isaacsim.sensors.camera',
    'omni', 'omni.usd',   # for _add_lighting() using pxr/UsdLux
    'pxr',                 # for pxr.UsdLux, pxr.UsdGeom, pxr.Gf
]:
    sys.modules[mod] = MagicMock()
```

#### Correct Build Order (Isaac Sim 5.1.0 Standalone)

```python
from isaacsim import SimulationApp
simulation_app = SimulationApp({"headless": args.headless})

# carb is available after SimulationApp
import carb
# configure asset root if needed...

from isaacsim.core.api import World
world = World(physics_dt=1/60, rendering_dt=1/60, stage_units_in_meters=1.0)

builder = SceneBuilder(config)
builder.build(world)   # add ALL prims to stage BEFORE reset
world.reset()          # reset initialises physics on all prims already in stage
world.play()

while simulation_app.is_running():
    world.step(render=not args.headless)

simulation_app.close()
```

**Wrong order (common mistake):** calling `world.reset()` before `builder.build()` means prims added after reset are not initialized by physics until the next reset.

### ROS2 Communication Patterns

| Communication Path | Pattern | QoS |
|---|---|---|
| Camera frames → AI | Topic (sensor_msgs/Image) | BEST_EFFORT, VOLATILE |
| Hand state → Anomaly detection + Dashboard | Topic (HandState) | BEST_EFFORT, VOLATILE |
| Anomaly events → Recovery + Dashboard | Topic (AnomalyEvent) | RELIABLE, VOLATILE |
| Recovery proposal → Maude | Service (VerifyRecovery) | N/A (request-response) |
| Verified command → Robot controller | Topic (JointTrajectory) | RELIABLE, TRANSIENT_LOCAL |
| Safety state → All nodes | Topic (SafetyState) | RELIABLE, TRANSIENT_LOCAL |
| Experiment control | Service (ExperimentControl) | N/A (request-response) |
| Metrics → Dashboard | Topic (MetricEvent) | RELIABLE, VOLATILE |

### Custom Message & Service Types (ur3e_msgs)

- `HandState.msg` — position (x,y,z), velocity (vx,vy,vz), timestamp
- `AnomalyEvent.msg` — type (A/B), severity, hand_state, robot_state, timestamp
- `RecoveryProposal.msg` — waypoints[], velocities[], timestamps[], anomaly_ref
- `SafetyState.msg` — state enum (COLLABORATIVE/HOLD/RECOVERY/FALLBACK), reason, timestamp
- `MetricEvent.msg` — metric_name, value, component_source, timestamp
- `VerifyRecovery.srv` — request: RecoveryProposal; response: approved (bool), reason (string), latency_ms
- `ExperimentControl.srv` — request: command (START/STOP/CONFIGURE), config_path; response: success, message

### Data & Storage Architecture

File-based storage — no database required.

| Data Type | Format | Location |
|---|---|---|
| Experiment configs | YAML | `experiments/configs/` |
| Task definitions (scene setup) | YAML | `experiments/tasks/` |
| Avatar trajectory scripts | YAML | `experiments/scenarios/` |
| Maude specifications | `.maude` | `maude_specs/` |
| Experiment results (metrics) | CSV | `experiments/results/{run_id}/` |
| Verification logs | JSON | `experiments/results/{run_id}/` |
| Full experiment trace | JSON | `experiments/results/{run_id}/` |
| ROS2 bag recordings | `.db3` (rosbag2) | `experiments/bags/{run_id}/` |
| AI model weights | `.pt` (PyTorch) | `models/` |

**Run ID Convention:** `{task}_{approach}_{timestamp}` — e.g., `pcb_neurosymbolic_20260308_143022`

### AI Model Architecture (MVP)

MVP uses simple, reliable models. More sophisticated models deferred to Phase 2.

| Component | MVP Model | Rationale |
|---|---|---|
| Perception (hand tracking) | MediaPipe Hands | CPU-based, <10ms, 21 landmarks, preserves GPU VRAM for Isaac Sim |
| Anomaly detection | Lightweight LSTM | Small model (<50MB), learns movement patterns, fast inference (<5ms) |
| Recovery generation (Type A) | Trajectory optimization (scipy.optimize) | Rule-based + optimization, reliable structured output for Maude |
| Recovery generation (Type B) | Immediate protective hold + path replanning (OMPL) | Deterministic safety response, optimization for replanning |

**Training/Inference Separation:**
- Training: Offline, on lab workstation if needed, produces weights saved to `models/`
- Inference: Online within ROS2 nodes, loads pre-trained weights at startup
- No online training during experiments (simplifies reproducibility)

### Safety Architecture

**State Machine (owned by `ur3e_control`):**

```
COLLABORATIVE_WORKING ──► RECOVERY_EXECUTION ──► COLLABORATIVE_WORKING
         │                                              ▲
         │                                              │
         └──────► HUMAN_SAFETY_HOLD ────────────────────┘
         │
    Any failure
         │
         └──────► FALLBACK (conservative ISO, no AI)
```

**Fallback Triggers (NFR7-9):**
- Maude service unresponsive >500ms → FALLBACK
- AI node crash (ROS2 lifecycle state change) → FALLBACK
- Any pipeline ROS2 node crash → protective stop then FALLBACK
- Manual experimenter override → FALLBACK

**Maude Interface Protocol:**

| Decision | Choice | Rationale |
|---|---|---|
| Communication | Subprocess per verification | Stateless (FR20), simple, ~50ms overhead within 200ms budget |
| Input format | JSON → Maude term translation | Python serializes RecoveryProposal to JSON, wrapper translates to Maude syntax |
| Output parsing | Regex on Maude stdout | Parse for approved/rejected + reason |
| Crash handling (NFR13) | Try/except, 1 retry, then FALLBACK | Two consecutive failures trigger safe mode |
| Spec hot-reload (FR21) | File watcher on `maude_specs/` | Detect changes, validate syntax, reload on next call |

### Dashboard Architecture

**Technology:** Plotly Dash (Python-native web dashboard)

**Rationale:** Python-only (no JavaScript/frontend skills needed), real-time updates, rich charts, browser-based UI suitable for PhD presentations and demos.

**Dashboard Components (FR32-34):**
- Live anomaly count (Type A / Type B) per experiment
- Throughput percentage gauge (current vs. maximum)
- Maude verification decision log (scrolling table with approve/reject + reason)
- Safety state indicator (current state with color coding)
- Separation distance plot (real-time line chart)
- Verification latency histogram
- Experiment progress (cycle count, elapsed time)

**Integration:** `ur3e_dashboard` ROS2 node subscribes to all pipeline topics and bridges data to Dash via shared memory or internal queue.

### Cross-Component Dependencies

```
ur3e_sim ──publish──► ur3e_ai ──request──► ur3e_maude
                                               │
                                           response
                                               │
                        ur3e_control ◄─────────┘
                             │
                         publish (SafetyState)
                             │
                    ┌────────┼────────┐
                    ▼        ▼        ▼
              ur3e_sim  ur3e_ai  ur3e_dashboard

ur3e_experiment ──service──► all nodes (start/stop/configure)
ur3e_dashboard ◄──subscribe──► all topics (metrics, state, events)
ur3e_bringup ──launch──► all nodes
```

## Implementation Patterns & Consistency Rules

### Critical Conflict Points Identified

8 areas where different coding sessions could produce incompatible code: ROS2 naming, Python code style, ROS2 node lifecycle, error handling/logging, configuration structure, testing organization, data serialization, and import/dependency patterns.

### ROS2 Naming Conventions

**Node names:** `snake_case`, descriptive — `ai_perception_node`, `maude_verification_node`, `safety_controller_node`

**Topic names:** `/ur3e/{category}/{specific}`, all lowercase with underscores
- `/ur3e/perception/hand_state`
- `/ur3e/anomaly/event`
- `/ur3e/control/safety_state`
- `/ur3e/metrics/event`
- `/ur3e/control/joint_command`

**Service names:** `/ur3e/{package}/{action}`, verb-based
- `/ur3e/maude/verify_recovery`
- `/ur3e/experiment/control`

**Parameter names:** `snake_case`, grouped by function in YAML
```yaml
maude:
  timeout_ms: 500
  spec_directory: "maude_specs/"
  retry_count: 1
perception:
  camera_topic: "/ur3e/sim/camera/image"
  hand_model: "mediapipe"
```

### Python Code Conventions

- **Classes:** `PascalCase` — `AnomalyDetector`, `MaudeVerifier`, `SafetyStateMachine`
- **Functions/methods:** `snake_case` — `detect_anomaly()`, `verify_recovery()`, `publish_state()`
- **Constants:** `UPPER_SNAKE_CASE` — `MAX_VERIFICATION_TIMEOUT_MS = 500`
- **File naming:** `snake_case.py` — `anomaly_detector.py`, `maude_verifier.py`

**Module structure per package:**
```
ur3e_ai/
  ur3e_ai/
    __init__.py
    perception_node.py      # ROS2 node (entry point)
    anomaly_detector.py     # Core logic (no ROS2 dependency)
    recovery_generator.py   # Core logic (no ROS2 dependency)
    models/                 # ML model loading/inference
  test/
    test_anomaly_detector.py
    test_recovery_generator.py
  config/
    default_params.yaml
  setup.py
  package.xml
```

**Critical rule:** Separate ROS2 node wrappers (`*_node.py`) from core logic. Core logic classes have zero ROS2 imports — enables unit testing without ROS2 and supports Phase 2 portability.

### ROS2 Node Patterns

**All nodes use ROS2 Lifecycle (managed nodes):**
```python
from rclpy.lifecycle import Node as LifecycleNode

class PerceptionNode(LifecycleNode):
    def on_configure(self, state):  # Load params, create publishers/subscribers
    def on_activate(self, state):   # Start processing
    def on_deactivate(self, state): # Stop processing, safe state
    def on_cleanup(self, state):    # Release resources
    def on_shutdown(self, state):   # Final cleanup
```

Lifecycle nodes enable the fallback chain (NFR7-9). When a node transitions to inactive/error, `ur3e_control` detects it and triggers FALLBACK state.

**Callback pattern:** Lightweight callbacks that delegate to core logic
```python
def hand_state_callback(self, msg: HandState):
    anomaly = self.detector.check(msg)  # Core logic, no ROS2
    if anomaly:
        self.anomaly_pub.publish(anomaly.to_msg())
```

### Error Handling & Logging

**Use ROS2 logger with `[COMPONENT]` prefix:**
```python
self.get_logger().info(f"[ANOMALY] Type A detected: separation={dist:.3f}m")
self.get_logger().warn(f"[MAUDE] Verification timeout: {latency_ms}ms > {timeout}ms")
self.get_logger().error(f"[CONTROL] Fallback triggered: {reason}")
```

**Log level conventions:**
- `DEBUG` — data flow details (hand positions, waypoints)
- `INFO` — state transitions, anomaly events, verification results
- `WARN` — timeouts, retries, degraded performance
- `ERROR` — failures triggering fallback, crashes

**Error handling rule:** Never swallow exceptions — all errors must route to safe state
```python
try:
    result = self.maude.verify(proposal)
except MaudeTimeoutError:
    self.get_logger().warn("[MAUDE] Timeout, triggering fallback")
    self.publish_fallback()
except Exception as e:
    self.get_logger().error(f"[MAUDE] Unexpected error: {e}, triggering fallback")
    self.publish_fallback()
```

### Configuration File Structure

```yaml
# experiments/configs/experiment_001.yaml
experiment:
  name: "pcb_neurosymbolic_baseline"
  task: "pcb_insertion"
  approach: "neurosymbolic"  # or "pure_ml" or "conservative_iso"
  cycles: 50
  random_seed: 42

task_config: "experiments/tasks/pcb_insertion.yaml"
scenario_config: "experiments/scenarios/baseline_with_type_b_at_cycle_8.yaml"
maude_spec: "maude_specs/safety_envelope_v1.maude"
model_weights: "models/anomaly_lstm_v1.pt"
```

### Data Serialization Patterns

**Maude interface — JSON intermediate format:**
```json
{
  "proposal_id": "uuid",
  "waypoints": [[x1,y1,z1], [x2,y2,z2]],
  "velocities": [v1, v2],
  "timestamps": [t1, t2],
  "current_hand_state": {"position": [x,y,z], "velocity": [vx,vy,vz]},
  "current_robot_state": {"joint_positions": [j1,j2,j3,j4,j5,j6]}
}
```

**Metrics — consistent CSV columns:**
```
run_id,cycle,timestamp,metric_name,value,component
pcb_ns_001,8,1709912400.123,anomaly_detected,1,ur3e_ai
pcb_ns_001,8,1709912400.267,verification_latency_ms,142,ur3e_maude
```

### Testing Patterns

- **Test location:** `test/` directory within each package
- **Test naming:** `test_{module_name}.py`
- **Unit tests:** Core logic classes (no ROS2, no Isaac Sim) — `pytest`
- **Integration tests:** ROS2 node communication — `launch_testing`
- **System tests:** Full pipeline — `launch_testing` with mock Isaac Sim
- **Mock pattern:** Mock external boundaries (Isaac Sim, Maude subprocess), not internal logic

### Enforcement Guidelines

**All AI Agents MUST:**
1. Separate ROS2 node code from core logic (testability + portability)
2. Use lifecycle nodes for all pipeline components (fallback chain support)
3. Follow topic/service naming convention (`/ur3e/{category}/{specific}`)
4. Log with ROS2 logger using `[COMPONENT]` prefix
5. Never swallow exceptions — all errors route to safe state
6. Use YAML for configuration, JSON for data exchange, CSV for metrics

## Project Structure & Boundaries

### Complete Project Directory Structure

```
ur3e_ws/
├── src/
│   ├── ur3e_msgs/
│   │   ├── ur3e_msgs/
│   │   │   └── __init__.py
│   │   ├── msg/
│   │   │   ├── HandState.msg
│   │   │   ├── AnomalyEvent.msg
│   │   │   ├── RecoveryProposal.msg
│   │   │   ├── SafetyState.msg
│   │   │   └── MetricEvent.msg
│   │   ├── srv/
│   │   │   ├── VerifyRecovery.srv
│   │   │   └── ExperimentControl.srv
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   ├── ur3e_sim/
│   │   ├── ur3e_sim/
│   │   │   ├── __init__.py
│   │   │   ├── sim_bridge_node.py
│   │   │   ├── scene_builder.py
│   │   │   ├── task_configurator.py
│   │   │   ├── avatar_controller.py
│   │   │   ├── camera_publisher.py
│   │   │   └── scene_reset.py
│   │   ├── test/
│   │   │   ├── test_scene_builder.py
│   │   │   ├── test_task_configurator.py
│   │   │   └── test_avatar_controller.py
│   │   ├── config/
│   │   │   └── default_params.yaml
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   ├── ur3e_ai/
│   │   ├── ur3e_ai/
│   │   │   ├── __init__.py
│   │   │   ├── perception_node.py
│   │   │   ├── anomaly_node.py
│   │   │   ├── recovery_node.py
│   │   │   ├── hand_tracker.py
│   │   │   ├── anomaly_detector.py
│   │   │   ├── recovery_generator.py
│   │   │   └── models/
│   │   │       ├── __init__.py
│   │   │       └── model_loader.py
│   │   ├── test/
│   │   │   ├── test_hand_tracker.py
│   │   │   ├── test_anomaly_detector.py
│   │   │   └── test_recovery_generator.py
│   │   ├── config/
│   │   │   └── default_params.yaml
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   ├── ur3e_maude/
│   │   ├── ur3e_maude/
│   │   │   ├── __init__.py
│   │   │   ├── verification_node.py
│   │   │   ├── maude_verifier.py
│   │   │   ├── proposal_serializer.py
│   │   │   ├── result_parser.py
│   │   │   └── spec_watcher.py
│   │   ├── test/
│   │   │   ├── test_maude_verifier.py
│   │   │   ├── test_proposal_serializer.py
│   │   │   └── test_result_parser.py
│   │   ├── config/
│   │   │   └── default_params.yaml
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   ├── ur3e_control/
│   │   ├── ur3e_control/
│   │   │   ├── __init__.py
│   │   │   ├── controller_node.py
│   │   │   ├── safety_state_machine.py
│   │   │   ├── fallback_handler.py
│   │   │   └── command_executor.py
│   │   ├── test/
│   │   │   ├── test_safety_state_machine.py
│   │   │   ├── test_fallback_handler.py
│   │   │   └── test_command_executor.py
│   │   ├── config/
│   │   │   └── default_params.yaml
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   ├── ur3e_experiment/
│   │   ├── ur3e_experiment/
│   │   │   ├── __init__.py
│   │   │   ├── experiment_node.py
│   │   │   ├── experiment_manager.py
│   │   │   ├── comparison_runner.py
│   │   │   └── config_validator.py
│   │   ├── test/
│   │   │   ├── test_experiment_manager.py
│   │   │   └── test_comparison_runner.py
│   │   ├── config/
│   │   │   └── default_params.yaml
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   ├── ur3e_dashboard/
│   │   ├── ur3e_dashboard/
│   │   │   ├── __init__.py
│   │   │   ├── dashboard_node.py
│   │   │   ├── dash_app.py
│   │   │   ├── metrics_logger.py
│   │   │   ├── bag_recorder.py
│   │   │   └── layouts/
│   │   │       ├── __init__.py
│   │   │       ├── live_monitor.py
│   │   │       └── experiment_review.py
│   │   ├── test/
│   │   │   ├── test_metrics_logger.py
│   │   │   └── test_dash_app.py
│   │   ├── config/
│   │   │   └── default_params.yaml
│   │   ├── setup.py
│   │   └── package.xml
│   │
│   └── ur3e_bringup/
│       ├── ur3e_bringup/
│       │   └── __init__.py
│       ├── launch/
│       │   ├── full_pipeline.launch.py
│       │   ├── pure_ml.launch.py
│       │   ├── conservative_iso.launch.py
│       │   ├── sim_only.launch.py
│       │   └── dashboard_only.launch.py
│       ├── config/
│       │   ├── ur3e_params.yaml
│       │   ├── iso_params.yaml
│       │   └── pipeline_params.yaml
│       ├── setup.py
│       └── package.xml
│
├── maude_specs/
│   ├── safety_envelope.maude
│   ├── kinematic_constraints.maude
│   ├── iso15066.maude
│   └── test_cases/
│       ├── test_approved_recovery.maude
│       └── test_rejected_recovery.maude
│
├── experiments/
│   ├── configs/
│   │   ├── pcb_neurosymbolic_baseline.yaml
│   │   ├── pcb_pure_ml_baseline.yaml
│   │   └── pcb_conservative_iso_baseline.yaml
│   ├── tasks/
│   │   ├── pcb_insertion.yaml
│   │   ├── sensor_housing.yaml
│   │   └── ecu_cable_harness.yaml
│   ├── scenarios/
│   │   ├── baseline_no_anomaly.yaml
│   │   ├── type_a_efficiency.yaml
│   │   ├── type_b_safety_at_cycle_8.yaml
│   │   └── mixed_anomalies.yaml
│   ├── results/{run_id}/
│   │   ├── metrics.csv
│   │   ├── verification_log.json
│   │   ├── experiment_trace.json
│   │   └── metadata.yaml
│   └── bags/{run_id}/
│
├── models/
│   └── anomaly_lstm_v1.pt
│
├── docs/
│   └── maude_spec_guide.md
│
├── .gitignore
└── README.md
```

### Requirements to Structure Mapping

| FR Category | Package | Key Files |
|---|---|---|
| Simulation Environment (FR1-5) | `ur3e_sim` | `scene_builder.py`, `task_configurator.py`, `avatar_controller.py` |
| AI Observation (FR6-7) | `ur3e_ai` | `hand_tracker.py`, `perception_node.py` |
| Anomaly Detection (FR8-10) | `ur3e_ai` | `anomaly_detector.py`, `anomaly_node.py` |
| Recovery Generation (FR11-15) | `ur3e_ai` | `recovery_generator.py`, `recovery_node.py` |
| Formal Verification (FR16-22) | `ur3e_maude` | `maude_verifier.py`, `spec_watcher.py`, `proposal_serializer.py` |
| Robot Control (FR23-26) | `ur3e_control` | `safety_state_machine.py`, `fallback_handler.py`, `command_executor.py` |
| Experiment Management (FR27-31) | `ur3e_experiment` | `experiment_manager.py`, `comparison_runner.py` |
| Dashboard (FR32-34) | `ur3e_dashboard` | `dash_app.py`, `layouts/live_monitor.py` |
| Metrics & Reporting (FR35-39) | `ur3e_dashboard` | `metrics_logger.py`, `bag_recorder.py` |

### Architectural Boundaries

**Package Boundary Rule:** Packages communicate ONLY through ROS2 topics/services defined in `ur3e_msgs`. No direct Python imports across packages.

**Three-Way Comparison Boundaries:**
- `full_pipeline.launch.py` → All nodes active (neurosymbolic)
- `pure_ml.launch.py` → AI nodes active, Maude disabled, control uses AI commands directly
- `conservative_iso.launch.py` → AI nodes disabled, control uses fixed ISO parameters only

**Phase 2 Boundary:** `ur3e_sim` is the only package that changes when switching from Isaac Sim to real UR3e. All other packages consume/publish the same ROS2 messages regardless of simulation vs. real hardware.

## Architecture Validation Results

### Coherence Validation

**Decision Compatibility:** All technology choices compatible — ROS2 Humble + Python 3.10+ (ROS2) / 3.11 (Isaac Sim 5.1.0 internal) + Isaac Sim 5.1.0 + Maude 3.x + MediaPipe (CPU) + PyTorch LSTM (lightweight) + Plotly Dash. No version conflicts. 6GB VRAM budget respected with CPU-based perception and lightweight models.

**Pattern Consistency:** All implementation patterns align with ROS2 Humble conventions. Naming, lifecycle, logging, and testing patterns are internally consistent.

**Structure Alignment:** Project directory structure supports all architectural decisions. Package boundaries enforce ROS2-only communication. Three launch files implement the three-way comparison.

### Requirements Coverage

**Functional Requirements:** 39/39 covered (100%). Every FR maps to a specific package and file in the project structure.

**Non-Functional Requirements:** 19/19 covered (100%). Performance budgets (NFR1-6) achievable with chosen stack. Fallback chain (NFR7-9) enabled by lifecycle nodes. Reproducibility (NFR16-19) supported by YAML configs, deterministic seeds, and ROS2 bags.

### Implementation Readiness

**Decision Completeness:** All critical and important decisions documented with technology versions, rationale, and alternatives considered.

**Structure Completeness:** Complete directory tree with every file named and mapped to FR categories.

**Pattern Completeness:** 8 conflict areas addressed with concrete examples and enforcement guidelines.

### Gap Analysis

**Critical Gaps:** None.

**Minor Gaps (non-blocking):**
1. Maude `.maude` file internal module structure — research content, not architectural concern
2. Dashboard authentication — unnecessary for single-user research tool
3. Git branching strategy — solo researcher, main branch sufficient

### Architecture Completeness Checklist

- [x] Project context analyzed (39 FRs, 19 NFRs, 5 cross-cutting concerns)
- [x] Technology stack fully specified with versions
- [x] ROS2 communication patterns defined (8 paths with QoS)
- [x] Custom message/service types specified (5 msgs, 2 srvs)
- [x] Isaac Sim programmatic scene creation architecture defined
- [x] Safety state machine designed with fallback chain
- [x] Maude interface protocol specified
- [x] AI model architecture documented (MVP simplicity)
- [x] Dashboard architecture chosen (Plotly Dash)
- [x] Data storage strategy defined (file-based)
- [x] Implementation patterns established (naming, lifecycle, logging, testing)
- [x] Complete project directory structure with FR mapping
- [x] Package boundaries and three-way comparison boundaries defined
- [x] Phase 2 portability boundary identified (ur3e_sim only)

### Architecture Readiness Assessment

**Overall Status:** READY FOR IMPLEMENTATION

**Confidence Level:** High

**Key Strengths:**
- Clean separation of AI from safety reflects core thesis in architecture
- Lifecycle nodes enable robust fallback chain
- ROS2-only inter-package communication enforces clean boundaries
- Phase 2 portability designed in from start
- Three-way comparison is a first-class architectural concern
- Core logic separated from ROS2 enables unit testing without infrastructure

**Implementation Priority:**
1. `ur3e_msgs` — Define all message/service types
2. `ur3e_bringup` — Create workspace, launch files, parameter configs
3. `ur3e_sim` — Isaac Sim scene builder with PCB insertion task
4. `ur3e_control` — Safety state machine + fallback handler
5. `ur3e_maude` — Maude verification service wrapper
6. `ur3e_ai` — Perception + anomaly detection + recovery generation
7. `ur3e_dashboard` — Metrics logger + Dash app
8. `ur3e_experiment` — Experiment manager + three-way comparison
