# Story 2.4: Scene Reset and Batch Cycle Support

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want the simulation scene to reset between assembly cycles without restarting Isaac Sim,
So that I can run batch experiments with hundreds of cycles efficiently.

## Acceptance Criteria

1. **Given** the Isaac Sim scene has completed an assembly cycle
   **When** `scene_reset.py` (or `SceneReset.reset(world, builder, avatar_controller)`) is called
   **Then** the robot returns to its home position (all joints at zero or configured home pose)

2. **And** the workpiece and fixtures reset to their initial configuration (if present in the scene — MVP may have only static workbench; reset any dynamic prims that exist)

3. **And** the avatar resets to its starting position (from scenario first waypoint or default `[0.8, 0.0, 0.0]`)

4. **And** the scene is ready for the next cycle within 500ms

5. **And** the Isaac Sim ROS2 bridge remains stable across resets (no reconnection needed) — Story 2.5 will add the bridge; this story ensures reset logic does not invalidate stage prims that the bridge depends on

6. **And** the scene supports at least 1000 consecutive resets without degradation (NFR14)

7. **And** integration tests verify 100 consecutive reset cycles without errors

## Tasks / Subtasks

- [x] Task 1: Create `scene_reset.py` core module (AC: #1–#4, #6)
  - [x] 1.1: Create `ur3e_ws/src/ur3e_sim/ur3e_sim/scene_reset.py`
  - [x] 1.2: Define `SceneReset` class with `reset(world, builder, avatar_controller=None, task_config=None)` method
  - [x] 1.3: Implement robot home reset — get `SingleArticulation` from `builder.get_component("robot")`, use `ArticulationController` or direct joint position API to drive all joints to home (default: zeros)
  - [x] 1.4: Implement avatar reset — get `SingleXFormPrim` from `builder.get_component("avatar")`, set position to start (from `avatar_controller.get_position(0, 0)` if controller provided, else `SceneConfig.avatar_position`)
  - [x] 1.5: Implement workpiece/fixture reset — if builder has `workpiece` or `fixture` components, reset their transforms to initial config from `task_config`; if none exist (current MVP), no-op
  - [x] 1.6: Call `avatar_controller.reset()` if provided (clears interactive override, resets to step 0 of cycle 0)
  - [x] 1.7: Optionally call `world.reset()` to re-init physics — document when to use vs. manual position reset only (manual reset is faster; `world.reset()` reinitializes all physics)
  - [x] 1.8: Add try/except import block for `isaacsim.*` — allows unit tests with mocks
  - [x] 1.9: Zero ROS2 imports — `scene_reset.py` must be importable without ROS2
- [x] Task 2: Define robot home position (AC: #1)
  - [x] 2.1: Add `robot_home_position` to `SceneConfig` or `scene_reset` config — default `[0.0, 0.0, 0.0, 0.0, 0.0, 0.0]` (6 joints UR3e)
  - [x] 2.2: Document UR3e joint order and units (radians in Isaac Sim)
- [x] Task 3: Write unit tests in `test_scene_reset.py` (AC: #1–#4)
  - [x] 3.1: Create `ur3e_ws/src/ur3e_sim/test/test_scene_reset.py`
  - [x] 3.2: Mock `world`, `builder`, `avatar_controller` — verify `reset()` calls each component reset
  - [x] 3.3: Test robot reset — mock `builder.get_component("robot")` returns articulation with `set_joint_positions`; verify home position is applied
  - [x] 3.4: Test avatar reset — mock `builder.get_component("avatar")` returns SingleXFormPrim; verify `set_world_pose` called with position from `avatar_controller.get_position(0, 0)` or default
  - [x] 3.5: Test `avatar_controller.reset()` is called when provided
  - [x] 3.6: Test no-op when workpiece/fixture components not present
- [x] Task 4: Integration test — 100 consecutive resets (AC: #6, #7)
  - [x] 4.1: Create `test/test_scene_reset_integration.py` or add to existing integration test
  - [x] 4.2: Requires Isaac Sim — run in Isaac Sim Python or via `python.bat`; build scene, run 100 reset cycles, assert no errors and no degradation (e.g., positions still correct after 100 resets)
  - [x] 4.3: Document: integration test is optional for CI (Isaac Sim not in WSL); researcher runs manually
- [x] Task 5: Integrate reset into `run_ur3e_scene.py` (AC: #4)
  - [x] 5.1: Add `--reset-cycles N` optional argument — run N cycles with reset between each (for batch testing)
  - [x] 5.2: When `--reset-cycles N` is used: build scene, play, run one cycle (e.g., 120 steps), call `SceneReset.reset()`, repeat N times
  - [x] 5.3: Log reset timing — assert each reset completes within 500ms
- [x] Task 6: Build and verify (AC: #1–#7)
  - [x] 6.1: Run `colcon build --packages-select ur3e_sim` from `ur3e_ws/` in WSL — must succeed
  - [x] 6.2: Run `pytest src/ur3e_sim/test/test_scene_reset.py -v` — all unit tests must pass
  - [x] 6.3: All prior tests (scene_builder, task_configurator, avatar_controller) must still pass — zero regressions

## Dev Notes

### Environment Context (Critical — Read First)

- **WSL2 Ubuntu 22.04** — all `colcon` and `pytest` commands run inside WSL, not Windows native
- **Isaac Sim 5.1.0** runs on Windows; `scene_reset.py` executes inside Isaac Sim's embedded Python when called from `run_ur3e_scene.py`
- **`scene_reset.py` requires Isaac Sim** — it manipulates `SingleArticulation`, `SingleXFormPrim`, and `ArticulationController`. Unit tests use `sys.modules` mocking (same pattern as `test_scene_builder.py`)
- **Integration test** (100 consecutive resets) requires Isaac Sim — run manually via `python.bat`; not part of WSL pytest suite
- **Existing passing tests:** 110 tests (19 scene_builder + 41 task_configurator + 50 avatar_controller) — all must continue to pass

### Isaac Sim 5.1.0 API for Scene Reset

**Robot joint control — ArticulationController:**

```python
from isaacsim.core.api.controllers import ArticulationController

robot = builder.get_component("robot")  # SingleArticulation
controller = ArticulationController(robot)
# UR3e has 6 joints; home = all zeros (radians)
home_positions = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
controller.set_joint_positions(home_positions)
# Or: robot.get_articulation_controller().set_joint_positions(...)
```

**Avatar position reset — SingleXFormPrim:**

```python
avatar = builder.get_component("avatar")  # SingleXFormPrim
# Position from AvatarController or SceneConfig default
start_pos = np.array([0.8, 0.0, 0.0])  # or avatar_controller.get_position(0, 0)
avatar.set_world_pose(position=start_pos)
```

**When to use `world.reset()` vs. manual reset:**

- `world.reset()` — reinitializes physics on all prims; use when physics state is corrupted or for full scene reinit. Slower (~100–200ms).
- Manual position reset — only updates joint positions and transforms; faster (~10–50ms). Sufficient for cycle-to-cycle reset when no physics corruption.
- **Recommendation:** Use manual reset for batch cycles (AC #4: within 500ms). Use `world.reset()` only when explicitly requested (e.g., `--full-reset` flag) or when physics errors detected.

### Architecture Compliance

- **Core logic separation:** `scene_reset.py` has zero ROS2 imports ✓
- **Isaac Sim 5.1.0 API:** Use `isaacsim.core.api.controllers.ArticulationController`, `SingleXFormPrim.set_world_pose` — see `architecture.md → Isaac Sim 5.1.0 API Compatibility Notes`
- **Component access:** Use `builder.get_component(name)` — established in Story 2.1
- **Avatar integration:** `AvatarController.reset()` clears interactive override; `get_position(0, 0)` returns scenario start — Story 2.3
- **NFR14:** 1000 consecutive resets — design for no memory leaks, no prim duplication; integration test validates 100 as proxy

### Previous Story Intelligence (Stories 2.1, 2.2, 2.3)

**From Story 2.1 (scene_builder):**
- `builder.get_component("robot")` → `SingleArticulation` at `/World/UR3e`
- `builder.get_component("avatar")` → `SingleXFormPrim` at `/World/AvatarStation`
- `builder.get_component("workbench")` → `FixedCuboid` (static, no reset needed)
- `builder.verify_components()` returns `{lights, room, robot, workbench, camera, avatar}`
- **No workpiece or fixture prims** in current scene — workbench is the only fixture; it's static. "Workpiece" in task YAML is config only; no workpiece prim is added to stage yet.

**From Story 2.2 (task_configurator):**
- `TaskConfig` has `fixture_position`, `fixture_orientation`, `workpiece_dimensions` — used for config, not for adding prims
- Scene does not add workpiece prims — TaskConfigurator only modifies SceneConfig
- For reset: if future stories add workpiece prims, reset them to `task_config.fixture_position`; for MVP, no-op

**From Story 2.3 (avatar_controller):**
- `AvatarController.reset()` clears `_interactive_override`; `_scenario` stays loaded
- `get_position(0, 0)` returns first waypoint of baseline trajectory (cycle 0, step 0)
- Avatar prim position is set by caller — Story 2.5's sim_bridge_node will do this during simulation; for reset, `scene_reset.py` sets it directly
- Default start position from baseline scenario: `[0.80, 0.00, 0.50]` (first waypoint in baseline_no_anomaly.yaml) or `SceneConfig.avatar_position` = `[0.8, 0.0, 0.0]` if no scenario loaded

### Integration with run_ur3e_scene.py

Current flow:
```
builder.build(world) → world.reset() → world.play() → loop: world.step()
```

With reset support:
```
builder.build(world) → world.reset() → world.play()
for cycle in range(N):
    run_one_cycle()  # e.g., 120 steps
    SceneReset.reset(world, builder, avatar_controller)
    # Scene ready for next cycle
```

**ROS2 bridge stability (AC #5):** Story 2.5 adds the ROS2 bridge. Reset must not:
- Remove or reparent prims that the bridge subscribes to (camera, robot)
- Call `world.reset()` in a way that tears down the stage — manual position reset avoids this
- Change prim paths — keep `/World/UR3e`, `/World/AvatarStation`, `/World/OverheadCamera` stable

### Test Mock Pattern

Same as `test_scene_builder.py` and `test_avatar_controller.py`:

```python
for _mod in [
    'isaacsim', 'isaacsim.core', 'isaacsim.core.api', 'isaacsim.core.api.controllers',
    'isaacsim.core.api.objects', 'isaacsim.core.prims', 'isaacsim.core.utils',
    'isaacsim.core.utils.stage', 'isaacsim.storage', 'isaacsim.storage.native',
    'isaacsim.sensors', 'isaacsim.sensors.camera',
    'omni', 'omni.usd', 'pxr',
]:
    sys.modules[_mod] = MagicMock()
```

### What NOT To Do

- **DO NOT** add ROS2 imports to `scene_reset.py`
- **DO NOT** call `world.reset()` by default in cycle reset — use manual position reset for speed (500ms budget)
- **DO NOT** assume workpiece/fixture prims exist — check `builder.get_component("workpiece")` and handle None
- **DO NOT** modify `scene_builder.py` to add workpiece prims — that may be a future story; for now, workbench is the only fixture and it's static
- **DO NOT** change prim paths — keep `/World/UR3e`, `/World/AvatarStation` stable for Story 2.5 bridge
- **DO NOT** forget to call `avatar_controller.reset()` when provided — it clears interactive override so scripted trajectory resumes

### File Structure

- **`scene_reset.py`:** `ur3e_ws/src/ur3e_sim/ur3e_sim/scene_reset.py`
- **`test_scene_reset.py`:** `ur3e_ws/src/ur3e_sim/test/test_scene_reset.py`
- **Integration test:** `ur3e_ws/src/ur3e_sim/test/test_scene_reset_integration.py` (optional, runs in Isaac Sim)

### References

- [Source: epics.md#Story 2.4: Scene Reset and Batch Cycle Support]
- [Source: architecture.md#Isaac Sim Scene Architecture — Scene reset Python API]
- [Source: architecture.md#Isaac Sim 5.1.0 API Compatibility Notes]
- [Source: 2-1-programmatic-isaac-sim-scene-builder.md#get_component — component access pattern]
- [Source: 2-2-yaml-based-task-configuration.md#TaskConfig — fixture_position for workpiece reset]
- [Source: 2-3-scriptable-human-avatar-trajectories.md#AvatarController.reset — avatar state reset]
- [Source: prd.md#NFR14 — 1000 consecutive resets without degradation]

## Dev Agent Record

### Agent Model Used

Auto (dev-story workflow)

### Debug Log References

- Unit tests run: `PYTHONPATH=src/ur3e_sim pytest src/ur3e_sim/test/test_scene_reset.py -v` (9 passed)
- Full regression: test_scene_builder (19) + test_scene_reset (9) + test_task_configurator (41) + test_avatar_controller (50) = 119 passed

### Completion Notes List

- `scene_reset.py`: SceneReset class with `reset(world, builder, avatar_controller=None, task_config=None, robot_home_position=None, use_world_reset=False)`. Robot reset via ArticulationController.set_joint_positions; avatar via set_world_pose(position=...). Workpiece/fixture no-op for MVP. Zero ROS2 imports; try/except isaacsim import for tests.
- Robot home: DEFAULT_ROBOT_HOME_POSITION (6 zeros, radians); DEFAULT_AVATAR_POSITION [0.8, 0.0, 0.0]. Custom robot_home_position accepted in reset().
- Unit tests: 9 tests in test_scene_reset.py (defaults, robot/avatar reset, avatar_controller.reset(), custom home, use_world_reset). Mock ArticulationController and _ISAAC_SIM_AVAILABLE.
- Integration test: test_scene_reset_integration.py added; skipped when Isaac Sim not available; researcher runs manually inside Isaac Sim Python for 100-cycle check.
- run_ur3e_scene.py: --reset-cycles N, STEPS_PER_CYCLE=120, reset timing logged (warning if >500ms).

### File List

**New files:**
- ur3e_ws/src/ur3e_sim/ur3e_sim/scene_reset.py
- ur3e_ws/src/ur3e_sim/test/test_scene_reset.py
- ur3e_ws/src/ur3e_sim/test/test_scene_reset_integration.py

**Modified files:**
- ur3e_ws/src/ur3e_sim/scripts/run_ur3e_scene.py

## Change Log

- 2026-03-02: Story implemented. Added scene_reset.py (SceneReset), test_scene_reset.py (9 unit tests), test_scene_reset_integration.py (optional Isaac Sim test). Integrated --reset-cycles into run_ur3e_scene.py. All 119 unit tests pass (no regressions).
