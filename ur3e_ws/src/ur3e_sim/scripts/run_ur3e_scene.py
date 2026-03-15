"""
Standalone GUI entry point for the UR3e assembly cell simulation.

The UR3e USD asset is NOT bundled with Isaac Sim 5.1.0 — it lives on NVIDIA's asset server.
Asset resolution order (first non-empty source wins):

  1. --robot-usd <path>  explicit absolute local Windows path
  2. /persistent/isaac/asset_root/default  carb setting (if already pointing somewhere useful)
  3. NVIDIA public Nucleus (no local Omniverse Launcher required, internet needed):
         omniverse://nucleus.ni.omniverse.nvidia.com/NVIDIA/Assets/Isaac/5.1/Isaac/Robots/UniversalRobots/ur3e/ur3e.usd

Run from Windows PowerShell:
    # GUI mode (opens Isaac Sim viewport):
    $env:PYTHONPATH = "D:\\Phd\\Projects\\UR3eTestCase\\ur3e_ws\\src\\ur3e_sim;$env:PYTHONPATH"
    D:\\Phd\\Projects\\UR3eTestCase\\isaac-sim-5.1.0\\python.bat `
        D:\\Phd\\Projects\\UR3eTestCase\\ur3e_ws\\src\\ur3e_sim\\scripts\\run_ur3e_scene.py

    # With explicit local USD path:
    ... python.bat run_ur3e_scene.py --robot-usd "C:\\my_assets\\ur3e\\ur3e.usd"

    # Headless (saves ~500 MB VRAM):
    ... python.bat run_ur3e_scene.py --headless

    # Fixed steps then exit (CI / batch):
    ... python.bat run_ur3e_scene.py --headless --steps 300

    # With a task YAML (scene overrides applied before build):
    ... python.bat run_ur3e_scene.py --task "D:\\Phd\\Projects\\UR3eTestCase\\experiments\\tasks\\pcb_insertion.yaml"

    # Batch reset cycles (N cycles of 120 steps + scene reset, for AC #4/#6):
    ... python.bat run_ur3e_scene.py --headless --reset-cycles 10

    # With ROS2 bridge active (publishes camera + joint state to ROS2 topics):
    #   Requires ROS2 Humble sourced inside Isaac Sim Python (isaacsim.ros2.bridge extension).
    #   Enable extension first: Window > Extensions, search "ROS2 Bridge", enable it.
    ... python.bat run_ur3e_scene.py --ros2-bridge
    ... python.bat run_ur3e_scene.py --ros2-bridge --scenario "D:\\...\\baseline_no_anomaly.yaml"

    # Verify topics (in WSL with ROS2 sourced):
    #   ros2 topic echo /ur3e/sim/camera/image
    #   ros2 topic echo /ur3e/sim/joint_state
"""
import argparse
import os
import sys

parser = argparse.ArgumentParser(description="UR3e Isaac Sim scene runner")
parser.add_argument("--headless", action="store_true", help="Run without GUI")
parser.add_argument("--steps", type=int, default=0,
                    help="Physics steps to run then exit (0 = run until window closed)")
parser.add_argument("--robot-usd", default="",
                    help="Absolute local path or HTTPS URL to the UR3e USD file. "
                         "Leave empty to auto-resolve from the configured asset root.")
parser.add_argument("--task", default="",
                    help="Path to task YAML file "
                         "(e.g., experiments/tasks/pcb_insertion.yaml). "
                         "Optional — if omitted, scene uses default SceneConfig.")
parser.add_argument("--reset-cycles", type=int, default=0,
                    help="Run N assembly cycles with scene reset between each (for batch testing). "
                         "Each cycle: 120 physics steps then SceneReset.reset(). "
                         "Implies headless if 0 steps otherwise. Exit after N cycles.")
parser.add_argument("--ros2-bridge", action="store_true",
                    help="Enable ROS2 bridge: publish camera frames on /ur3e/sim/camera/image "
                         "and joint state on /ur3e/sim/joint_state. "
                         "Requires ROS2 Humble available inside Isaac Sim Python "
                         "(enable isaacsim.ros2.bridge extension via Window > Extensions).")
parser.add_argument("--scenario", default="",
                    help="Path to scenario YAML (experiments/scenarios/*.yaml). "
                         "When provided with --ros2-bridge, drives the avatar prim each step.")
args = parser.parse_args()

# SimulationApp MUST be the very first Isaac Sim import
from isaacsim import SimulationApp  # noqa: E402

simulation_app = SimulationApp({"headless": args.headless})

# ── Auto-enable Physics Inspector ─────────────────────────────────────────────
# omni.physx.supportui provides "Window → Physics → Physics Inspector" and the
# physics toolbar actions.  Without it the action cannot be found and the menu
# entry is missing.  We enable it immediately after SimulationApp so it is ready
# before the scene is built, and the user never has to enable it manually again.
try:
    import omni.kit.app as _kit_app
    _kit_app.get_app().get_extension_manager().set_extension_enabled_immediate(
        "omni.physx.supportui", True
    )
    print("[ur3e_scene] Physics Inspector (omni.physx.supportui) enabled.")
except Exception as _exc:
    print(f"[ur3e_scene] Warning: could not auto-enable Physics Inspector: {_exc}")

if args.ros2_bridge:
    try:
        import omni.kit.app as _kit_app2
        _kit_app2.get_app().get_extension_manager().set_extension_enabled_immediate(
            "isaacsim.ros2.bridge", True
        )
        print("[ur3e_scene] ROS2 bridge extension (isaacsim.ros2.bridge) enabled.")
    except Exception as _exc:
        print(f"[ur3e_scene] Warning: could not auto-enable ROS2 bridge extension: {_exc}")
# ─────────────────────────────────────────────────────────────────────────────

# Now carb is available — configure the asset root before any asset loads
import carb  # noqa: E402

_ASSET_ROOT_SETTING = "/persistent/isaac/asset_root/default"
# NVIDIA public Nucleus — accessible without a local Omniverse Launcher install.
_NVIDIA_PUBLIC_NUCLEUS = (
    "omniverse://nucleus.ni.omniverse.nvidia.com/NVIDIA/Assets/Isaac/5.1"
)

current_root = carb.settings.get_settings().get(_ASSET_ROOT_SETTING)
if not current_root or current_root.startswith("omniverse://localhost"):
    # No usable asset root configured — point to NVIDIA public Nucleus server.
    carb.settings.get_settings().set(_ASSET_ROOT_SETTING, _NVIDIA_PUBLIC_NUCLEUS)
    print(f"[ur3e_scene] Asset root set to NVIDIA public Nucleus: {_NVIDIA_PUBLIC_NUCLEUS}")
else:
    print(f"[ur3e_scene] Asset root already configured: {current_root}")

from isaacsim.core.api import World  # noqa: E402

# Ensure ur3e_sim package is importable (handles running the script directly)
_script_dir = os.path.dirname(os.path.abspath(__file__))
_package_root = os.path.normpath(os.path.join(_script_dir, ".."))
if _package_root not in sys.path:
    sys.path.insert(0, _package_root)

from ur3e_sim.scene_builder import SceneBuilder, SceneConfig  # noqa: E402
from ur3e_sim.scene_reset import SceneReset  # noqa: E402
from ur3e_sim.sim_bridge_node import SimBridgeNode, create_sim_bridge_lifecycle_node  # noqa: E402

# Steps per assembly cycle (2 s at 60 Hz)
STEPS_PER_CYCLE = 120
RESET_TIMEOUT_MS = 500

config = SceneConfig(robot_usd_path=args.robot_usd)
if config.robot_usd_path:
    print(f"[ur3e_scene] Using explicit robot USD path: {config.robot_usd_path}")
else:
    print("[ur3e_scene] Robot USD path will be auto-resolved at build time.")

if args.task:
    from ur3e_sim.task_configurator import TaskConfigurator  # noqa: E402
    _configurator = TaskConfigurator()
    _task_config = _configurator.load(args.task)
    config = _configurator.apply(config, _task_config)
    print(f"[ur3e_scene] Task loaded: {_task_config.name}")

_avatar_controller = None
if args.scenario:
    from ur3e_sim.avatar_controller import AvatarController  # noqa: E402
    _avatar_controller = AvatarController()
    _avatar_controller.load_scenario(args.scenario)
    print(f"[ur3e_scene] Scenario loaded: {args.scenario}")

world = World(
    physics_dt=config.physics_dt,
    rendering_dt=config.physics_dt,
    stage_units_in_meters=1.0,
)

builder = SceneBuilder(config)
builder.build(world)   # add all prims to stage BEFORE reset
world.reset()          # reset initialises physics on all prims already in the stage

components = builder.verify_components()
print(f"[ur3e_scene] Components loaded: {components}")

# ── ROS2 bridge setup ──────────────────────────────────────────────────────
_sim_bridge = None
if args.ros2_bridge:
    try:
        import rclpy  # noqa: E402
        if not rclpy.ok():
            rclpy.init()
        _ros2_node = create_sim_bridge_lifecycle_node("sim_bridge_node")
        _sim_bridge = SimBridgeNode(node=_ros2_node)
        if _sim_bridge.configure():
            _sim_bridge.activate()
            print("[ur3e_scene] ROS2 bridge active. "
                  "Topics: /ur3e/sim/camera/image, /ur3e/sim/joint_state")
        else:
            print("[ur3e_scene] Warning: ROS2 bridge configure() failed — running without bridge.")
            _sim_bridge = None
    except Exception as _exc:
        print(f"[ur3e_scene] Warning: ROS2 bridge unavailable ({_exc}). "
              "Ensure isaacsim.ros2.bridge extension is enabled and ROS2 is sourced.")
        _sim_bridge = None
# ─────────────────────────────────────────────────────────────────────────

world.play()
builder.apply_initial_robot_pose(world)  # must be after world.play() — physics must be running

# Camera must be initialized after world.play() to start producing frames
_camera_prim = builder.get_component("camera")
if _camera_prim is not None and hasattr(_camera_prim, "initialize"):
    try:
        _camera_prim.initialize()
        print("[ur3e_scene] Camera initialized for frame capture.")
    except Exception as _exc:
        print(f"[ur3e_scene] Warning: camera initialize() failed: {_exc}")

def _step_and_publish(step_index: int, cycle: int = 0) -> None:
    """Run one physics step then publish bridge data and update avatar prim."""
    world.step(render=not args.headless)
    if _sim_bridge is not None:
        cam_prim = builder.get_component("camera")
        robot_prim = builder.get_component("robot")
        _sim_bridge.publish_after_step(cam_prim, robot_prim, step_index=step_index)
    if _avatar_controller is not None:
        avatar_prim = builder.get_component("avatar")
        if avatar_prim is not None:
            pos = _avatar_controller.get_position(cycle=cycle, step_in_cycle=step_index % STEPS_PER_CYCLE)
            # Drive the hand sphere to the exact scripted position.
            # The sphere IS the hand — it moves through the PCB assembly workflow.
            # The character body stays fixed at operator_standing_position (set at build
            # time); biped_demo has no animation skeleton so limb-bending is not possible.
            avatar_prim.set_world_pose(position=pos)


if args.reset_cycles > 0:
    import time
    resetter = SceneReset()
    _global_step = 0
    for cycle in range(args.reset_cycles):
        for step in range(STEPS_PER_CYCLE):
            _step_and_publish(_global_step, cycle=cycle)
            _global_step += 1
        t0 = time.perf_counter()
        resetter.reset(world, builder, avatar_controller=_avatar_controller,
                       robot_home_position=config.robot_home_joint_positions)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        if elapsed_ms > RESET_TIMEOUT_MS:
            print(f"[ur3e_scene] Warning: reset took {elapsed_ms:.1f} ms (>{RESET_TIMEOUT_MS} ms)")
        if (cycle + 1) % 10 == 0 or cycle == 0:
            print(f"[ur3e_scene] Reset cycle {cycle + 1}/{args.reset_cycles} (reset: {elapsed_ms:.1f} ms)")
    print(f"[ur3e_scene] Completed {args.reset_cycles} reset cycles.")
elif args.steps > 0:
    for i in range(args.steps):
        _step_and_publish(i)
    print(f"[ur3e_scene] Completed {args.steps} physics steps.")
else:
    print("[ur3e_scene] Running — close the Isaac Sim window or press Ctrl+C to stop.")
    _step_i = 0
    while simulation_app.is_running():
        _step_and_publish(_step_i)
        _step_i += 1

if _sim_bridge is not None:
    _sim_bridge.deactivate()

simulation_app.close()
