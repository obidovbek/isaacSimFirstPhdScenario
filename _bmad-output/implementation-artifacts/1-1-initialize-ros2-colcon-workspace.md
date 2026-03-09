# Story 1.1: Initialize ROS2 Colcon Workspace

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a researcher,
I want a fully initialized ROS2 colcon workspace with all 8 packages created and building successfully,
So that I have the project foundation to develop all framework components.

## Acceptance Criteria

1. **Given** a fresh development environment with ROS2 Humble installed
   **When** the workspace initialization commands are executed
   **Then** the `ur3e_ws/src/` directory contains all 8 packages (`ur3e_msgs`, `ur3e_sim`, `ur3e_ai`, `ur3e_maude`, `ur3e_control`, `ur3e_experiment`, `ur3e_dashboard`, `ur3e_bringup`)

2. **And** `colcon build` completes with zero errors

3. **And** the `maude_specs/`, `experiments/`, `models/`, and `docs/` directories exist

4. **And** a `.gitignore` file excludes `build/`, `install/`, `log/`, `__pycache__/`, and `.pt` model files

5. **And** a `README.md` describes the workspace structure

## Tasks / Subtasks

- [x] Task 1: Create workspace directory structure (AC: #1, #3)
  - [x] 1.1: Create `ur3e_ws/src/` root directory
  - [x] 1.2: Create non-ROS2 directories: `maude_specs/`, `experiments/configs/`, `experiments/tasks/`, `experiments/scenarios/`, `experiments/results/`, `experiments/bags/`, `models/`, `docs/`
- [x] Task 2: Create `ur3e_msgs` package with `ament_cmake` build type (AC: #1, #2)
  - [x] 2.1: Run `ros2 pkg create ur3e_msgs --build-type ament_cmake`
  - [x] 2.2: Create empty `msg/` and `srv/` directories
  - [x] 2.3: Configure `package.xml` with `rosidl_default_generators` build dependency
  - [x] 2.4: Configure `CMakeLists.txt` with rosidl dependencies (no actual messages yet — that's Story 1.2)
- [x] Task 3: Create 6 Python packages with `ament_python` build type (AC: #1, #2)
  - [x] 3.1: `ros2 pkg create ur3e_sim --build-type ament_python --dependencies rclpy ur3e_msgs`
  - [x] 3.2: `ros2 pkg create ur3e_ai --build-type ament_python --dependencies rclpy ur3e_msgs`
  - [x] 3.3: `ros2 pkg create ur3e_maude --build-type ament_python --dependencies rclpy ur3e_msgs`
  - [x] 3.4: `ros2 pkg create ur3e_control --build-type ament_python --dependencies rclpy ur3e_msgs`
  - [x] 3.5: `ros2 pkg create ur3e_experiment --build-type ament_python --dependencies rclpy ur3e_msgs`
  - [x] 3.6: `ros2 pkg create ur3e_dashboard --build-type ament_python --dependencies rclpy ur3e_msgs`
- [x] Task 4: Create `ur3e_bringup` package (AC: #1, #2)
  - [x] 4.1: `ros2 pkg create ur3e_bringup --build-type ament_python --dependencies rclpy`
  - [x] 4.2: Create `launch/` directory inside ur3e_bringup
  - [x] 4.3: Create `config/` directory inside ur3e_bringup
- [x] Task 5: Set up internal package structure for each ament_python package (AC: #1)
  - [x] 5.1: Create `test/` directory in each package
  - [x] 5.2: Create `config/` directory in each package (except ur3e_msgs)
  - [x] 5.3: Verify each package has `__init__.py`, `setup.py`, `setup.cfg`, `package.xml`
- [x] Task 6: Create `.gitignore` (AC: #4)
  - [x] 6.1: Add ROS2 build artifacts: `build/`, `install/`, `log/`
  - [x] 6.2: Add Python artifacts: `__pycache__/`, `*.pyc`, `*.pyo`
  - [x] 6.3: Add model files: `*.pt`, `*.pth`, `*.onnx`
  - [x] 6.4: Add IDE files: `.vscode/`, `.idea/`
  - [x] 6.5: Add OS files: `.DS_Store`, `Thumbs.db`
- [x] Task 7: Create `README.md` (AC: #5)
  - [x] 7.1: Document workspace structure with directory tree
  - [x] 7.2: Document build instructions (`colcon build`)
  - [x] 7.3: Document package responsibilities (one line each)
  - [x] 7.4: Document prerequisites (ROS2 Humble, Python 3.10+)
- [x] Task 8: Verify full build (AC: #2)
  - [x] 8.1: Run `colcon build` from `ur3e_ws/` root
  - [x] 8.2: Verify zero errors, zero warnings (if possible)
  - [x] 8.3: Run `source install/setup.bash` and verify packages are discoverable via `ros2 pkg list | grep ur3e`

## Dev Notes

### Critical Architecture Corrections

**`ur3e_msgs` MUST use `ament_cmake`, NOT `ament_python`:**
- Custom `.msg` and `.srv` files require `rosidl_default_generators` which only works with CMake
- The architecture doc's initialization command incorrectly shows `--build-type ament_python` for ur3e_msgs
- Correct command: `ros2 pkg create ur3e_msgs --build-type ament_cmake`
- All other 7 packages correctly use `ament_python`
- [Source: ROS2 Humble docs - Custom msg/srv files](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.html)

### Core Logic Separation Pattern

All pipeline packages follow this internal structure:
```
ur3e_{pkg}/
  ur3e_{pkg}/
    __init__.py
    {component}_node.py      # ROS2 lifecycle node wrapper (entry point)
    {component}_core.py      # Core logic (ZERO ROS2 imports)
  test/
    test_{component}_core.py  # Unit tests on core logic
  config/
    default_params.yaml
  setup.py
  package.xml
```

**Rule:** `*_node.py` files wrap core logic with ROS2. Core logic classes have zero ROS2 imports — enables unit testing without ROS2 and supports Phase 2 portability.

For Story 1.1, only the skeleton structure is needed — no actual node or core logic files yet.

### ROS2 Naming Conventions

- **Node names:** `snake_case` — `ai_perception_node`, `safety_controller_node`
- **Topic names:** `/ur3e/{category}/{specific}` — `/ur3e/perception/hand_state`
- **Service names:** `/ur3e/{package}/{action}` — `/ur3e/maude/verify_recovery`
- **Python classes:** `PascalCase` — `AnomalyDetector`, `SafetyStateMachine`
- **Python files:** `snake_case.py` — `anomaly_detector.py`
- **Constants:** `UPPER_SNAKE_CASE` — `MAX_VERIFICATION_TIMEOUT_MS = 500`

### Package Dependencies

| Package | Build Type | Dependencies |
|---|---|---|
| `ur3e_msgs` | **ament_cmake** | rosidl_default_generators |
| `ur3e_sim` | ament_python | rclpy, ur3e_msgs |
| `ur3e_ai` | ament_python | rclpy, ur3e_msgs |
| `ur3e_maude` | ament_python | rclpy, ur3e_msgs |
| `ur3e_control` | ament_python | rclpy, ur3e_msgs |
| `ur3e_experiment` | ament_python | rclpy, ur3e_msgs |
| `ur3e_dashboard` | ament_python | rclpy, ur3e_msgs |
| `ur3e_bringup` | ament_python | rclpy |

### Workspace Location

The workspace `ur3e_ws/` should be created at the **project root** level. The complete directory structure from architecture:

```
ur3e_ws/
├── src/
│   ├── ur3e_msgs/        # Message/service definitions (ament_cmake)
│   ├── ur3e_sim/         # Isaac Sim integration
│   ├── ur3e_ai/          # AI pipeline (perception + anomaly + recovery)
│   ├── ur3e_maude/       # Formal verification service
│   ├── ur3e_control/     # Robot controller + safety state machine
│   ├── ur3e_experiment/  # Experiment management
│   ├── ur3e_dashboard/   # Monitoring + metrics
│   └── ur3e_bringup/     # Launch files + configs
├── maude_specs/          # Maude .maude specification files
├── experiments/          # Experiment configs + results
│   ├── configs/
│   ├── tasks/
│   ├── scenarios/
│   ├── results/
│   └── bags/
├── models/               # ML model files (.pt)
├── docs/                 # Documentation
├── .gitignore
└── README.md
```

### Technology Stack

- **ROS2 Distribution:** Humble Hawksbill (LTS)
- **Python Version:** 3.10+ (Humble default)
- **Build System:** colcon
- **Linting:** ruff + mypy
- **Testing:** pytest + launch_testing
- **Configuration format:** YAML

### What NOT To Do

- **DO NOT** create any actual node files, core logic, or message definitions — those are Stories 1.2-1.4
- **DO NOT** use `ament_python` for `ur3e_msgs` — it will fail when message generation is added in Story 1.2
- **DO NOT** add external dependencies (PyTorch, OpenCV, etc.) — those come in later epics
- **DO NOT** create launch file content — Story 1.4 handles launch files
- **DO NOT** add lifecycle node imports — just skeleton `__init__.py` files

### VRAM Note

Development laptop has 6 GB VRAM (RTX 3060 Laptop). Isaac Sim basic scene uses ~2-3 GB. AI models ~1-2 GB. Keep this constraint in mind for later stories but not relevant to Story 1.1.

### Project Structure Notes

- Workspace `ur3e_ws/` aligns with the architecture document's "Complete Project Directory Structure" section
- The `maude_specs/`, `experiments/`, `models/`, `docs/` directories are outside the ROS2 `src/` tree intentionally
- `ur3e_bringup` has `launch/` and `config/` directories (not standard ament_python structure — may need `data_files` in setup.py)

### References

- [Source: architecture.md#Selected Structure: Multi-Package Colcon Workspace]
- [Source: architecture.md#Package Architecture]
- [Source: architecture.md#Workspace Layout]
- [Source: architecture.md#Initialization Command]
- [Source: architecture.md#Complete Project Directory Structure]
- [Source: architecture.md#Python Code Conventions]
- [Source: architecture.md#ROS2 Naming Conventions]
- [Source: architecture.md#Enforcement Guidelines]
- [Source: prd.md#Technology Stack]
- [Source: prd.md#Non-Functional Requirements - Integration]
- [Source: epics.md#Story 1.1: Initialize ROS2 Colcon Workspace]
- [Source: ROS2 Humble - Creating Your First Package](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Creating-Your-First-ROS2-Package.html)
- [Source: ROS2 Humble - Custom msg/srv files](https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.html)

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.5

### Debug Log References

N/A - No debugging required. Implementation completed successfully on first pass.

### Completion Notes List

✅ **Story 1.1 Implementation Completed Successfully**

**Environment:**
- Developed on Windows 11 with WSL2 Ubuntu 22.04
- ROS2 Humble Hawksbill installed in WSL
- All ROS2 commands executed within WSL environment

**Workspace Structure:**
- Created complete ROS2 colcon workspace at project root: `ur3e_ws/`
- Created all 8 required packages: ur3e_msgs (ament_cmake), ur3e_sim, ur3e_ai, ur3e_maude, ur3e_control, ur3e_experiment, ur3e_dashboard, ur3e_bringup (all ament_python)
- Created non-ROS2 directory structure: maude_specs/, experiments/ (with subdirs), models/, docs/

**Critical Implementation Decision:**
- Correctly used `ament_cmake` for ur3e_msgs (not ament_python) to support future message/service generation in Story 1.2
- Added rosidl_default_generators and rosidl_default_runtime dependencies to ur3e_msgs package.xml
- Configured CMakeLists.txt with placeholder for future rosidl_generate_interfaces() call

**Package Configuration:**
- All Python packages (ur3e_sim, ur3e_ai, ur3e_maude, ur3e_control, ur3e_experiment, ur3e_dashboard, ur3e_bringup) created with rclpy and ur3e_msgs dependencies
- Each Python package has standard structure: __init__.py, setup.py, setup.cfg, package.xml, test/, config/
- ur3e_bringup has additional launch/ and config/ directories for system-wide launch files

**Build Verification:**
- `colcon build` completed successfully with 0 errors
- Minor clock skew warning in WSL is expected and does not affect functionality
- All 8 packages verified discoverable via `ros2 pkg list | grep ur3e`

**Documentation:**
- Created comprehensive README.md with workspace structure, build instructions, package responsibilities, and prerequisites
- Created .gitignore excluding ROS2 build artifacts, Python cache, model files, IDE files, and OS files

**Testing:**
- Created comprehensive unit test suite (65 tests) to verify workspace structure
- All tests passed: workspace directories, package structure, dependencies, configuration files
- Test file: `test_workspace_initialization.py` at project root

**Files Modified/Created:**
- Created: ur3e_ws/ (complete workspace with 8 packages)
- Created: .gitignore
- Created: README.md  
- Created: test_workspace_initialization.py
- Modified: ur3e_msgs/package.xml (added rosidl dependencies)
- Modified: ur3e_msgs/CMakeLists.txt (added rosidl configuration)

**Acceptance Criteria Validation:**
✅ AC1: All 8 packages exist in ur3e_ws/src/
✅ AC2: colcon build completes with zero errors
✅ AC3: All required directories exist (maude_specs/, experiments/, models/, docs/)
✅ AC4: .gitignore properly configured
✅ AC5: README.md documents workspace structure

### File List

**New Directories:**
- ur3e_ws/src/ur3e_msgs/ (ament_cmake package)
- ur3e_ws/src/ur3e_sim/ (ament_python package)
- ur3e_ws/src/ur3e_ai/ (ament_python package)
- ur3e_ws/src/ur3e_maude/ (ament_python package)
- ur3e_ws/src/ur3e_control/ (ament_python package)
- ur3e_ws/src/ur3e_experiment/ (ament_python package)
- ur3e_ws/src/ur3e_dashboard/ (ament_python package)
- ur3e_ws/src/ur3e_bringup/ (ament_python package)
- maude_specs/
- experiments/configs/
- experiments/tasks/
- experiments/scenarios/
- experiments/results/
- experiments/bags/
- models/
- docs/
*(ur3e_ws/build/, install/, log/ are gitignored build artifacts — not source files)*

**New Files:**
- .gitignore
- README.md
- test_workspace_initialization.py
- ur3e_ws/src/ur3e_msgs/package.xml
- ur3e_ws/src/ur3e_msgs/CMakeLists.txt
- ur3e_ws/src/ur3e_msgs/msg/ (directory)
- ur3e_ws/src/ur3e_msgs/srv/ (directory)
- ur3e_ws/src/ur3e_sim/package.xml, setup.py, setup.cfg, ur3e_sim/__init__.py, test/, config/
- ur3e_ws/src/ur3e_ai/package.xml, setup.py, setup.cfg, ur3e_ai/__init__.py, test/, config/
- ur3e_ws/src/ur3e_maude/package.xml, setup.py, setup.cfg, ur3e_maude/__init__.py, test/, config/
- ur3e_ws/src/ur3e_control/package.xml, setup.py, setup.cfg, ur3e_control/__init__.py, test/, config/
- ur3e_ws/src/ur3e_experiment/package.xml, setup.py, setup.cfg, ur3e_experiment/__init__.py, test/, config/
- ur3e_ws/src/ur3e_dashboard/package.xml, setup.py, setup.cfg, ur3e_dashboard/__init__.py, test/, config/
- ur3e_ws/src/ur3e_bringup/package.xml, setup.py, setup.cfg, ur3e_bringup/__init__.py, test/, config/, launch/
