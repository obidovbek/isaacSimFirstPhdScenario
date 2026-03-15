"""
Core Isaac Sim 5.1.0 scene construction for the UR3e assembly cell.
Zero ROS2 imports — testable independently of ROS2.
Runs inside Isaac Sim's embedded Python 3.11 environment.
"""
from dataclasses import dataclass, field
import numpy as np

# Try/except block — allows import outside Isaac Sim (enables unit testing with mocks)
try:
    from isaacsim.core.prims import SingleArticulation, SingleXFormPrim
    from isaacsim.core.api.objects import FixedCuboid, VisualSphere
    from isaacsim.sensors.camera import Camera
    from isaacsim.storage.native import get_assets_root_path
    from isaacsim.core.utils.stage import add_reference_to_stage
    _ISAAC_SIM_AVAILABLE = True
except ImportError:
    SingleArticulation = None
    SingleXFormPrim = None
    FixedCuboid = None
    VisualSphere = None
    Camera = None
    get_assets_root_path = None
    add_reference_to_stage = None
    _ISAAC_SIM_AVAILABLE = False

# Sub-path to the UR3e USD relative to the asset root.
_UR3E_ASSET_SUBPATH = "/Isaac/Robots/UniversalRobots/ur3e/ur3e.usd"

# Human People character USD.
# Lives under /Isaac/People/Characters/ on the NVIDIA asset server.
# biped_demo is a mesh-only standing figure (no physics joints → no PhysX errors).
# Full path: ASSET_ROOT + _OPERATOR_CHARACTER_SUBPATH
# NOTE: DO NOT use /Isaac/Robots/IsaacSim/Humanoid/humanoid_instanceable.usd —
#       that is an articulated physics robot and causes PhysX BroadPhase errors
#       when loaded as a static scene character.
_OPERATOR_CHARACTER_SUBPATH = "/Isaac/People/Characters/biped_demo/biped_demo_meters.usd"

# HTTPS S3 fallback (confirmed from Content browser URL visible in Isaac Sim 5.1.0):
#   https://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/Isaac/5.1
# Used when omniverse:// Nucleus is not configured.
_NVIDIA_HTTPS_ASSET_ROOT = (
    "https://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/Isaac/5.1"
)

# NVIDIA public Nucleus server — accessible without a local Omniverse Launcher.
# Full resolved path:
#   omniverse://nucleus.ni.omniverse.nvidia.com/NVIDIA/Assets/Isaac/5.1/Isaac/Robots/UniversalRobots/ur3e/ur3e.usd
NVIDIA_ASSET_ROOT = (
    "omniverse://nucleus.ni.omniverse.nvidia.com/NVIDIA/Assets/Isaac/5.1"
)


@dataclass
class SceneConfig:
    """Configuration for the UR3e assembly cell scene."""
    # Robot
    # Leave empty ("") to auto-resolve via get_assets_root_path() at build time.
    # Set to an absolute Windows path (e.g. r"C:\assets\ur3e\ur3e.usd") to use a local file.
    robot_usd_path: str = ""
    robot_position: list = field(default_factory=lambda: [0.0, 0.0, 0.0])

    # Workbench (PCB fixture assembly table)
    # Surface at z = 0.75 m (standard ergonomic assembly height).
    # x = 0.50 m — UR3e (500 mm reach) can comfortably reach the PCB on its surface.
    workbench_position: list = field(default_factory=lambda: [0.50, 0.0, 0.725])
    workbench_scale: list = field(default_factory=lambda: [0.80, 0.60, 0.05])
    workbench_color: list = field(default_factory=lambda: [0.55, 0.42, 0.28])    # light wood
    workbench_leg_scale: list = field(default_factory=lambda: [0.05, 0.05, 0.70])
    workbench_leg_color: list = field(default_factory=lambda: [0.55, 0.42, 0.28])  # wood — visually distinct from robot metal

    # Overhead camera — looks down at the PCB from above
    camera_position: list = field(default_factory=lambda: [0.50, 0.0, 1.7])
    camera_resolution: tuple = (640, 480)

    # Robot initial joint pose (radians, 6-DOF UR3e):
    #   [shoulder_pan, shoulder_lift, elbow, wrist_1, wrist_2, wrist_3]
    # Applied after world.play().
    # This pose angles the arm forward and slightly down so the end-effector
    # hovers over the workbench at PCB height — visually shows the robot
    # ready to pick up / present the PCB fixture to the human operator.
    # Aligned with scene_reset.DEFAULT_ROBOT_HOME_POSITION.
    robot_home_joint_positions: list = field(
        default_factory=lambda: [0.0, -1.0, 1.4, -1.97, -1.5708, 0.0]
    )

    # PCB workpiece — green 15 × 10 cm circuit board on the table surface
    pcb_position: list = field(default_factory=lambda: [0.50, 0.05, 0.7515])
    pcb_scale: list = field(default_factory=lambda: [0.15, 0.10, 0.003])
    pcb_color: list = field(default_factory=lambda: [0.05, 0.45, 0.10])          # PCB green

    # ── Human operator ────────────────────────────────────────────────────────
    # Loaded from NVIDIA's Isaac Sim People character assets (same auto-resolve
    # pattern as the robot USD).  Full path resolved at build time:
    #   get_assets_root_path() + _OPERATOR_CHARACTER_SUBPATH
    # Falls back to NVIDIA public Nucleus if asset root is not configured.
    # Override with an absolute local path to skip nucleus entirely.
    #
    # Operator stands at the FAR side of the workbench (x ≈ 1.1 m, facing -X).
    # Character origin is at feet (z = 0); no explicit height offset needed.
    operator_usd_path: str = ""   # empty = auto-resolve via asset root
    # Operator stands at x=1.30 m — behind the workbench far edge (workbench x-extent
    # is 0.10–0.90 m), so the character does not clip into the table.
    operator_standing_position: list = field(default_factory=lambda: [1.30, 0.0, 0.0])

    # Avatar hand — VisualSphere driven by AvatarController each simulation step.
    # Positioned just above the PCB at hand-working height (~5 cm above table).
    # Aligned with scene_reset.DEFAULT_AVATAR_POSITION so reset restores the
    # sphere to the same starting position as the initial scene build.
    avatar_position: list = field(default_factory=lambda: [0.50, 0.05, 0.80])
    avatar_hand_radius: float = 0.08   # 8 cm — clearly visible as hand/wrist marker
    avatar_hand_color: list = field(default_factory=lambda: [0.95, 0.45, 0.05])  # bright orange — easy to track visually

    # Physics
    physics_dt: float = 1.0 / 60.0  # 60 Hz (NFR6)

    # Room environment
    add_room: bool = True
    room_size: list = field(default_factory=lambda: [10.0, 8.0, 3.5])  # width, depth, height (m)
    room_wall_color: list = field(default_factory=lambda: [0.82, 0.80, 0.74])   # warm off-white
    room_ceiling_color: list = field(default_factory=lambda: [0.90, 0.90, 0.88])
    # Floor slab: top surface sits at z=0; robot and objects are placed at z >= 0
    floor_thickness: float = 0.4   # 40 cm concrete slab
    floor_color: list = field(default_factory=lambda: [0.28, 0.28, 0.30])      # dark concrete

    # Lighting (RTX renderer needs explicit lights — no lights = black on play)
    dome_light_intensity: float = 800.0    # soft ambient sky
    key_light_intensity: float = 4000.0    # directional sun/overhead key
    fill_light_intensity: float = 1500.0   # softer fill from front-left

    # ── Manufacturing environment details ─────────────────────────────────────
    # Visual props that make the scene recognizable as a real manufacturing cell
    # to an ordinary observer: robot pedestal, safety zone floor markings,
    # andon tower light (stacked red/yellow/green), and workbench component tray.
    # Set False to skip all manufacturing props (saves ~10 scene prims).
    add_manufacturing_details: bool = True
    pedestal_color: list = field(default_factory=lambda: [0.20, 0.22, 0.25])      # gunmetal steel
    safety_mark_color: list = field(default_factory=lambda: [0.95, 0.80, 0.05])   # industrial yellow
    andon_pole_color: list = field(default_factory=lambda: [0.15, 0.15, 0.18])    # dark steel
    component_tray_color: list = field(default_factory=lambda: [0.62, 0.52, 0.38])  # tan/beige


class SceneBuilder:
    """
    Builds the UR3e assembly cell scene in Isaac Sim 5.1.0.

    Zero ROS2 imports. Accepts a World instance (real or mock) and
    constructs the scene via isaacsim.core.api calls.

    Correct usage (Isaac Sim 5.1.0 standalone):
        world = World(physics_dt=1/60, ...)
        builder = SceneBuilder(SceneConfig())
        builder.build(world)   # add all prims BEFORE reset
        world.reset()          # physics initialised on all prims already in stage
        world.play()
    """

    def __init__(self, config: SceneConfig):
        self._config = config
        self._components: dict = {}

    def build(self, world) -> None:
        """Build complete assembly cell: lights, room, robot, workbench, PCB, camera, operator,
        and manufacturing details (pedestal, safety markings, andon light, component tray)."""
        self._add_lighting()
        self._add_room(world)
        self._add_robot(world)
        self._add_workbench(world)
        self._add_pcb_workpiece(world)
        self._add_camera(world)
        self._add_human_operator(world)
        if self._config.add_manufacturing_details:
            self._add_manufacturing_details(world)

    def get_component(self, name: str):
        """Return a loaded scene component by name."""
        return self._components.get(name)

    def apply_initial_robot_pose(self, world) -> None:
        """Drive the robot to its home joint positions.

        Must be called AFTER world.play() — PhysX articulation handles are only
        fully initialised once the simulation is running.

        Resolution order:
        1. robot.set_joint_positions()  — direct SingleArticulation API (Isaac Sim 5.x)
        2. robot.get_articulation_controller().set_joint_positions()  — fallback
        """
        robot = self._components.get("robot")
        if robot is None:
            return
        if not self._config.robot_home_joint_positions:
            return
        try:
            positions = np.array(self._config.robot_home_joint_positions, dtype=float)
            if hasattr(robot, "set_joint_positions"):
                robot.set_joint_positions(positions)
            else:
                robot.get_articulation_controller().set_joint_positions(positions)
            # Two physics steps to let the solver settle the joint targets.
            world.step(render=False)
            world.step(render=False)
            print(f"[SceneBuilder] Robot initial pose applied: {positions.tolist()}")
        except Exception as exc:
            print(f"[SceneBuilder] Warning: could not apply robot initial pose: {exc}")

    def verify_components(self) -> dict:
        """Return {component_name: bool} indicating which components loaded."""
        return {name: obj is not None for name, obj in self._components.items()}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _resolve_robot_usd_path(self) -> str:
        """Return the UR3e USD path.

        Resolution order:
        1. Explicit path in SceneConfig.robot_usd_path (non-empty string) — used as-is.
           Supports local Windows paths (C:\\...) and HTTP/HTTPS/omniverse:// URLs.
        2. Auto-resolve via get_assets_root_path() (reads /persistent/isaac/asset_root/default).
        3. Fall back to NVIDIA public HTTPS asset server (no Nucleus required).
        """
        if self._config.robot_usd_path:
            return self._config.robot_usd_path

        if _ISAAC_SIM_AVAILABLE and get_assets_root_path is not None:
            try:
                assets_root = get_assets_root_path()
                return assets_root + _UR3E_ASSET_SUBPATH
            except Exception:
                pass

        return NVIDIA_ASSET_ROOT + _UR3E_ASSET_SUBPATH

    def _resolve_operator_usd_path(self) -> str:
        """Return the operator character USD path.

        Resolution order:
        1. SceneConfig.operator_usd_path if non-empty (explicit override).
        2. get_assets_root_path() + subpath  (uses configured Nucleus/local asset root).
        3. NVIDIA public Nucleus omniverse:// URL.
        4. NVIDIA public HTTPS S3 URL (works without Omniverse Launcher).
        """
        if self._config.operator_usd_path:
            return self._config.operator_usd_path
        if _ISAAC_SIM_AVAILABLE and get_assets_root_path is not None:
            try:
                assets_root = get_assets_root_path()
                return assets_root + _OPERATOR_CHARACTER_SUBPATH
            except Exception:
                pass
        # Try HTTPS S3 — confirmed working from Isaac Sim 5.1.0 Content browser
        return _NVIDIA_HTTPS_ASSET_ROOT + _OPERATOR_CHARACTER_SUBPATH

    def _add_lighting(self) -> None:
        """Add dome + directional lights.

        Isaac Sim's RTX renderer renders completely black during simulation play
        when no explicit lights exist in the stage. The paused/edit mode uses a
        camera-attached headlight (shows orange wireframes), but play mode does not.
        Three lights are added here for a natural workshop appearance:
          - DomeLight   : soft ambient sky contribution
          - DistantLight: primary overhead-angled key light (like a factory ceiling)
          - DistantLight: softer fill light from front-left
        """
        try:
            import omni.usd
            from pxr import UsdLux, UsdGeom, Gf

            stage = omni.usd.get_context().get_stage()
            stage.DefinePrim("/World/Lights", "Xform")

            # Soft ambient dome
            dome = UsdLux.DomeLight.Define(stage, "/World/Lights/DomeLight")
            dome.CreateIntensityAttr(self._config.dome_light_intensity)
            dome.CreateTextureFormatAttr("latlong")

            # Overhead-angled key light (like industrial ceiling fixtures)
            key = UsdLux.DistantLight.Define(stage, "/World/Lights/KeyLight")
            key.CreateIntensityAttr(self._config.key_light_intensity)
            key.CreateAngleAttr(0.53)
            UsdGeom.Xformable(key).AddRotateXYZOp().Set(Gf.Vec3f(-60.0, 30.0, 0.0))

            # Front-left fill to soften key shadows
            fill = UsdLux.DistantLight.Define(stage, "/World/Lights/FillLight")
            fill.CreateIntensityAttr(self._config.fill_light_intensity)
            fill.CreateAngleAttr(1.0)
            UsdGeom.Xformable(fill).AddRotateXYZOp().Set(Gf.Vec3f(-30.0, -60.0, 0.0))

            self._components["lights"] = True
            print("[SceneBuilder] Lights added (dome + key + fill).")
        except Exception as exc:
            print(f"[SceneBuilder] Warning: could not add lights: {exc}")
            self._components["lights"] = False

    def _add_room(self, world) -> None:
        """Add floor slab, three walls and ceiling for workshop room appearance.

        WHY a FixedCuboid floor instead of add_default_ground_plane():
        The Isaac Sim default ground plane creates an *infinite* physics collision
        plane at z = 0.  When the robot base or workbench bottom face coincides
        with that plane (both at z = 0), PhysX detects a degenerate contact and
        the objects visually "mix" with the floor.

        Replacing it with a finite FixedCuboid slab eliminates this:
        - The slab top face is at z = 0 (center at z = -floor_thickness/2).
        - Robot base (z = 0) and workbench bottom (z = floor_thickness/2 +
          workbench_half_height away from floor) both rest cleanly on the top.
        - No infinite plane ↔ collision-shape coincidence issues.
        """
        if not self._config.add_room:
            return

        hw = self._config.room_size[0] / 2          # half width  (X)
        hd = self._config.room_size[1] / 2          # half depth  (Y)
        h  = self._config.room_size[2]               # full height (Z)
        ft = self._config.floor_thickness            # floor slab thickness
        wt = 0.15                                    # wall / ceiling slab thickness

        wc = np.array(self._config.room_wall_color)
        cc = np.array(self._config.room_ceiling_color)
        fc = np.array(self._config.floor_color)

        # ── Floor slab (replaces add_default_ground_plane) ────────────────────
        # Top face at z = 0; bottom face at z = -ft.
        # Extends slightly beyond walls so corners are solid.
        world.scene.add(FixedCuboid(
            prim_path="/World/Room/Floor",
            name="room_floor",
            position=np.array([0.0, 0.0, -ft / 2]),
            scale=np.array([self._config.room_size[0] + 2 * wt,
                            self._config.room_size[1] + 2 * wt, ft]),
            color=fc,
        ))

        # ── Back wall (+X face) ───────────────────────────────────────────────
        world.scene.add(FixedCuboid(
            prim_path="/World/Room/BackWall",
            name="room_back_wall",
            position=np.array([hw + wt / 2, 0.0, h / 2]),
            scale=np.array([wt, self._config.room_size[1], h]),
            color=wc,
        ))

        # ── Left wall (-Y face) ───────────────────────────────────────────────
        world.scene.add(FixedCuboid(
            prim_path="/World/Room/LeftWall",
            name="room_left_wall",
            position=np.array([0.0, -(hd + wt / 2), h / 2]),
            scale=np.array([self._config.room_size[0] + 2 * wt, wt, h]),
            color=wc,
        ))

        # ── Right wall (+Y face) ──────────────────────────────────────────────
        world.scene.add(FixedCuboid(
            prim_path="/World/Room/RightWall",
            name="room_right_wall",
            position=np.array([0.0, hd + wt / 2, h / 2]),
            scale=np.array([self._config.room_size[0] + 2 * wt, wt, h]),
            color=wc,
        ))

        # ── Ceiling slab ──────────────────────────────────────────────────────
        world.scene.add(FixedCuboid(
            prim_path="/World/Room/Ceiling",
            name="room_ceiling",
            position=np.array([0.0, 0.0, h + wt / 2]),
            scale=np.array([self._config.room_size[0] + 2 * wt,
                            self._config.room_size[1] + 2 * wt, wt]),
            color=cc,
        ))

        self._components["room"] = True
        print("[SceneBuilder] Room added (floor slab + 3 walls + ceiling).")

    def _add_robot(self, world) -> None:
        usd_path = self._resolve_robot_usd_path()
        # In Isaac Sim 5.1.0, SingleArticulation does NOT accept usd_path.
        # The USD must be loaded into the stage first via add_reference_to_stage,
        # then SingleArticulation wraps the already-present prim.
        try:
            add_reference_to_stage(usd_path=usd_path, prim_path="/World/UR3e")
        except Exception as exc:
            raise RuntimeError(
                f"[SceneBuilder] Failed to load UR3e USD from: {usd_path}\n"
                f"  Tip: set SceneConfig.robot_usd_path to a local Windows path "
                f"if no internet access is available (e.g. r'C:\\assets\\ur3e\\ur3e.usd').\n"
                f"  Original error: {exc}"
            ) from exc
        robot = world.scene.add(SingleArticulation(
            prim_path="/World/UR3e",
            name="ur3e",
            position=np.array(self._config.robot_position),
        ))
        self._components["robot"] = robot
        print(f"[SceneBuilder] Robot loaded from: {usd_path}")

    def _add_workbench(self, world) -> None:
        # ── Tabletop slab ────────────────────────────────────────────────────
        # Center at workbench_position (default z=0.725 m → top surface at 0.75 m).
        workbench = world.scene.add(FixedCuboid(
            prim_path="/World/Workbench",
            name="workbench",
            position=np.array(self._config.workbench_position),
            scale=np.array(self._config.workbench_scale),
            color=np.array(self._config.workbench_color),
        ))
        self._components["workbench"] = workbench

        # ── Four table legs ──────────────────────────────────────────────────
        # Legs run from floor (z=0) to underside of tabletop.
        # Center z = leg_height / 2; x/y corners at ±(table_half - inset).
        cx, cy = self._config.workbench_position[0], self._config.workbench_position[1]
        leg_h = self._config.workbench_leg_scale[2]          # e.g. 0.70 m
        leg_cx_z = leg_h / 2.0
        inset_x = self._config.workbench_scale[0] / 2.0 - 0.05  # 5 cm from edge
        inset_y = self._config.workbench_scale[1] / 2.0 - 0.05
        leg_color = np.array(self._config.workbench_leg_color)
        leg_scale = np.array(self._config.workbench_leg_scale)
        for idx, (dx, dy) in enumerate([
            (-inset_x, -inset_y),
            (-inset_x,  inset_y),
            ( inset_x, -inset_y),
            ( inset_x,  inset_y),
        ]):
            world.scene.add(FixedCuboid(
                prim_path=f"/World/WorkbenchLeg{idx}",
                name=f"workbench_leg_{idx}",
                position=np.array([cx + dx, cy + dy, leg_cx_z]),
                scale=leg_scale,
                color=leg_color,
            ))

    def _add_camera(self, world) -> None:
        # Orientation: Isaac Sim Camera defaults to looking along -Z (downward in world space
        # for Z-up coordinate system). At position [0.3, 0.0, 1.5] this gives an overhead
        # view of the workspace — no explicit orientation kwarg needed for downward pointing.
        # If the camera needs a different viewing angle in future, pass:
        #   orientation=np.array([0.5, 0.5, -0.5, -0.5])  # quaternion [w,x,y,z] for -Z look
        camera = Camera(
            prim_path="/World/OverheadCamera",
            position=np.array(self._config.camera_position),
            resolution=self._config.camera_resolution,
        )
        try:
            camera = world.scene.add(camera)
        except TypeError:
            # Isaac Sim 5.1.0: Camera may not be a SceneObject — add to scene without .add()
            camera.initialize()
        self._components["camera"] = camera

    def _add_pcb_workpiece(self, world) -> None:
        """Add a green PCB board on the workbench surface — the part being assembled."""
        pcb = world.scene.add(FixedCuboid(
            prim_path="/World/PCBBoard",
            name="pcb_board",
            position=np.array(self._config.pcb_position),
            scale=np.array(self._config.pcb_scale),
            color=np.array(self._config.pcb_color),
        ))
        self._components["pcb"] = pcb

    def _add_human_operator(self, world) -> None:
        """Load a real NVIDIA Isaac Sim People character as the human operator.

        Resolution order (same as robot):
          1. SceneConfig.operator_usd_path if non-empty
          2. get_assets_root_path() + _OPERATOR_CHARACTER_SUBPATH
          3. NVIDIA public Nucleus + _OPERATOR_CHARACTER_SUBPATH

        If the character USD cannot be loaded (no Nucleus, no internet),
        falls back to a multi-part primitive figure so the scene still runs.

        The AvatarStation hand (VisualSphere) is always added — it is what the
        AvatarController drives and what the AI anomaly pipeline tracks.
        """
        c = self._config
        usd_path = self._resolve_operator_usd_path()
        char_loaded = False

        try:
            add_reference_to_stage(usd_path=usd_path, prim_path="/World/Operator")
            # NOTE: Isaac Sim may print "Mismatched units found on drag and drop,
            # resolved in current authoring layer path: /World/Operator".
            # This is cosmetic — biped_demo_meters.usd carries metersPerUnit=1.0
            # which matches stage_units_in_meters=1.0; Isaac Sim auto-resolves any
            # metadata diff and the character scales correctly.
            char_prim = world.scene.add(SingleXFormPrim(
                prim_path="/World/Operator",
                name="operator",
                position=np.array(c.operator_standing_position),
            ))
            self._components["character"] = char_prim
            char_loaded = True
            print(f"[SceneBuilder] Operator character loaded from: {usd_path}")
        except Exception as exc:
            print(
                f"[SceneBuilder] Warning: could not load operator character: {exc}\n"
                f"  Tip: set SceneConfig.operator_usd_path to a local path, or\n"
                f"       ensure network access to NVIDIA Nucleus.\n"
                f"  Falling back to primitive figure."
            )

        if not char_loaded:
            self._add_human_operator_primitives(world)

        # ── Moving hand (always added — AvatarController drives this prim) ───
        avatar = world.scene.add(VisualSphere(
            prim_path="/World/AvatarStation",
            name="avatar_station",
            position=np.array(c.avatar_position),
            radius=c.avatar_hand_radius,
            color=np.array(c.avatar_hand_color),
        ))
        self._components["avatar"] = avatar

    def _add_human_operator_primitives(self, world) -> None:
        """Fallback: multi-part human figure from primitive shapes.

        Used when the NVIDIA People character USD is not reachable.
        Creates a recognisable standing human silhouette:
          head (sphere) + torso + pelvis + 2 thighs + 2 shins + 2 arms = 9 parts.
        """
        ox = self._config.operator_standing_position[0]  # operator x (far side of workbench)
        shirt  = np.array([0.12, 0.28, 0.62])   # dark blue work shirt
        pants  = np.array([0.18, 0.18, 0.22])   # dark navy trousers
        skin   = np.array([0.82, 0.67, 0.52])   # skin tone

        world.scene.add(VisualSphere(
            prim_path="/World/Operator/Head", name="operator_head",
            position=np.array([ox, 0.0, 1.65]), radius=0.11, color=skin))

        world.scene.add(FixedCuboid(
            prim_path="/World/Operator/Torso", name="operator_torso",
            position=np.array([ox, 0.0, 1.12]),
            scale=np.array([0.32, 0.20, 0.35]), color=shirt))

        world.scene.add(FixedCuboid(
            prim_path="/World/Operator/Pelvis", name="operator_pelvis",
            position=np.array([ox, 0.0, 0.80]),
            scale=np.array([0.34, 0.22, 0.22]), color=pants))

        for side, y in [("Left", 0.10), ("Right", -0.10)]:
            world.scene.add(FixedCuboid(
                prim_path=f"/World/Operator/{side}Thigh", name=f"operator_{side.lower()}_thigh",
                position=np.array([ox, y, 0.54]),
                scale=np.array([0.14, 0.14, 0.30]), color=pants))
            world.scene.add(FixedCuboid(
                prim_path=f"/World/Operator/{side}Shin", name=f"operator_{side.lower()}_shin",
                position=np.array([ox, y, 0.24]),
                scale=np.array([0.11, 0.11, 0.32]), color=pants))

        for side, y in [("Left", 0.24), ("Right", -0.24)]:
            world.scene.add(FixedCuboid(
                prim_path=f"/World/Operator/{side}Arm", name=f"operator_{side.lower()}_arm",
                position=np.array([ox, y, 0.98]),
                scale=np.array([0.09, 0.09, 0.42]), color=shirt))

    def _add_manufacturing_details(self, world) -> None:
        """Add manufacturing-specific visual props.

        Makes the scene immediately recognizable as a real manufacturing cell
        to an ordinary observer:

          1. Robot mounting pedestal — UR3e cobots are always bolted to a steel
             base plate in real installations.  Adds weight and grounding.

          2. Floor safety zone markings — ISO 7010 yellow boundary tape around
             the robot work envelope.  Standard in every collaborative cell.

          3. Andon tower light — stacked red / yellow / green status columns.
             Iconic in lean manufacturing; signals machine state at a glance.

          4. Component tray — parts bin on the workbench where the human picks
             up PCB components (capacitors, ICs) during the assembly task.

        These are purely visual FixedCuboid / VisualSphere prims — no physics
        or AI relevance.  They do NOT appear in verify_components() because they
        are decoration, not functional pipeline components.
        """
        c = self._config

        # ── 1. Robot mounting pedestal ────────────────────────────────────────
        # Steel base plate sits flush under robot: top face at z=0, same as
        # robot base.  Center at z = -half_thickness = -0.05.
        world.scene.add(FixedCuboid(
            prim_path="/World/Manufacturing/RobotPedestal",
            name="robot_pedestal",
            position=np.array([0.0, 0.0, -0.05]),
            scale=np.array([0.38, 0.38, 0.10]),
            color=np.array(c.pedestal_color),
        ))

        # ── 2. Floor safety zone boundary markings ────────────────────────────
        # Yellow tape strips 1.3 m from robot centre on all four sides,
        # forming a 2.6 × 2.6 m safety square (ISO 7010-E014 compliant layout).
        # Strips are 15 mm high so they are visible but don't obstruct physics.
        mark_h = 0.015
        for idx, (pos, scale) in enumerate([
            ([1.30,  0.00, mark_h / 2], [0.10, 2.60, mark_h]),   # front  (+X)
            ([-1.30, 0.00, mark_h / 2], [0.10, 2.60, mark_h]),   # back   (-X)
            ([0.00, -1.30, mark_h / 2], [2.60, 0.10, mark_h]),   # left   (-Y)
            ([0.00,  1.30, mark_h / 2], [2.60, 0.10, mark_h]),   # right  (+Y)
        ]):
            world.scene.add(FixedCuboid(
                prim_path=f"/World/Manufacturing/SafetyMark{idx}",
                name=f"safety_mark_{idx}",
                position=np.array(pos),
                scale=np.array(scale),
                color=np.array(c.safety_mark_color),
            ))

        # ── 3. Andon tower light ──────────────────────────────────────────────
        # Positioned at back-left of robot area where it is visible to the
        # operator but outside the work zone.
        # Segments (bottom-to-top): green = running, yellow = caution, red = stop.
        pole_x, pole_y = -0.70, 0.80
        world.scene.add(FixedCuboid(
            prim_path="/World/Manufacturing/AndonPole",
            name="andon_pole",
            position=np.array([pole_x, pole_y, 0.70]),
            scale=np.array([0.04, 0.04, 1.40]),
            color=np.array(c.andon_pole_color),
        ))
        for seg_idx, (z_center, seg_color) in enumerate([
            (1.35, [0.08, 0.75, 0.08]),   # green  — normal operation
            (1.48, [0.88, 0.75, 0.04]),   # yellow — speed-limited / caution
            (1.61, [0.82, 0.08, 0.08]),   # red    — protective stop / alarm
        ]):
            world.scene.add(FixedCuboid(
                prim_path=f"/World/Manufacturing/AndonSeg{seg_idx}",
                name=f"andon_seg_{seg_idx}",
                position=np.array([pole_x, pole_y, z_center]),
                scale=np.array([0.09, 0.09, 0.12]),
                color=np.array(seg_color),
            ))

        # ── 4. Component tray ─────────────────────────────────────────────────
        # Small parts bin on the workbench where the human operator picks up
        # PCB components (capacitors, resistors, ICs) during Task 1.
        # Placed right-of-PCB on workbench surface; x tracks workbench_position
        # so the tray stays on the table if the workbench is repositioned.
        wx = c.workbench_position[0]
        world.scene.add(FixedCuboid(
            prim_path="/World/Manufacturing/ComponentTray",
            name="component_tray",
            position=np.array([wx, -0.22, 0.775]),
            scale=np.array([0.14, 0.12, 0.05]),
            color=np.array(c.component_tray_color),
        ))
        print("[SceneBuilder] Manufacturing details added "
              "(pedestal + safety markings + andon light + component tray).")
