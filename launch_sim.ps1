# UR3e Isaac Sim launcher — sets ROS2 bridge env vars then launches the scene.
# Usage:
#   .\launch_sim.ps1                                          # basic scene
#   .\launch_sim.ps1 --ros2-bridge                            # with ROS2 topics
#   .\launch_sim.ps1 --ros2-bridge --scenario "...\type_b_safety_at_cycle_8.yaml"
#   .\launch_sim.ps1 --task "...\pcb_insertion.yaml"
#   .\launch_sim.ps1 --headless --reset-cycles 10

$ROOT = "D:\Phd\Projects\UR3eTestCase"
$ISAAC = "$ROOT\isaac-sim-5.1.0"
$BRIDGE_LIB     = "$ISAAC\exts\isaacsim.ros2.bridge\humble\lib"
$BRIDGE_PYPATH  = "$ISAAC\exts\isaacsim.ros2.bridge\humble\rclpy"

# ROS2 bridge requires these env vars set BEFORE Isaac Sim starts
$env:ROS_DISTRO         = "humble"
$env:RMW_IMPLEMENTATION = "rmw_fastrtps_cpp"
$env:PATH               = "$env:PATH;$BRIDGE_LIB"

# All ROS2 Python packages (rclpy, sensor_msgs, std_msgs, builtin_interfaces, ...)
# live in humble\rclpy\ — add it so Isaac Sim Python can find them
$env:PYTHONPATH = "$BRIDGE_PYPATH;$env:PYTHONPATH"

Write-Host "[launch_sim] ROS2 env vars set." -ForegroundColor Cyan
Write-Host "[launch_sim] Launching Isaac Sim with args: $args" -ForegroundColor Cyan

& "$ISAAC\python.bat" "$ROOT\ur3e_ws\src\ur3e_sim\scripts\run_ur3e_scene.py" @args
