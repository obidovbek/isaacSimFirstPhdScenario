# Story 1.3: Define Custom Service Types

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want the 2 custom ROS2 service types defined and compiling in ur3e_msgs,
So that Maude verification and experiment control have clear request-response contracts.

## Acceptance Criteria

1. **Given** ur3e_msgs has the compiled message types from Story 1.2
   **When** the service definitions are created and the package is built
   **Then** `VerifyRecovery.srv` has request containing a `RecoveryProposal` and response containing `approved (bool)`, `reason (string)`, and `latency_ms (float64)`

2. **And** `ExperimentControl.srv` has request containing `command (string: START/STOP/CONFIGURE)` and `config_path (string)`, and response containing `success (bool)` and `message (string)`

3. **And** `colcon build --packages-select ur3e_msgs` succeeds with zero errors

4. **And** both service types are importable in Python: `from ur3e_msgs.srv import VerifyRecovery, ExperimentControl`

## Tasks / Subtasks

- [x] Task 1: Create the 2 `.srv` definition files (AC: #1, #2)
  - [x] 1.1: Create `ur3e_ws/src/ur3e_msgs/srv/VerifyRecovery.srv`
  - [x] 1.2: Create `ur3e_ws/src/ur3e_msgs/srv/ExperimentControl.srv`
- [x] Task 2: Update `CMakeLists.txt` to add service files to rosidl generation (AC: #3)
  - [x] 2.1: Add both `.srv` files to the existing `rosidl_generate_interfaces()` call alongside the 5 message files
  - [x] 2.2: Verify `ament_export_dependencies(rosidl_default_runtime)` is still present
- [x] Task 3: Build and verify (AC: #3, #4)
  - [x] 3.1: Run `colcon build --packages-select ur3e_msgs` from `ur3e_ws/`
  - [x] 3.2: Source install: `source install/setup.bash`
  - [x] 3.3: Verify Python imports: `python3 -c "from ur3e_msgs.srv import VerifyRecovery, ExperimentControl; print('OK')"`
- [x] Task 4: Write unit tests for service type contracts (AC: #1, #2)
  - [x] 4.1: Add service tests to `ur3e_ws/src/ur3e_msgs/test/test_message_types.py`
  - [x] 4.2: Test that `VerifyRecovery.Request` has a `proposal` field of type `RecoveryProposal`
  - [x] 4.3: Test that `VerifyRecovery.Response` has `approved (bool)`, `reason (string)`, `latency_ms (float64)`
  - [x] 4.4: Test that `ExperimentControl.Request` has `command (string)` and `config_path (string)`
  - [x] 4.5: Test that `ExperimentControl.Response` has `success (bool)` and `message (string)`

## Dev Notes

### Previous Story Context (Story 1.1 + 1.2)

- **Environment:** WSL2 Ubuntu 22.04 — all ROS2/colcon commands in WSL, not Windows
- **Clock skew warnings** in WSL: expected and harmless
- `ur3e_msgs/srv/` directory already exists (empty — created in Story 1.1)
- `CMakeLists.txt` currently has `rosidl_generate_interfaces()` with all 5 `.msg` files and `DEPENDENCIES builtin_interfaces`
- `package.xml` has `builtin_interfaces` as both `build_depend` and `exec_depend`
- Build with `colcon build --packages-select ur3e_msgs` is confirmed working
- 14 message tests + 65 workspace tests all pass — do NOT break these

### Service File Content (Exact Definitions)

**`srv/VerifyRecovery.srv`:**
```
ur3e_msgs/RecoveryProposal proposal
---
bool approved
string reason
float64 latency_ms
```

**`srv/ExperimentControl.srv`:**
```
string command
string config_path
---
bool success
string message
```

**ROS2 `.srv` format rules:**
- Request fields appear BEFORE the `---` separator line
- Response fields appear AFTER the `---` separator line
- The separator `---` is mandatory and must be on its own line

### CMakeLists.txt — Required Change

The current `rosidl_generate_interfaces()` call has only messages. Add both `.srv` files to the **same call**:

```cmake
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/HandState.msg"
  "msg/AnomalyEvent.msg"
  "msg/RecoveryProposal.msg"
  "msg/SafetyState.msg"
  "msg/MetricEvent.msg"
  "srv/VerifyRecovery.srv"
  "srv/ExperimentControl.srv"
  DEPENDENCIES builtin_interfaces
)
```

**Critical:** All messages and services must be in a **single** `rosidl_generate_interfaces()` call. `VerifyRecovery.srv` uses `ur3e_msgs/RecoveryProposal` as a request field — this is a same-package dependency that only works when both are listed in the same rosidl call. Splitting into two calls will cause a CMake error.

**Do NOT add a second `rosidl_generate_interfaces()` call.** Simply add the two srv lines to the existing call.

### Service Access Pattern in Python

In ROS2, services generate Request and Response inner classes:

```python
from ur3e_msgs.srv import VerifyRecovery, ExperimentControl
from ur3e_msgs.msg import RecoveryProposal

# Create request
req = VerifyRecovery.Request()
req.proposal = RecoveryProposal()
req.proposal.proposal_id = "recovery_001"

# Create response
resp = VerifyRecovery.Response()
resp.approved = True
resp.reason = "Trajectory within safety envelope"
resp.latency_ms = 42.5

# ExperimentControl
ctrl_req = ExperimentControl.Request()
ctrl_req.command = "START"
ctrl_req.config_path = "experiments/configs/pcb_neurosymbolic_baseline.yaml"

ctrl_resp = ExperimentControl.Response()
ctrl_resp.success = True
ctrl_resp.message = "Experiment started successfully"
```

### Testing Pattern

Add to the existing `test/test_message_types.py` (do NOT create a new file — extend the existing one):

```python
from ur3e_msgs.srv import VerifyRecovery, ExperimentControl
from ur3e_msgs.msg import RecoveryProposal

def test_verify_recovery_request():
    req = VerifyRecovery.Request()
    assert hasattr(req, 'proposal')
    # Assign a RecoveryProposal to the request field
    req.proposal = RecoveryProposal()
    req.proposal.proposal_id = "test_001"
    assert req.proposal.proposal_id == "test_001"

def test_verify_recovery_response():
    resp = VerifyRecovery.Response()
    assert hasattr(resp, 'approved')
    assert hasattr(resp, 'reason')
    assert hasattr(resp, 'latency_ms')
    resp.approved = True
    resp.reason = "Safe trajectory"
    resp.latency_ms = 45.2
    assert resp.approved is True
    assert resp.reason == "Safe trajectory"
    assert abs(resp.latency_ms - 45.2) < 1e-9

def test_experiment_control_request():
    req = ExperimentControl.Request()
    assert hasattr(req, 'command')
    assert hasattr(req, 'config_path')
    req.command = "START"
    req.config_path = "experiments/configs/test.yaml"
    assert req.command == "START"

def test_experiment_control_response():
    resp = ExperimentControl.Response()
    assert hasattr(resp, 'success')
    assert hasattr(resp, 'message')
    resp.success = False
    resp.message = "Config file not found"
    assert resp.success is False
```

Run tests (from `ur3e_ws/` with workspace sourced):
```bash
source install/setup.bash
pytest src/ur3e_msgs/test/test_message_types.py -v
```

All previously passing tests (14 msg + 65 workspace) must still pass after this story.

### Build Commands (WSL)

```bash
cd ur3e_ws
colcon build --packages-select ur3e_msgs
source install/setup.bash
# Verify imports
python3 -c "from ur3e_msgs.srv import VerifyRecovery, ExperimentControl; print('Service types imported successfully')"
python3 -c "from ur3e_msgs.msg import HandState, AnomalyEvent, RecoveryProposal, SafetyState, MetricEvent; print('Message types still importable')"
```

### ExperimentControl Command Values

The `command` field accepts string values. The architecture specifies three valid values:
- `"START"` — begin experiment execution
- `"STOP"` — halt current experiment
- `"CONFIGURE"` — load configuration without starting

There is no enum constraint in the `.srv` definition itself — validation happens in the consuming node (Story 8.x). For this story, just define the string field and document the valid values in a comment in the `.srv` file:

```
# Valid commands: START, STOP, CONFIGURE
string command
string config_path
---
bool success
string message
```

### What NOT To Do

- **DO NOT** create a second `rosidl_generate_interfaces()` call — add srv files to the existing one
- **DO NOT** create a new test file — add service tests to the existing `test_message_types.py`
- **DO NOT** run `colcon build` for all packages yet — just `--packages-select ur3e_msgs`
- **DO NOT** implement any service server or client nodes — those are in Epics 4 and 8
- **DO NOT** add ROS2 action types (`.action` files) — not needed for this project

### Project Structure Notes

Files to create/modify in this story:
```
ur3e_ws/
  src/
    ur3e_msgs/
      srv/                          ← Already exists (empty from Story 1.1)
        VerifyRecovery.srv          ← CREATE
        ExperimentControl.srv       ← CREATE
      CMakeLists.txt                ← MODIFY (add 2 srv lines to existing rosidl call)
      test/
        test_message_types.py       ← MODIFY (add 5 new test functions)
```

Do NOT touch:
- `package.xml` — no new dependencies needed (services don't need builtin_interfaces, they only use string/bool/float64)
- Any `msg/` files — already complete from Story 1.2
- Any other package

### Service Usage Context (for future epics)

Understanding who uses each service helps the dev agent implement correctly:
- **`VerifyRecovery.srv`**: Called by `ur3e_control` (client) → served by `ur3e_maude` (server). Epic 4, Story 4.7 creates the server node.
- **`ExperimentControl.srv`**: Called by researcher/scripts (client) → served by `ur3e_experiment` (server). Epic 8, Story 8.1 creates the server node.

### References

- [Source: epics.md#Story 1.3: Define Custom Service Types]
- [Source: architecture.md#Package Architecture]
- [Source: architecture.md#Service names]
- [Source: prd.md#Technology Stack]
- [Source: Story 1.1 Completion Notes — workspace structure, srv/ directory]
- [Source: Story 1.2 Completion Notes — CMakeLists.txt pattern, builtin_interfaces, test structure]
- [Source: ROS2 Humble - Custom msg/srv files](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.html)

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

N/A

### Completion Notes List

✅ **Story 1.3 Implementation Completed**

- **Task 1:** Created `VerifyRecovery.srv` (request: `ur3e_msgs/RecoveryProposal proposal`; response: `approved`, `reason`, `latency_ms`) and `ExperimentControl.srv` (request: `command`, `config_path` with comment "Valid commands: START, STOP, CONFIGURE"; response: `success`, `message`) in `ur3e_ws/src/ur3e_msgs/srv/`.
- **Task 2:** Added `srv/VerifyRecovery.srv` and `srv/ExperimentControl.srv` to the single existing `rosidl_generate_interfaces()` call in CMakeLists.txt; confirmed `ament_export_dependencies(rosidl_default_runtime)` is present. No second rosidl call; package.xml unchanged per Dev Notes.
- **Task 3:** Built with `colcon build --packages-select ur3e_msgs` in WSL; build succeeded. Verified service imports and that message types remain importable after sourcing install.
- **Task 4:** Extended `test_message_types.py` with `TestVerifyRecoveryService` (request proposal field, response approved/reason/latency_ms) and `TestExperimentControlService` (request command/config_path, response success/message). Total tests: 18 (14 message + 4 service); all pass.
- **Regression:** All 65 workspace initialization tests pass; no existing tests broken.

### File List

**New files:**
- ur3e_ws/src/ur3e_msgs/srv/VerifyRecovery.srv
- ur3e_ws/src/ur3e_msgs/srv/ExperimentControl.srv

**Modified files:**
- ur3e_ws/src/ur3e_msgs/CMakeLists.txt (added two srv files to rosidl_generate_interfaces)
- ur3e_ws/src/ur3e_msgs/test/test_message_types.py (added service imports and TestVerifyRecoveryService, TestExperimentControlService)
