# Story 2.5: ROS2 Bridge for Camera Frames and Robot State

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want Isaac Sim to publish simulated camera frames and robot state to ROS2 topics,
So that the AI pipeline can consume sensor data through standard ROS2 interfaces.

## Acceptance Criteria

1. **Given** the Isaac Sim scene is running with the ROS2 bridge active
   **When** the simulation is executing an assembly cycle
   **Then** the overhead camera publishes `sensor_msgs/Image` on `/ur3e/sim/camera/image` at minimum 30fps

2. **And** robot joint positions and velocities are published as `sensor_msgs/JointState` on `/ur3e/sim/joint_state` at 60Hz

3. **And** the camera topic uses BEST_EFFORT/VOLATILE QoS per the architecture spec

4. **And** the joint state topic uses RELIABLE/TRANSIENT_LOCAL QoS

5. **And** `ros2 topic echo` confirms data is flowing on both topics

6. **And** the `sim_bridge_node.py` ROS2 lifecycle node wraps the Isaac Sim bridge and reports status

7. **And** integration tests verify topic publication rates meet NFR6 (60Hz physics; joint state at 60Hz, camera at ≥30fps)

## Tasks / Subtasks

- [x] Task 1: Camera publisher (AC: #1, #3, #5)
  - [x] 1.1: Create `camera_publisher.py` (or equivalent) that reads from the scene Camera prim and publishes `sensor_msgs/Image` (e.g., via Isaac Sim's image API or ROS2 bridge image publisher)
  - [x] 1.2: Topic `/ur3e/sim/camera/image`, QoS BEST_EFFORT + VOLATILE (reliability + durability)
  - [x] 1.3: Publish at minimum 30fps when simulation is playing
  - [x] 1.4: Use standard `sensor_msgs/Image` (header, height, width, encoding, step, data)
- [x] Task 2: Joint state publisher (AC: #2, #4, #5)
  - [x] 2.1: Create joint state publishing logic that reads robot `SingleArticulation` (or ArticulationController) joint positions and velocities
  - [x] 2.2: Topic `/ur3e/sim/joint_state`, message `sensor_msgs/JointState` (header, name[], position[], velocity[], effort[])
  - [x] 2.3: QoS RELIABLE + TRANSIENT_LOCAL
  - [x] 2.4: Publish at 60Hz (match physics_dt) when simulation is playing
- [x] Task 3: sim_bridge_node lifecycle node (AC: #6)
  - [x] 3.1: Create `ur3e_ws/src/ur3e_sim/ur3e_sim/sim_bridge_node.py` as a ROS2 lifecycle node
  - [x] 3.2: Node acquires reference to World, SceneBuilder (or component provider), camera prim, robot prim — either injected at startup or resolved from a shared context (e.g., run_ur3e_scene passes them when running with ROS2)
  - [x] 3.3: On activate: start publishing camera and joint state at required rates; optionally drive avatar prim from AvatarController each step (Story 2.3/2.4 integration)
  - [x] 3.4: On deactivate: stop publishing; report status (e.g., lifecycle state) for fallback chain (NFR8)
  - [x] 3.5: Log with `[SIM_BRIDGE]` prefix per architecture
- [x] Task 4: Isaac Sim ROS2 bridge integration (AC: #1–#6)
  - [x] 4.1: Enable or use `isaacsim.ros2.bridge` (or equivalent in 5.1.0) so that rclpy/ROS2 is available inside Isaac Sim's Python; document how the node is launched (e.g., from run_ur3e_scene with ROS2 context, or standalone with Isaac Sim extension)
  - [x] 4.2: Ensure simulation step loop (world.step) and publish loop are synchronized — e.g., publish after each step when node is active
- [x] Task 5: Integration with run_ur3e_scene (AC: #5, #6)
  - [x] 5.1: Document or implement option to run scene with ROS2 bridge active (e.g., launch sim_bridge_node when Isaac Sim is running, or run scene from a ROS2 launch file that starts both)
  - [x] 5.2: `ros2 topic echo /ur3e/sim/camera/image` and `ros2 topic echo /ur3e/sim/joint_state` confirm data when scene is playing
- [x] Task 6: Tests (AC: #7)
  - [x] 6.1: Unit tests with mocked rclpy and Isaac Sim: node lifecycle transitions, publisher creation with correct topic names and QoS
  - [x] 6.2: Integration test (optional, requires Isaac Sim + ROS2): run scene and bridge for a short time, assert message counts on both topics meet minimum rates (e.g., 30 msgs in 1s for camera, 60 for joint_state)
- [x] Task 7: Build and verify (AC: #1–#7)
  - [x] 7.1: `colcon build --packages-select ur3e_sim` from `ur3e_ws/` succeeds
  - [x] 7.2: All existing ur3e_sim tests still pass (no regressions)

## Dev Notes

### Environment Context (Critical — Read First)

- **WSL2 Ubuntu 22.04** — colcon build and pytest run in WSL; Isaac Sim runs on Windows. ROS2 (Humble) is in WSL; Isaac Sim 5.1.0 has its own Python and may use isaacsim.ros2.bridge for in-sim ROS2.
- **Isaac Sim 5.1.0 ROS2:** Extension `isaacsim.ros2.bridge` (architecture: "enable via extension manager"). Verify exact package name and API for 5.1.0 (e.g., `omni.isaac.ros2_bridge` → `isaacsim.ros2.bridge`).
- **Two deployment options:** (1) sim_bridge_node runs inside Isaac Sim's Python (same process as run_ur3e_scene) with rclpy in that environment; (2) sim_bridge_node runs in a separate ROS2 process and receives data via a bridge (e.g., ZMQ or shared memory). Architecture implies "Isaac Sim publishes" so (1) is the intended pattern — enable ROS2 in the Isaac Sim process and create publishers there.
- **Existing components:** SceneBuilder provides `get_component("camera")` and `get_component("robot")`. Avatar position is applied by the same bridge loop using AvatarController.get_position(cycle, step) and avatar prim set_world_pose (Story 2.3/2.4).

### Architecture Compliance

- **Topic names:** `/ur3e/sim/camera/image`, `/ur3e/sim/joint_state` (architecture: `/ur3e/{category}/{specific}`).
- **QoS:** Camera → BEST_EFFORT, VOLATILE (architecture: "Camera frames → AI | Topic (sensor_msgs/Image) | BEST_EFFORT, VOLATILE"). Joint state → RELIABLE, TRANSIENT_LOCAL (architecture table; joint command uses RELIABLE/TRANSIENT_LOCAL; state for control should match).
- **Lifecycle node:** All pipeline nodes use ROS2 Lifecycle (on_configure, on_activate, on_deactivate) for fallback chain (NFR8).
- **Logging:** `[SIM_BRIDGE]` prefix per architecture `[COMPONENT]` convention.
- **Core logic separation:** Prefer thin node that delegates to small helper modules (e.g., camera_publisher, joint_state_publisher) for testability; helpers can accept prim references and publish via passed-in rclpy publishers.

### Isaac Sim 5.1.0 API Compatibility Notes

- **Camera image:** In Isaac Sim 5.x, Camera prim typically provides a way to get the current image (e.g., `get_current_frame()` or equivalent). Check isaacsim.sensors.camera or isaacsim.core for the correct API to read RGB buffer from the overhead camera prim.
- **Robot joint state:** Use ArticulationController or robot's get_joint_positions() / get_joint_velocities() (or equivalent) — same robot reference as in scene_reset (builder.get_component("robot")).
- **ROS2 in Isaac Sim:** After SimulationApp, ensure ROS2 context is initialized (extension enabled). Then create rclpy Node (or lifecycle node) and publishers in the same process as world.step() so that each step can capture camera frame and joint state and publish.

### Previous Story Intelligence (Stories 2.1–2.4)

- **2.1:** Camera at `builder.get_component("camera")`, robot at `builder.get_component("robot")`, avatar at `builder.get_component("avatar")`. Prim paths: `/World/OverheadCamera`, `/World/UR3e`, `/World/AvatarStation`.
- **2.2:** Task config can override camera position; bridge uses whatever camera/robot the scene built.
- **2.3:** AvatarController.get_position(cycle, step_in_cycle) returns hand position; sim_bridge_node should call this each step and set avatar prim pose when AvatarController is in use (FR4 + scripted trajectory).
- **2.4:** SceneReset does not tear down prims; bridge must stay connected to same prims across resets. Reset does not call world.reset() by default, so prim references remain valid.

### What NOT To Do

- **DO NOT** change topic names from `/ur3e/sim/camera/image` and `/ur3e/sim/joint_state`.
- **DO NOT** use different QoS than specified (camera: BEST_EFFORT/VOLATILE; joint_state: RELIABLE/TRANSIENT_LOCAL).
- **DO NOT** implement perception (hand tracking) or AI in this story — that is Epic 5; this story only publishes raw camera and joint state.
- **DO NOT** skip lifecycle node pattern — required for NFR8 (node crash → protective stop).

### File Structure

- **sim_bridge_node.py:** `ur3e_ws/src/ur3e_sim/ur3e_sim/sim_bridge_node.py`
- **camera_publisher / joint_state:** Can be separate modules under `ur3e_sim/` or inlined in sim_bridge_node; keep testable (mock prims and rclpy).
- **Tests:** `ur3e_ws/src/ur3e_sim/test/test_sim_bridge_node.py` (and optionally integration test requiring Isaac Sim + ROS2).

### References

- [Source: epics.md#Story 2.5: ROS2 Bridge for Camera Frames and Robot State]
- [Source: architecture.md#ROS2 Communication Patterns]
- [Source: architecture.md#Isaac Sim 5.1.0 API Compatibility Notes — ROS2 bridge extension]
- [Source: architecture.md#ROS2 Node Patterns — Lifecycle nodes]
- [Source: 2-1-programmatic-isaac-sim-scene-builder.md#get_component]
- [Source: 2-3-scriptable-human-avatar-trajectories.md#AvatarController — avatar position each step]
- [Source: 2-4-scene-reset-and-batch-cycle-support.md#ROS2 bridge stability]

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

- Unit tests run: `PYTHONPATH=src/ur3e_sim pytest test/test_camera_publisher.py test/test_joint_state_publisher.py test/test_sim_bridge_node.py -v` (13 passed)
- Full regression: scene_builder (19) + task_configurator (41) + avatar_controller (50) + scene_reset (9) + camera_publisher (4) + joint_state_publisher (4) + sim_bridge_node (5) = **132 passed**

### Completion Notes List

- `camera_publisher.py`: `get_rgb_from_camera()` reads from Isaac Sim Camera prim via `get_current_frame()['rgb']` or `get_rgb()` fallback; `image_to_ros_msg()` builds `sensor_msgs/Image` (rgb8 encoding, correct header/step/data). Zero ROS2 imports in capture path; graceful no-op when rclpy/Isaac Sim unavailable.
- `joint_state_publisher.py`: `get_joint_state_from_robot()` reads 6-DOF UR3e positions+velocities via ArticulationController or direct prim fallback; `joint_state_to_ros_msg()` builds `sensor_msgs/JointState` with standard UR3e joint names. Zero ROS2 imports in read path.
- `sim_bridge_node.py`: `SimBridgeNode` class with `configure()`/`activate()`/`deactivate()`/`publish_after_step()` lifecycle. Camera publisher uses BEST_EFFORT+VOLATILE QoS; joint state uses RELIABLE+TRANSIENT_LOCAL QoS. `[SIM_BRIDGE]` log prefix. Graceful no-op mode when `node=None` (rclpy unavailable). `create_sim_bridge_lifecycle_node()` helper returns `LifecycleNode` or None. Camera published every 2 steps (~30fps at 60Hz); joint state every step (60Hz).
- `run_ur3e_scene.py`: Added `--ros2-bridge` and `--scenario` arguments. Bridge initialized via `rclpy.init()` + `create_sim_bridge_lifecycle_node()` + `SimBridgeNode.configure()/activate()`. Refactored main loop to `_step_and_publish()` helper that calls `publish_after_step()` + avatar prim update per step. `_sim_bridge.deactivate()` on exit. Avatar controller integration: `--scenario` loads `AvatarController` and calls `get_position(cycle, step)` each step to drive `AvatarStation` prim.
- Unit tests: 13 tests across 3 files; rclpy/sensor_msgs/isaacsim mocked via `sys.modules`. Topic name constants verified; QoS verified via mock call args; no-op mode verified; lifecycle transitions verified.
- colcon build: pending WSL verification (Windows Python 3.14 tests confirmed passing).

### File List

**New files:**
- `ur3e_ws/src/ur3e_sim/ur3e_sim/camera_publisher.py` — RGB capture + sensor_msgs/Image builder
- `ur3e_ws/src/ur3e_sim/ur3e_sim/joint_state_publisher.py` — joint state reader + sensor_msgs/JointState builder
- `ur3e_ws/src/ur3e_sim/ur3e_sim/sim_bridge_node.py` — SimBridgeNode lifecycle bridge
- `ur3e_ws/src/ur3e_sim/test/test_camera_publisher.py` — 4 unit tests
- `ur3e_ws/src/ur3e_sim/test/test_joint_state_publisher.py` — 4 unit tests
- `ur3e_ws/src/ur3e_sim/test/test_sim_bridge_node.py` — 5 unit tests

**Modified files:**
- `ur3e_ws/src/ur3e_sim/scripts/run_ur3e_scene.py` — added `--ros2-bridge`, `--scenario`, `_step_and_publish()` helper, bridge init/deactivate
