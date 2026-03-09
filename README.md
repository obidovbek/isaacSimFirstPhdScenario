# UR3e Test Case - AI-Enabled Collaborative Robot System

## Overview

This project implements an AI-enabled safety framework for collaborative robotics, combining formal verification (Maude) with machine learning for adaptive human-robot collaboration.

## Prerequisites

- **ROS2 Humble Hawksbill** (LTS)
- **Python 3.10+**
- **Ubuntu 22.04** (recommended)
- **colcon** build system

## Workspace Structure

```
ur3e_ws/
├── src/
│   ├── ur3e_msgs/        # Custom message and service definitions (ament_cmake)
│   ├── ur3e_sim/         # Isaac Sim integration for digital twin
│   ├── ur3e_ai/          # AI perception, anomaly detection, and recovery generation
│   ├── ur3e_maude/       # Formal verification service using Maude
│   ├── ur3e_control/     # Robot controller with safety state machine
│   ├── ur3e_experiment/  # Experiment orchestration and management
│   ├── ur3e_dashboard/   # Real-time monitoring and metrics visualization
│   └── ur3e_bringup/     # Launch files and configuration
├── maude_specs/          # Maude specification files for safety verification
├── experiments/          # Experiment configurations and results
│   ├── configs/          # Experiment configuration files
│   ├── tasks/            # Task definitions
│   ├── scenarios/        # Scenario definitions
│   ├── results/          # Experiment results
│   └── bags/             # ROS2 bag recordings
├── models/               # ML model files (.pt, .pth, .onnx)
└── docs/                 # Documentation
```

## Package Responsibilities

- **ur3e_msgs**: Message and service type definitions for inter-package communication
- **ur3e_sim**: Isaac Sim scene builder, task configuration, and ROS2 bridge
- **ur3e_ai**: AI perception pipeline, anomaly detection, and recovery proposal generation
- **ur3e_maude**: Formal verification service wrapping Maude specifications
- **ur3e_control**: Safety state machine, fallback handler, and verified command executor
- **ur3e_experiment**: End-to-end pipeline orchestration and three-way comparison
- **ur3e_dashboard**: Real-time monitoring dashboard with metrics logging
- **ur3e_bringup**: System launch files and parameter configurations

## Build Instructions

### Build the workspace

```bash
cd ur3e_ws
colcon build
```

### Source the workspace

```bash
source install/setup.bash
```

### Verify packages are discoverable

```bash
ros2 pkg list | grep ur3e
```

Expected output:
```
ur3e_ai
ur3e_bringup
ur3e_control
ur3e_dashboard
ur3e_experiment
ur3e_maude
ur3e_msgs
ur3e_sim
```

## Development

This workspace follows ROS2 best practices with a clear separation between:
- **Core logic**: Pure Python classes with zero ROS2 dependencies (testable independently)
- **Node wrappers**: ROS2 lifecycle nodes that wrap core logic for integration

## Testing

### Workspace structure tests (no ROS2 required)

Run from the project root (these tests validate directory and file structure):

```bash
pytest test_workspace_initialization.py -v
```

### Message/service type tests (requires sourced workspace)

Run from `ur3e_ws/` with the workspace sourced:

```bash
cd ur3e_ws
source install/setup.bash
pytest src/ur3e_msgs/test/test_message_types.py -v
```

### ROS2 package tests (via colcon)

```bash
cd ur3e_ws
colcon test
colcon test-result --verbose
```

## License

Apache-2.0
