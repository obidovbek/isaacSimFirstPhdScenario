---
stepsCompleted: [1, 2, 3]
inputDocuments: [prd.md, architecture.md]
---

# UR3eTestCase - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for UR3eTestCase, decomposing the requirements from the PRD and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR1: Researcher can load a UR3e collaborative assembly cell in Isaac Sim with overhead camera, workbench, and human avatar
FR2: Researcher can configure assembly task scenarios (workpiece type, fixture position, task sequence) via configuration files
FR3: Researcher can script human avatar trajectories and anomaly injection events for reproducible experiments
FR4: Researcher can control the human avatar interactively during development and testing
FR5: System can publish simulated camera frames and robot state to the AI pipeline via ROS2
FR6: System can extract human hand position and velocity from overhead camera frames in real-time
FR7: System can build a baseline movement pattern model from observed assembly cycles
FR8: System can detect Type A anomalies (efficiency loss from unnecessary safety-induced deceleration)
FR9: System can detect Type B anomalies (safety threat from unexpected human motion toward robot path)
FR10: System can classify detected anomalies by type and publish anomaly events with contextual data (hand position, velocity, robot state)
FR11: System can generate speed adjustment recovery proposals for Type A anomalies
FR12: System can generate trajectory replanning recovery proposals for Type A anomalies
FR13: System can generate protective hold proposals for Type B anomalies
FR14: System can generate path replanning proposals to resume operation after Type B anomalies
FR15: System can format recovery proposals as structured data (trajectory waypoints, velocities, timestamps) for verification
FR16: System can send recovery proposals to Maude for formal verification and receive approved/rejected results with rejection reasons
FR17: Maude specification can verify ISO/TS 15066 separation distance compliance for proposed trajectories
FR18: Maude specification can verify UR3e kinematic feasibility (joint limits, velocity limits, workspace boundaries)
FR19: Maude specification can verify force and speed limits per ISO/TS 15066 section 5.5.4
FR20: System can perform verification statelessly (each proposal verified independently)
FR21: Researcher can edit and update Maude specifications from within the framework and reload them without restarting the pipeline
FR22: System can log every verification decision with timestamp, proposal details, result, and rejection reason
FR23: System can execute only Maude-verified recovery commands on the robot
FR24: System can transition between safety states (Collaborative Working, Human Safety Hold, Recovery Execution)
FR25: System can fall back to conservative ISO behavior when Maude verification is unavailable or times out
FR26: System can resume collaborative operation after a Type B safety hold when safe conditions are restored
FR27: Researcher can run the full pipeline end-to-end without manual intervention (detect, recover, verify, execute loop)
FR28: Researcher can configure and run three-way comparison experiments (Pure ML, Conservative ISO, Neuro-Symbolic) on identical scenarios
FR29: Researcher can run batch experiments with multiple cycles and collect aggregated metrics
FR30: Researcher can reproduce any experiment by reloading its configuration and scenario files
FR31: Researcher can define multiple assembly task scenarios (PCB insertion, sensor housing, cable harness) as modular configurations
FR32: Researcher can view a real-time dashboard showing current anomaly count, throughput percentage, and Maude verification decisions during experiments
FR33: Researcher can view live safety state transitions and current separation distance on the dashboard
FR34: Researcher can view Maude verification latency per decision on the dashboard
FR35: System can log all measurable outcomes (collision rate, throughput, verification latency, anomaly detection accuracy, recovery success rate) per experiment run
FR36: Researcher can export experiment results as CSV/JSON for analysis and publication
FR37: Researcher can capture full experiment traces (every anomaly event, recovery proposal, Maude decision, robot action) for audit
FR38: Researcher can compare metrics across experiment runs and across the three comparison approaches
FR39: System can record ROS2 bag files for full experiment replay

### NonFunctional Requirements

NFR1: Maude verification completes within 200ms per recovery proposal under normal conditions
NFR2: Maude verification hard timeout at 500ms; system falls back to conservative ISO if exceeded
NFR3: Camera frame processing (hand position/velocity extraction) completes within 33ms (30fps real-time)
NFR4: End-to-end pipeline latency from anomaly detection to verified robot command does not exceed 800ms
NFR5: Dashboard updates at minimum 5Hz during active experiments
NFR6: Isaac Sim physics simulation maintains stable 60Hz timestep during experiments
NFR7: System maintains zero collision guarantee regardless of AI component failures — any AI failure triggers conservative ISO fallback
NFR8: If any ROS2 node crashes during an experiment, the robot defaults to protective stop (safe state)
NFR9: Maude verification service unavailability triggers automatic fallback to conservative ISO behavior, not system halt
NFR10: All experiment data is flushed to disk at minimum every 5 seconds to prevent data loss on crash
NFR11: Safety state transitions (Collaborative Working to Human Safety Hold) complete within one control cycle
NFR12: All inter-component communication uses standard ROS2 message types where available (sensor_msgs, trajectory_msgs, std_msgs)
NFR13: Maude integration wrapper handles Maude process crashes gracefully with automatic restart and fallback
NFR14: Isaac Sim ROS2 bridge maintains stable connection for minimum 1000 continuous assembly cycles without requiring restart
NFR15: System operates within 6GB VRAM budget (Isaac Sim + AI models combined) on the development laptop
NFR16: Scripted experiments with identical configuration and fixed random seeds produce identical results across runs
NFR17: All experiment configurations (scenario, parameters, model versions, Maude spec version) are captured in metadata for exact reproduction
NFR18: ROS2 bag recordings contain sufficient data to replay and verify any experiment offline
NFR19: Three-way comparison experiments run on identical scenario configurations with only the control strategy changed

### Additional Requirements

- Workspace initialization using colcon workspace structure with 8 ROS2 packages (ros2 pkg create commands documented in Architecture)
- ROS2 Humble Hawksbill LTS with colcon build system and Python 3.10+
- Isaac Sim 5.1.0 programmatic scene creation via isaacsim.core.api Python API (no GUI drag-and-drop)
- 5 custom message types (HandState, AnomalyEvent, RecoveryProposal, SafetyState, MetricEvent) and 2 custom service types (VerifyRecovery, ExperimentControl) in ur3e_msgs
- All nodes must use ROS2 Lifecycle (managed nodes) for fallback chain support
- Core logic separation: ROS2 node wrappers (*_node.py) separate from core logic classes (zero ROS2 imports) for testability and Phase 2 portability
- Maude subprocess integration with JSON intermediate format for proposal serialization
- File-based storage architecture: YAML for configs, CSV for metrics, JSON for traces/verification logs, ROS2 bags for replay
- Plotly Dash for real-time monitoring dashboard (Python-native, browser-based)
- Three-way comparison implemented via separate launch files (full_pipeline, pure_ml, conservative_iso)
- Phase 2 portability: ur3e_sim is the only package that changes when switching from Isaac Sim to real UR3e
- ROS2 topic naming convention: /ur3e/{category}/{specific}
- Error handling: all errors route to safe state, never swallow exceptions
- Logging: ROS2 logger with [COMPONENT] prefix
- Testing: pytest for core logic, launch_testing for ROS2 integration tests
- Run ID convention: {task}_{approach}_{timestamp}

### FR Coverage Map

| FR | Epic | Description |
|---|---|---|
| FR1 | Epic 2 | Load UR3e assembly cell in Isaac Sim |
| FR2 | Epic 2 | Configure task scenarios via config files |
| FR3 | Epic 2 | Script avatar trajectories and anomaly injection |
| FR4 | Epic 2 | Interactive avatar control |
| FR5 | Epic 2 | Publish camera frames and robot state via ROS2 |
| FR6 | Epic 5 | Extract hand position/velocity from camera |
| FR7 | Epic 5 | Build baseline movement pattern model |
| FR8 | Epic 5 | Detect Type A anomalies |
| FR9 | Epic 5 | Detect Type B anomalies |
| FR10 | Epic 5 | Classify and publish anomaly events |
| FR11 | Epic 6 | Speed adjustment recovery for Type A |
| FR12 | Epic 6 | Trajectory replanning recovery for Type A |
| FR13 | Epic 6 | Protective hold for Type B |
| FR14 | Epic 6 | Path replanning after Type B |
| FR15 | Epic 6 | Format recovery proposals for verification |
| FR16 | Epic 4 | Send proposals to Maude, receive results |
| FR17 | Epic 4 | Verify ISO/TS 15066 separation distance |
| FR18 | Epic 4 | Verify UR3e kinematic feasibility |
| FR19 | Epic 4 | Verify force/speed limits |
| FR20 | Epic 4 | Stateless verification |
| FR21 | Epic 4 | Edit/reload Maude specs without restart |
| FR22 | Epic 4 | Log every verification decision |
| FR23 | Epic 3 | Execute only Maude-verified commands |
| FR24 | Epic 3 | Safety state transitions |
| FR25 | Epic 3 | Fallback to conservative ISO |
| FR26 | Epic 3 | Resume after safety hold |
| FR27 | Epic 8 | End-to-end pipeline execution |
| FR28 | Epic 8 | Three-way comparison experiments |
| FR29 | Epic 8 | Batch experiments with aggregated metrics |
| FR30 | Epic 8 | Reproduce experiments from config |
| FR31 | Epic 8 | Multiple assembly task scenarios |
| FR32 | Epic 7 | Real-time dashboard (anomaly, throughput, Maude) |
| FR33 | Epic 7 | Live safety state and separation distance |
| FR34 | Epic 7 | Verification latency on dashboard |
| FR35 | Epic 7 | Log all measurable outcomes |
| FR36 | Epic 7 | Export results as CSV/JSON |
| FR37 | Epic 7 | Capture full experiment traces |
| FR38 | Epic 8 | Compare metrics across runs/approaches |
| FR39 | Epic 7 | Record ROS2 bag files |

## Epic List

### Epic 1: Project Foundation & Message Contracts
Researcher has a fully initialized ROS2 colcon workspace with all 8 packages, custom message/service types compiling, and skeleton launch files — the foundation that every other component builds upon.
**FRs covered:** None directly (infrastructure enabling all FRs)
**NFRs addressed:** NFR12 (standard ROS2 message types)

### Epic 2: Simulation Environment & Digital Twin
Researcher can load a UR3e collaborative assembly cell in Isaac Sim, configure assembly tasks via YAML, script human avatar trajectories with anomaly injection, and see camera frames and robot state flowing on ROS2 topics — the experiment platform is operational.
**FRs covered:** FR1, FR2, FR3, FR4, FR5
**NFRs addressed:** NFR6, NFR14, NFR15

### Epic 3: Robot Control & Safety Architecture
Researcher has a working safety state machine with fallback logic — the robot executes commands only when verified safe, transitions between safety states correctly, and falls back to conservative ISO behavior on any component failure.
**FRs covered:** FR23, FR24, FR25, FR26
**NFRs addressed:** NFR7, NFR8, NFR9, NFR11

### Epic 4: Formal Verification Service (Maude)
Researcher can send recovery proposals to Maude for formal verification, receive approved/rejected results with rejection reasons, edit and hot-reload Maude specifications, and see every verification decision logged — the "Maude disposes" half of the core thesis works.
**FRs covered:** FR16, FR17, FR18, FR19, FR20, FR21, FR22
**NFRs addressed:** NFR1, NFR2, NFR13

### Epic 5: AI Observation & Anomaly Detection
Researcher can observe the human operator via overhead camera, extract hand position and velocity in real-time, build baseline movement patterns, and detect both Type A (efficiency) and Type B (safety) anomalies — the "AI observes" capability is operational.
**FRs covered:** FR6, FR7, FR8, FR9, FR10
**NFRs addressed:** NFR3

### Epic 6: AI Recovery Generation
Researcher has the complete "AI proposes" pipeline — detected anomalies trigger recovery proposals (speed adjustments, trajectory replanning, protective holds) formatted as structured data for Maude verification. Combined with Epics 4 and 5, the core thesis loop works end-to-end.
**FRs covered:** FR11, FR12, FR13, FR14, FR15
**NFRs addressed:** NFR4

### Epic 7: Monitoring Dashboard & Metrics
Researcher can view real-time experiment data on a Plotly Dash dashboard (anomaly counts, throughput, Maude decisions, safety states, verification latency), all metrics are logged to CSV/JSON, full experiment traces are captured, and ROS2 bags are recorded for replay.
**FRs covered:** FR32, FR33, FR34, FR35, FR36, FR37, FR39
**NFRs addressed:** NFR5, NFR10

### Epic 8: Experiment Management & Three-Way Comparison
Researcher can run the full pipeline end-to-end without manual intervention, configure and execute three-way comparison experiments (Pure ML vs Conservative ISO vs Neuro-Symbolic), run batch experiments, reproduce any experiment from saved configs, and compare metrics across approaches — ready to generate journal paper data.
**FRs covered:** FR27, FR28, FR29, FR30, FR31, FR38
**NFRs addressed:** NFR16, NFR17, NFR18, NFR19

---

## Epic 1: Project Foundation & Message Contracts

### Story 1.1: Initialize ROS2 Colcon Workspace

As a researcher,
I want a fully initialized ROS2 colcon workspace with all 8 packages created and building successfully,
So that I have the project foundation to develop all framework components.

**Acceptance Criteria:**

**Given** a fresh development environment with ROS2 Humble installed
**When** the workspace initialization commands are executed
**Then** the `ur3e_ws/src/` directory contains all 8 packages (ur3e_msgs, ur3e_sim, ur3e_ai, ur3e_maude, ur3e_control, ur3e_experiment, ur3e_dashboard, ur3e_bringup)
**And** `colcon build` completes with zero errors
**And** the `maude_specs/`, `experiments/`, `models/`, and `docs/` directories exist
**And** a `.gitignore` file excludes `build/`, `install/`, `log/`, `__pycache__/`, and `.pt` model files
**And** a `README.md` describes the workspace structure

### Story 1.2: Define Custom Message Types

As a researcher,
I want all 5 custom ROS2 message types defined and compiling in ur3e_msgs,
So that all pipeline components share consistent data contracts.

**Acceptance Criteria:**

**Given** the ur3e_msgs package exists in the workspace
**When** the message definitions are created and the package is built
**Then** `HandState.msg` contains position (float64[3]), velocity (float64[3]), and timestamp (builtin_interfaces/Time)
**And** `AnomalyEvent.msg` contains type (uint8 with constants TYPE_A=0, TYPE_B=1), severity (float64), hand_state (HandState), robot_joint_positions (float64[6]), and timestamp
**And** `RecoveryProposal.msg` contains waypoints (float64[] flattened), velocities (float64[]), timestamps (float64[]), anomaly_ref (uint32), and proposal_id (string)
**And** `SafetyState.msg` contains state (uint8 with constants COLLABORATIVE=0, HOLD=1, RECOVERY=2, FALLBACK=3), reason (string), and timestamp
**And** `MetricEvent.msg` contains metric_name (string), value (float64), component_source (string), and timestamp
**And** `colcon build --packages-select ur3e_msgs` succeeds with zero errors
**And** all message types are importable in Python (`from ur3e_msgs.msg import HandState`)

### Story 1.3: Define Custom Service Types

As a researcher,
I want the 2 custom ROS2 service types defined and compiling in ur3e_msgs,
So that Maude verification and experiment control have clear request-response contracts.

**Acceptance Criteria:**

**Given** ur3e_msgs has the compiled message types from Story 1.2
**When** the service definitions are created and the package is built
**Then** `VerifyRecovery.srv` has request containing a RecoveryProposal and response containing approved (bool), reason (string), and latency_ms (float64)
**And** `ExperimentControl.srv` has request containing command (string: START/STOP/CONFIGURE) and config_path (string), and response containing success (bool) and message (string)
**And** `colcon build --packages-select ur3e_msgs` succeeds with zero errors
**And** both service types are importable in Python (`from ur3e_msgs.srv import VerifyRecovery`)

### Story 1.4: Create Skeleton Launch Files and Parameter Configs

As a researcher,
I want skeleton launch files in ur3e_bringup for the three comparison approaches and basic parameter YAML files,
So that I have the launch infrastructure ready as pipeline components are developed.

**Acceptance Criteria:**

**Given** ur3e_bringup package exists in the workspace
**When** the launch files and parameter configs are created
**Then** `full_pipeline.launch.py` exists with placeholder node declarations for all pipeline nodes
**And** `pure_ml.launch.py` exists configured to skip Maude verification
**And** `conservative_iso.launch.py` exists configured to skip AI nodes
**And** `sim_only.launch.py` exists for Isaac Sim testing without the pipeline
**And** `dashboard_only.launch.py` exists for dashboard development
**And** `config/ur3e_params.yaml` contains UR3e joint limits, velocity limits, and workspace boundaries from the UR3e datasheet
**And** `config/iso_params.yaml` contains ISO/TS 15066 parameters (max human acceleration 3.0 m/s^2, reaction time)
**And** `config/pipeline_params.yaml` contains Maude timeout (500ms), dashboard update rate (5Hz), and logging flush interval (5s)
**And** `colcon build --packages-select ur3e_bringup` succeeds

---

## Epic 2: Simulation Environment & Digital Twin

### Story 2.1: Programmatic Isaac Sim Scene Builder

As a researcher,
I want to load a UR3e collaborative assembly cell in Isaac Sim programmatically via Python,
So that I have a reproducible, git-versioned simulation environment for experiments.

**Acceptance Criteria:**

**Given** Isaac Sim 5.1.0 is installed with the `isaacsim.core.api` API available
**When** `SceneBuilder.build(world)` is called
**Then** a UR3e robot is loaded from the NVIDIA asset server via `add_reference_to_stage` + `SingleArticulation` (no `usd_path` constructor argument in 5.x) at `/World/UR3e` with collision meshes and joint limits from the UR3e USD asset
**And** a workbench (`FixedCuboid`) is placed at the configurable `SceneConfig.workbench_position` (default `[0.6, 0.0, 0.225]`)
**And** an overhead camera (`Camera` — instantiated directly, NOT via `world.scene.add`) is placed at `SceneConfig.camera_position` (default `[0.3, 0.0, 1.5]`)
**And** a human avatar **placeholder** (`SingleXFormPrim` — actual avatar geometry is Story 2.3) is placed at `SceneConfig.avatar_position` (default `[0.8, 0.0, 0.0]`)
**And** explicit USD lights (DomeLight + DistantLight key + DistantLight fill via `pxr.UsdLux`) are added — required because RTX renderer is black without them
**And** a finite `FixedCuboid` floor slab (top face at z=0) replaces `add_default_ground_plane()` to avoid PhysX degenerate contacts
**And** the scene is fully created via Python API with zero GUI interaction required
**And** the scene runs at a stable 60Hz physics timestep (`physics_dt=1/60`, NFR6)
**And** total GPU VRAM usage for the scene is under 3GB (leaving room for AI models per NFR15)
**And** unit tests with `sys.modules` mocking for all `isaacsim.*`, `omni.usd`, and `pxr` modules verify all components load at correct positions
**Note:** See `architecture.md → Isaac Sim 5.1.0 API Compatibility Notes` for the verified working import table before implementing any `ur3e_sim` code.

### Story 2.2: YAML-Based Task Configuration

As a researcher,
I want to configure assembly task scenarios via YAML files,
So that I can switch between tasks (PCB insertion, sensor housing, cable harness) without code changes.

**Acceptance Criteria:**

**Given** the Isaac Sim scene builder from Story 2.1 is operational
**When** a task configuration YAML file is provided (e.g., `experiments/tasks/pcb_insertion.yaml`)
**Then** the `task_configurator.py` reads the YAML and configures workpiece type, fixture position, and task sequence
**And** the PCB insertion task definition is created as the first YAML configuration
**And** sensor housing and cable harness task YAMLs exist as placeholder templates for Phase 2
**And** changing the task YAML and reloading produces a different assembly scenario
**And** invalid YAML configurations raise clear validation errors before simulation starts
**And** unit tests verify task configurator correctly parses YAML and applies scene parameters

### Story 2.3: Scriptable Human Avatar Trajectories

As a researcher,
I want to script human avatar hand trajectories and anomaly injection events via YAML scenario files,
So that I can run reproducible experiments with controlled anomaly timing.

**Acceptance Criteria:**

**Given** the Isaac Sim scene with a human avatar is loaded
**When** a scenario YAML file is provided (e.g., `experiments/scenarios/type_b_safety_at_cycle_8.yaml`)
**Then** the `avatar_controller.py` reads the scenario and drives the avatar's hand along the scripted trajectory
**And** anomaly injection events are triggered at the configured cycle numbers (e.g., Type B at cycle 8)
**And** at least 4 scenario files are created: `baseline_no_anomaly.yaml`, `type_a_efficiency.yaml`, `type_b_safety_at_cycle_8.yaml`, `mixed_anomalies.yaml`
**And** the avatar trajectory is deterministic — running the same scenario twice produces identical hand positions
**And** the researcher can also control the avatar interactively via keyboard/API during development (FR4)
**And** unit tests verify avatar controller follows scripted waypoints within position tolerance

### Story 2.4: Scene Reset and Batch Cycle Support

As a researcher,
I want the simulation scene to reset between assembly cycles without restarting Isaac Sim,
So that I can run batch experiments with hundreds of cycles efficiently.

**Acceptance Criteria:**

**Given** the Isaac Sim scene has completed an assembly cycle
**When** `scene_reset.py` is called
**Then** the robot returns to its home position
**And** the workpiece and fixtures reset to their initial configuration
**And** the avatar resets to its starting position
**And** the scene is ready for the next cycle within 500ms
**And** the Isaac Sim ROS2 bridge remains stable across resets (no reconnection needed)
**And** the scene supports at least 1000 consecutive resets without degradation (NFR14)
**And** integration tests verify 100 consecutive reset cycles without errors

### Story 2.5: ROS2 Bridge for Camera Frames and Robot State

As a researcher,
I want Isaac Sim to publish simulated camera frames and robot state to ROS2 topics,
So that the AI pipeline can consume sensor data through standard ROS2 interfaces.

**Acceptance Criteria:**

**Given** the Isaac Sim scene is running with the ROS2 bridge active
**When** the simulation is executing an assembly cycle
**Then** the overhead camera publishes `sensor_msgs/Image` on `/ur3e/sim/camera/image` at minimum 30fps
**And** robot joint positions and velocities are published as `sensor_msgs/JointState` on `/ur3e/sim/joint_state` at 60Hz
**And** the camera topic uses BEST_EFFORT/VOLATILE QoS per the architecture spec
**And** the joint state topic uses RELIABLE/TRANSIENT_LOCAL QoS
**And** `ros2 topic echo` confirms data is flowing on both topics
**And** the `sim_bridge_node.py` ROS2 lifecycle node wraps the Isaac Sim bridge and reports status
**And** integration tests verify topic publication rates meet NFR6

---

## Epic 3: Robot Control & Safety Architecture

### Story 3.1: Safety State Machine Core

As a researcher,
I want a safety state machine that manages transitions between COLLABORATIVE_WORKING, HUMAN_SAFETY_HOLD, RECOVERY_EXECUTION, and FALLBACK states,
So that the robot's behavior is always governed by a well-defined safety state.

**Acceptance Criteria:**

**Given** the `safety_state_machine.py` core logic class (no ROS2 imports)
**When** state transition triggers are received
**Then** the state machine supports 4 states: COLLABORATIVE_WORKING, HUMAN_SAFETY_HOLD, RECOVERY_EXECUTION, FALLBACK
**And** valid transitions follow the architecture: COLLABORATIVE → RECOVERY, COLLABORATIVE → HOLD, HOLD → COLLABORATIVE, RECOVERY → COLLABORATIVE, any state → FALLBACK
**And** invalid transitions are rejected with a logged reason
**And** each transition records the reason and timestamp
**And** state transitions complete within one control cycle (NFR11)
**And** the FALLBACK state is a terminal state that requires manual reset to exit
**And** unit tests cover all valid transitions, invalid transitions, and edge cases

### Story 3.2: Fallback Handler

As a researcher,
I want automatic fallback to conservative ISO behavior when any pipeline component fails,
So that the zero collision guarantee holds regardless of AI or Maude failures (NFR7).

**Acceptance Criteria:**

**Given** the safety state machine from Story 3.1 is operational
**When** a fallback trigger is detected
**Then** the `fallback_handler.py` triggers FALLBACK state for: Maude service timeout >500ms (NFR2), AI node crash, any ROS2 pipeline node crash (NFR8), Maude service unavailability (NFR9), and manual experimenter override
**And** in FALLBACK state, the robot operates using fixed conservative ISO/TS 15066 parameters from `iso_params.yaml`
**And** FALLBACK disables all AI-generated commands — only conservative speed limits apply
**And** fallback activation is logged with `[CONTROL] Fallback triggered: {reason}` at ERROR level
**And** unit tests verify each fallback trigger independently
**And** unit tests confirm no AI commands are accepted during FALLBACK state

### Story 3.3: Verified Command Executor

As a researcher,
I want the robot controller to execute only Maude-verified recovery commands,
So that no unverified AI-generated action ever reaches the robot (FR23).

**Acceptance Criteria:**

**Given** the safety state machine and fallback handler are operational
**When** a command arrives at the `command_executor.py`
**Then** commands are only executed if they carry a Maude verification approval flag
**And** unverified commands are rejected and logged with reason
**And** in RECOVERY_EXECUTION state, verified trajectory commands are translated to `trajectory_msgs/JointTrajectory` and published on `/ur3e/control/joint_command`
**And** in COLLABORATIVE_WORKING state, standard operating commands are executed at conservative speeds
**And** the command executor publishes the current `SafetyState` on `/ur3e/control/safety_state` with RELIABLE/TRANSIENT_LOCAL QoS
**And** unit tests verify command rejection for unverified proposals
**And** unit tests verify correct JointTrajectory formatting

### Story 3.4: Safety Controller ROS2 Lifecycle Node

As a researcher,
I want the safety controller wrapped as a ROS2 lifecycle node that monitors other nodes and publishes safety state,
So that the fallback chain integrates with the full ROS2 pipeline and other nodes can react to state changes (FR24, FR26).

**Acceptance Criteria:**

**Given** the core logic classes from Stories 3.1-3.3 exist
**When** the `controller_node.py` lifecycle node is running
**Then** it subscribes to verified commands from Maude (or mock source) and delegates to command_executor
**And** it subscribes to anomaly events and triggers HUMAN_SAFETY_HOLD for Type B anomalies
**And** it monitors lifecycle state of other pipeline nodes and triggers FALLBACK on node crash (NFR8)
**And** it publishes `SafetyState` messages on `/ur3e/control/safety_state` at every state transition
**And** it resumes COLLABORATIVE_WORKING from HUMAN_SAFETY_HOLD when safe conditions are restored (FR26): hand velocity < 0.1 m/s and distance to robot path > minimum separation
**And** `on_deactivate` triggers protective stop (safe state)
**And** integration test with mock publishers verifies the full state transition cycle: COLLABORATIVE → HOLD → COLLABORATIVE → RECOVERY → COLLABORATIVE

---

## Epic 4: Formal Verification Service (Maude)

### Story 4.1: Recovery Proposal Serializer

As a researcher,
I want recovery proposals serialized from ROS2 messages to JSON and then translated to Maude input syntax,
So that the AI pipeline's proposals can be consumed by the Maude formal verification engine (FR16).

**Acceptance Criteria:**

**Given** a `RecoveryProposal` message with waypoints, velocities, timestamps, and current robot/hand state
**When** `proposal_serializer.py` processes the proposal
**Then** it produces a JSON intermediate representation matching the architecture spec (proposal_id, waypoints, velocities, timestamps, current_hand_state, current_robot_state)
**And** it translates the JSON to valid Maude term syntax that can be parsed by Maude 3.x
**And** the serialization round-trips correctly (serialize → deserialize produces identical data)
**And** invalid proposals (missing fields, out-of-range values) are rejected with clear error messages before reaching Maude
**And** unit tests cover valid proposals, edge cases (single waypoint, maximum waypoints), and invalid inputs

### Story 4.2: Maude Subprocess Verifier with Timeout

As a researcher,
I want a Python wrapper that calls Maude as a subprocess for each recovery proposal and returns the verification result within the time budget,
So that formal verification is stateless and meets real-time constraints (FR20, NFR1, NFR2).

**Acceptance Criteria:**

**Given** Maude 3.x is installed and a valid `.maude` specification file exists in `maude_specs/`
**When** `maude_verifier.py` receives a serialized proposal
**Then** it spawns a Maude subprocess with the proposal as input
**And** each verification is stateless — no state carried between calls (FR20)
**And** verification completes within 200ms target under normal conditions (NFR1)
**And** a hard timeout of 500ms kills the subprocess and returns a timeout result (NFR2)
**And** Maude process crashes are handled gracefully with 1 automatic retry, then fallback trigger on second failure (NFR13)
**And** subprocess overhead (spawn + teardown) is measured and logged
**And** unit tests verify timeout behavior, crash recovery, and successful verification flow

### Story 4.3: Verification Result Parser

As a researcher,
I want Maude's stdout output parsed into structured approved/rejected results with rejection reasons,
So that the pipeline can act on verification decisions programmatically (FR16).

**Acceptance Criteria:**

**Given** Maude has completed verification and produced stdout output
**When** `result_parser.py` processes the output
**Then** it extracts: approved (bool), reason (string), and computes latency_ms
**And** approved results include "verified" confirmation
**And** rejected results include specific rejection reasons: "separation_distance_violated", "joint_limit_exceeded", "velocity_limit_exceeded", "workspace_boundary_violated", "force_limit_exceeded"
**And** unparseable Maude output is treated as rejection with reason "parse_error"
**And** unit tests cover all rejection reason types, approved results, and malformed output

### Story 4.4: Maude Safety Specifications

As a researcher,
I want Maude specifications that verify ISO/TS 15066 separation distance, UR3e kinematic feasibility, and force/speed limits,
So that every recovery proposal is formally checked against physics and safety constraints (FR17, FR18, FR19).

**Acceptance Criteria:**

**Given** the Maude 3.x specification language and UR3e parameters from `ur3e_params.yaml`
**When** the Maude specifications are loaded
**Then** `safety_envelope.maude` defines the overall safety verification module that combines all constraint checks
**And** `iso15066.maude` implements the ISO/TS 15066 section 5.5.4 separation distance formula: S = v_h * T_r + 0.5 * a_h * T_r^2 + v_r * T_r + C
**And** `kinematic_constraints.maude` verifies UR3e joint limits (6 joints), velocity limits, and workspace boundaries
**And** the specifications use parameterized values (not hardcoded) loaded from the verification request
**And** test cases in `maude_specs/test_cases/` verify: a valid recovery is approved, a joint-limit-violating recovery is rejected, a separation-distance-violating recovery is rejected
**And** all specifications are self-contained and readable by a formal methods reviewer

### Story 4.5: Specification Hot-Reload and File Watcher

As a researcher,
I want to edit Maude specifications and have them reloaded without restarting the pipeline,
So that I can iterate on formal specifications during experimentation (FR21).

**Acceptance Criteria:**

**Given** the Maude verification service is running
**When** a `.maude` file in `maude_specs/` is modified and saved
**Then** `spec_watcher.py` detects the file change via filesystem monitoring
**And** it validates the modified specification's syntax by running a Maude parse check
**And** if syntax is valid, the next verification call uses the updated specification
**And** if syntax is invalid, the previous valid specification continues to be used and a warning is logged
**And** the researcher is notified of reload success/failure via ROS2 log messages
**And** unit tests verify: successful reload, invalid syntax rejection, and continuous operation during reload

### Story 4.6: Verification Decision Logger

As a researcher,
I want every Maude verification decision logged with timestamp, proposal details, result, and rejection reason,
So that I can audit all verification decisions and debug specification issues (FR22).

**Acceptance Criteria:**

**Given** the Maude verification service processes a recovery proposal
**When** verification completes (approved or rejected)
**Then** the decision is logged to JSON at `experiments/results/{run_id}/verification_log.json`
**And** each log entry contains: timestamp, proposal_id, proposal_summary (waypoint count, max velocity), result (approved/rejected), reason, latency_ms, maude_spec_version
**And** the log is append-only and flushed to disk within 5 seconds (NFR10)
**And** the decision is also published as a `MetricEvent` on `/ur3e/metrics/event` for the dashboard
**And** unit tests verify log format, append behavior, and flush timing

### Story 4.7: Maude Verification ROS2 Service Node

As a researcher,
I want the Maude verification system exposed as a ROS2 service node that the pipeline can call,
So that verification integrates cleanly with the ROS2 communication architecture (FR16).

**Acceptance Criteria:**

**Given** the core logic classes from Stories 4.1-4.6 exist
**When** the `verification_node.py` lifecycle node is running
**Then** it exposes the `VerifyRecovery` service on `/ur3e/maude/verify_recovery`
**And** it receives `RecoveryProposal` requests, delegates to the serializer → verifier → parser chain, and returns the result
**And** it integrates the spec_watcher for hot-reload capability
**And** it integrates the verification logger for decision auditing
**And** `on_configure` loads initial Maude specifications and validates Maude installation
**And** `on_deactivate` cleanly terminates any in-flight Maude subprocesses
**And** integration test verifies: service call with mock proposal returns correct response, timeout triggers fallback notification

---

## Epic 5: AI Observation & Anomaly Detection

### Story 5.1: Hand Position and Velocity Extraction

As a researcher,
I want to extract human hand position and velocity from overhead camera frames using MediaPipe Hands,
So that the anomaly detection system has real-time operator observation data (FR6).

**Acceptance Criteria:**

**Given** camera frames are available (from Isaac Sim or test images)
**When** `hand_tracker.py` processes a frame
**Then** it extracts 3D hand position (x, y, z) from the overhead camera perspective using MediaPipe Hands (21 landmarks)
**And** it computes hand velocity (vx, vy, vz) from position deltas between consecutive frames
**And** processing completes within 33ms per frame (NFR3) to maintain 30fps real-time
**And** MediaPipe runs on CPU, consuming zero GPU VRAM (preserving budget for Isaac Sim per NFR15)
**And** when no hand is detected in the frame, the tracker outputs a "no detection" state rather than stale data
**And** unit tests verify position extraction accuracy against known hand positions and velocity computation correctness

### Story 5.2: Baseline Movement Pattern Learning

As a researcher,
I want the system to build a baseline movement pattern model from observed assembly cycles,
So that normal operator behavior is characterized before anomaly detection begins (FR7).

**Acceptance Criteria:**

**Given** the hand tracker from Story 5.1 is providing hand position/velocity data
**When** the `anomaly_detector.py` observes a configurable number of initial assembly cycles (default: 5)
**Then** it builds a baseline model of normal hand movement patterns using a lightweight LSTM (<50MB model size)
**And** the baseline captures: typical hand positions during each phase of the assembly task, normal velocity ranges, and expected timing patterns
**And** the baseline learning phase is clearly indicated (e.g., "learning" vs "detecting" mode)
**And** the baseline model can be saved to disk (`models/`) and reloaded for reproducibility
**And** no online training occurs during experiments — only offline pre-trained weights are used during detection
**And** unit tests verify baseline model learns from synthetic trajectory data and produces reasonable predictions

### Story 5.3: Type A Anomaly Detection (Efficiency Loss)

As a researcher,
I want the system to detect Type A anomalies where the robot is unnecessarily slow due to overly conservative safety parameters,
So that efficiency recovery opportunities are identified (FR8).

**Acceptance Criteria:**

**Given** the baseline model from Story 5.2 is trained and the system is in detection mode
**When** the operator's hands are far from the robot's path but the robot is operating at reduced speed
**Then** the anomaly detector identifies this as a Type A (efficiency) anomaly
**And** the detection considers: current hand-to-robot separation distance, hand velocity trend (stable/moving away), and current robot speed vs. maximum safe speed
**And** Type A anomalies are only detected during COLLABORATIVE_WORKING state (not during HOLD or RECOVERY)
**And** detection has a configurable sensitivity threshold to avoid false positives
**And** unit tests verify Type A detection with synthetic scenarios: hands far away + robot slow = anomaly, hands close + robot slow = no anomaly

### Story 5.4: Type B Anomaly Detection (Safety Threat)

As a researcher,
I want the system to detect Type B anomalies where the human unexpectedly moves toward the robot's path,
So that safety threats trigger immediate protective response (FR9).

**Acceptance Criteria:**

**Given** the baseline model from Story 5.2 is trained and the system is in detection mode
**When** the operator's hand trajectory deviates from the learned baseline toward the robot's planned path
**Then** the anomaly detector identifies this as a Type B (safety) anomaly
**And** detection considers: hand velocity vector direction relative to robot path, deviation magnitude from baseline prediction, and time-to-intersection estimate
**And** Type B detection prioritizes speed over accuracy — false positives are acceptable, false negatives are not
**And** Type B anomalies trigger immediately (no smoothing or averaging delay)
**And** unit tests verify Type B detection: hand moving toward robot path = anomaly, hand moving parallel/away = no anomaly

### Story 5.5: Anomaly Classification and ROS2 Publishing

As a researcher,
I want detected anomalies classified by type and published as ROS2 anomaly events with full contextual data,
So that downstream components (recovery generation, dashboard, safety controller) can react appropriately (FR10).

**Acceptance Criteria:**

**Given** the anomaly detector from Stories 5.3-5.4 has detected an anomaly
**When** an anomaly is classified
**Then** it publishes an `AnomalyEvent` message on `/ur3e/anomaly/event` with RELIABLE/VOLATILE QoS
**And** the event contains: type (TYPE_A or TYPE_B), severity (0.0-1.0), current hand_state, current robot_joint_positions, and timestamp
**And** the `perception_node.py` and `anomaly_node.py` lifecycle nodes wrap the hand tracker and anomaly detector respectively
**And** both nodes follow the core logic separation pattern (hand_tracker.py and anomaly_detector.py have zero ROS2 imports)
**And** the perception node subscribes to `/ur3e/sim/camera/image` and publishes `HandState` on `/ur3e/perception/hand_state`
**And** the anomaly node subscribes to `/ur3e/perception/hand_state` and robot state, publishes `AnomalyEvent`
**And** integration test with mock camera frames verifies: frame → hand state → anomaly event pipeline works end-to-end

---

## Epic 6: AI Recovery Generation

### Story 6.1: Speed Adjustment Recovery for Type A Anomalies

As a researcher,
I want the system to generate speed adjustment recovery proposals when Type A anomalies are detected,
So that the robot can safely increase speed when the human is far from the robot path (FR11).

**Acceptance Criteria:**

**Given** a Type A anomaly event indicating the robot is unnecessarily slow
**When** `recovery_generator.py` processes the anomaly
**Then** it generates a speed adjustment proposal: increased robot velocity based on current hand-to-robot separation distance
**And** the proposed speed respects the ISO/TS 15066 separation distance formula for the current hand position
**And** the proposal uses `scipy.optimize` to find the maximum safe speed given current constraints
**And** the recovery includes the current trajectory waypoints with updated velocity values
**And** unit tests verify: larger separation → higher proposed speed, small separation → minimal speed increase

### Story 6.2: Trajectory Replanning Recovery for Type A Anomalies

As a researcher,
I want the system to generate trajectory replanning proposals for Type A anomalies where a different path is more efficient,
So that the robot can take optimized routes when the human's position allows it (FR12).

**Acceptance Criteria:**

**Given** a Type A anomaly event where the current trajectory is suboptimal given the human's position
**When** `recovery_generator.py` determines trajectory replanning is more beneficial than speed adjustment alone
**Then** it generates an alternative trajectory using `scipy.optimize` that avoids the human's current zone while reducing cycle time
**And** the replanned trajectory respects UR3e joint limits and workspace boundaries
**And** the proposal includes complete waypoints, velocities, and timestamps
**And** the generator selects between speed adjustment (Story 6.1) and trajectory replanning based on estimated time savings
**And** unit tests verify replanned trajectories are kinematically feasible and shorter than the original

### Story 6.3: Protective Hold for Type B Anomalies

As a researcher,
I want the system to generate immediate protective hold proposals when Type B safety anomalies are detected,
So that the robot stops before a potential collision (FR13).

**Acceptance Criteria:**

**Given** a Type B anomaly event indicating unexpected human motion toward the robot path
**When** `recovery_generator.py` processes the Type B anomaly
**Then** it generates a protective hold proposal: zero velocity at current position (immediate stop)
**And** the proposal is generated deterministically with no optimization delay — this is a hardcoded safety response
**And** the protective hold proposal is formatted identically to other proposals for Maude verification
**And** generation latency for protective hold is <5ms (no optimization needed)
**And** unit tests verify protective hold always produces zero velocity regardless of input state

### Story 6.4: Path Replanning After Type B Safety Hold

As a researcher,
I want the system to generate path replanning proposals to resume operation after a Type B safety hold resolves,
So that the robot can return to productive work once the safety threat has passed (FR14).

**Acceptance Criteria:**

**Given** the robot is in HUMAN_SAFETY_HOLD state and safe conditions are being restored (hand moving away)
**When** `recovery_generator.py` is asked to plan a resume trajectory
**Then** it generates a path from the current stopped position back to the assembly task trajectory using OMPL path planning
**And** the resume path avoids the human's current position with a safety margin
**And** the resume trajectory starts at conservative speed and gradually increases
**And** the proposal includes complete waypoints, velocities, and timestamps for Maude verification
**And** unit tests verify resume trajectories avoid the human position and reconnect to the task trajectory

### Story 6.5: Recovery Proposal Formatting and ROS2 Node

As a researcher,
I want all recovery proposals formatted as structured RecoveryProposal messages and published via a ROS2 node,
So that proposals flow to Maude verification through standard ROS2 interfaces (FR15).

**Acceptance Criteria:**

**Given** the recovery generator from Stories 6.1-6.4 produces a recovery strategy
**When** the strategy is ready for verification
**Then** it is formatted as a `RecoveryProposal` message with: waypoints (float64[]), velocities (float64[]), timestamps (float64[]), anomaly_ref, and unique proposal_id
**And** the `recovery_node.py` lifecycle node wraps the recovery_generator (core logic, zero ROS2 imports)
**And** the node subscribes to `/ur3e/anomaly/event` and calls the `/ur3e/maude/verify_recovery` service
**And** verified proposals are forwarded to the safety controller; rejected proposals are logged and discarded
**And** end-to-end latency from anomaly detection to verified robot command stays within 800ms (NFR4)
**And** integration test with mock anomaly events verifies: anomaly → proposal → service call → response pipeline

---

## Epic 7: Monitoring Dashboard & Metrics

### Story 7.1: Metrics Logger

As a researcher,
I want all measurable outcomes logged to CSV per experiment run,
So that I have quantitative data for analysis and publication (FR35).

**Acceptance Criteria:**

**Given** the pipeline is running an experiment
**When** metric events are received from any component
**Then** `metrics_logger.py` writes to `experiments/results/{run_id}/metrics.csv` with columns: run_id, cycle, timestamp, metric_name, value, component
**And** metrics include: collision_detected, throughput_percentage, verification_latency_ms, anomaly_detected, recovery_success
**And** the logger subscribes to `/ur3e/metrics/event` and collects MetricEvent messages
**And** data is flushed to disk at minimum every 5 seconds (NFR10)
**And** the logger creates the `experiments/results/{run_id}/` directory automatically using the run ID convention `{task}_{approach}_{timestamp}`
**And** unit tests verify CSV format, flush timing, and correct metric aggregation

### Story 7.2: Experiment Trace Capture

As a researcher,
I want full experiment traces captured as JSON (every anomaly event, recovery proposal, Maude decision, robot action),
So that I can audit and replay any experiment for debugging or review (FR37).

**Acceptance Criteria:**

**Given** the pipeline is running an experiment
**When** any pipeline event occurs (anomaly, proposal, verification, command execution, state transition)
**Then** the event is appended to `experiments/results/{run_id}/experiment_trace.json` as a structured entry
**And** each trace entry contains: timestamp, event_type, component_source, and event-specific payload
**And** the trace captures the complete causal chain: anomaly → proposal → verification → command → state change
**And** traces are flushed to disk within 5 seconds (NFR10)
**And** unit tests verify trace format and causal chain completeness for a simulated pipeline cycle

### Story 7.3: ROS2 Bag Recording

As a researcher,
I want ROS2 bag files recorded during experiments for full replay capability,
So that I can verify and re-analyze any experiment offline (FR39).

**Acceptance Criteria:**

**Given** an experiment is running
**When** the `bag_recorder.py` is activated
**Then** it records all pipeline topics to a ROS2 bag at `experiments/bags/{run_id}/`
**And** recorded topics include: camera frames, hand state, anomaly events, recovery proposals, safety state, joint commands, and metric events
**And** bag recording starts and stops via the ExperimentControl service
**And** recorded bags contain sufficient data to replay and verify the experiment offline (NFR18)
**And** bag file size is logged at completion for storage planning
**And** integration test verifies bag recording captures messages from at least 3 different topics

### Story 7.4: Real-Time Dashboard — Core Layout

As a researcher,
I want a Plotly Dash web dashboard showing live anomaly counts, throughput percentage, and Maude verification decisions,
So that I can monitor experiment progress in real-time (FR32).

**Acceptance Criteria:**

**Given** the dashboard is running and the pipeline is active
**When** the researcher opens the dashboard in a browser
**Then** the `dash_app.py` displays: live anomaly count (Type A / Type B), throughput percentage gauge (current vs. maximum), and Maude verification decision log (scrolling table with approve/reject + reason)
**And** the dashboard updates at minimum 5Hz (NFR5)
**And** the `dashboard_node.py` lifecycle node subscribes to all pipeline topics and bridges data to Dash via internal queue
**And** the dashboard is accessible at `http://localhost:8050`
**And** the dashboard works in any modern browser without additional plugins
**And** unit tests verify Dash layout renders without errors and data binding works with mock data

### Story 7.5: Real-Time Dashboard — Safety and Latency Panels

As a researcher,
I want the dashboard to show live safety state transitions, current separation distance, and Maude verification latency,
So that I can monitor safety behavior and performance during experiments (FR33, FR34).

**Acceptance Criteria:**

**Given** the core dashboard layout from Story 7.4 is operational
**When** the pipeline is running
**Then** the dashboard displays: safety state indicator (color-coded: green=COLLABORATIVE, yellow=HOLD, blue=RECOVERY, red=FALLBACK), real-time separation distance plot (line chart), and verification latency histogram
**And** safety state transitions are shown with timestamp and reason
**And** experiment progress is displayed: cycle count, elapsed time
**And** all panels update at 5Hz (NFR5)
**And** unit tests verify each panel renders correctly with mock data

### Story 7.6: CSV/JSON Export for Publication

As a researcher,
I want to export experiment results as clean CSV and JSON files suitable for analysis and publication,
So that I can generate tables and figures for the journal paper (FR36).

**Acceptance Criteria:**

**Given** an experiment has completed and metrics/traces are saved
**When** the researcher requests export (via dashboard button or CLI command)
**Then** a summary CSV is generated with per-cycle aggregated metrics: cycle number, anomaly count by type, throughput percentage, average verification latency, collision count
**And** a summary JSON is generated with experiment metadata (config, approach, model version, Maude spec version) and aggregate statistics
**And** the export files are saved to `experiments/results/{run_id}/` alongside raw data
**And** the export format is consistent across runs to enable cross-run comparison
**And** unit tests verify export format matches expected schema

---

## Epic 8: Experiment Management & Three-Way Comparison

### Story 8.1: End-to-End Pipeline Orchestration

As a researcher,
I want to run the full neuro-symbolic pipeline end-to-end without manual intervention,
So that the detect → recover → verify → execute loop runs autonomously for complete experiment cycles (FR27).

**Acceptance Criteria:**

**Given** all pipeline components from Epics 1-7 are deployed
**When** the `experiment_node.py` starts an experiment via the ExperimentControl service
**Then** the `experiment_manager.py` orchestrates the full loop: scene starts → camera publishes → AI detects anomalies → AI proposes recovery → Maude verifies → controller executes → metrics logged
**And** the loop runs continuously for the configured number of cycles without manual intervention
**And** the experiment manager handles cycle transitions (scene reset between cycles)
**And** any component failure triggers the fallback chain automatically (no manual recovery needed)
**And** integration test with mock components verifies: start experiment → run 5 cycles → stop experiment completes without errors

### Story 8.2: Three-Way Comparison Configuration

As a researcher,
I want to configure and run three-way comparison experiments using the same scenario with different control strategies,
So that I can quantitatively compare Pure ML, Conservative ISO, and Neuro-Symbolic approaches (FR28).

**Acceptance Criteria:**

**Given** the pipeline orchestration from Story 8.1 is operational
**When** the `comparison_runner.py` is configured with a comparison experiment
**Then** it runs the same scenario three times using the three launch files: `full_pipeline.launch.py` (neuro-symbolic), `pure_ml.launch.py` (AI without Maude), `conservative_iso.launch.py` (fixed ISO parameters only)
**And** all three runs use identical: scenario YAML, task YAML, random seed, cycle count, and avatar trajectories (NFR19)
**And** only the control strategy changes between runs
**And** results are saved in separate `{run_id}` directories with the approach name embedded in the run ID
**And** the comparison runner generates a comparison summary showing key metrics side-by-side
**And** unit tests verify config validation rejects mismatched scenarios across approaches

### Story 8.3: Batch Experiment Execution

As a researcher,
I want to run batch experiments with configurable cycle counts and collect aggregated metrics,
So that I have statistically significant data for publication (FR29).

**Acceptance Criteria:**

**Given** the experiment orchestration from Story 8.1 is operational
**When** a batch experiment configuration specifies N cycles (e.g., 50, 100, 500)
**Then** the experiment manager runs all N cycles sequentially with scene resets between cycles
**And** metrics are aggregated at experiment completion: mean, std dev, min, max for throughput, verification latency, anomaly counts
**And** the aggregated summary is saved to `experiments/results/{run_id}/summary.json`
**And** progress is reported during execution (current cycle / total cycles)
**And** if a cycle fails, the failure is logged and the experiment continues with the next cycle (resilient batch execution)
**And** unit tests verify aggregation math and resilient execution on simulated cycle failure

### Story 8.4: Experiment Reproducibility

As a researcher,
I want to reproduce any experiment exactly by reloading its configuration and scenario files,
So that reviewers and committee members can verify my results (FR30).

**Acceptance Criteria:**

**Given** a completed experiment with saved results
**When** the researcher reloads the experiment's `metadata.yaml` and configuration files
**Then** `config_validator.py` validates all referenced files exist (task YAML, scenario YAML, Maude spec, model weights)
**And** the experiment metadata captures: experiment config path, task config path, scenario config path, Maude spec version (hash), model weights version (hash), random seed, Python/ROS2/Isaac Sim versions (NFR17)
**And** re-running with identical configuration and fixed random seed produces identical results (NFR16)
**And** the metadata file is auto-generated at experiment start and saved to `experiments/results/{run_id}/metadata.yaml`
**And** unit tests verify metadata completeness and config validator catches missing files

### Story 8.5: Modular Assembly Task Definitions

As a researcher,
I want to define multiple assembly task scenarios as modular configurations,
So that I can extend experiments to new tasks without code changes (FR31).

**Acceptance Criteria:**

**Given** the task configuration system from Epic 2 (Story 2.2) exists
**When** the experiment manager loads a task configuration
**Then** the PCB insertion task (`pcb_insertion.yaml`) is fully defined and operational for MVP experiments
**And** sensor housing (`sensor_housing.yaml`) and cable harness (`ecu_cable_harness.yaml`) task definitions exist as structured templates with placeholder parameters for Phase 2
**And** adding a new task requires only creating a new YAML file — no code changes
**And** the experiment config references the task config by path, enabling any task to be used in any experiment
**And** unit tests verify task loading for all three task definitions (PCB operational, others parse without errors)

### Story 8.6: Cross-Run Metrics Comparison

As a researcher,
I want to compare metrics across experiment runs and across the three comparison approaches,
So that I can generate the three-way comparison table for the journal paper (FR38).

**Acceptance Criteria:**

**Given** multiple experiment runs have completed (at least one per approach)
**When** the researcher requests a comparison (via CLI command or dashboard)
**Then** the system loads summary data from multiple `experiments/results/{run_id}/summary.json` files
**And** it generates a comparison table with rows = metrics (collision rate, throughput, verification latency, anomaly detection rate, recovery success rate) and columns = approaches (Pure ML, Conservative ISO, Neuro-Symbolic)
**And** the comparison includes statistical significance indicators where applicable (e.g., confidence intervals)
**And** the comparison output is saved as both CSV (for LaTeX tables) and JSON (for programmatic access)
**And** the output matches the format needed for the journal paper's three-way comparison table
**And** unit tests verify comparison generation with mock summary data from all three approaches
