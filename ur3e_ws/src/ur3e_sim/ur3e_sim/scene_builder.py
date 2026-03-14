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
    from isaacsim.core.api.objects import FixedCuboid
    from isaacsim.sensors.camera import Camera
    from isaacsim.storage.native import get_assets_root_path
    from isaacsim.core.utils.stage import add_reference_to_stage
    _ISAAC_SIM_AVAILABLE = True
except ImportError:
    SingleArticulation = None
    SingleXFormPrim = None
    FixedCuboid = None
    Camera = None
    get_assets_root_path = None
    add_reference_to_stage = None
    _ISAAC_SIM_AVAILABLE = False

# Sub-path to the UR3e USD relative to the asset root.
_UR3E_ASSET_SUBPATH = "/Isaac/Robots/UniversalRobots/ur3e/ur3e.usd"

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

    # Workbench (PCB fixture table)
    # z = half_height + floor_thickness so base sits on floor top surface with no overlap
    workbench_position: list = field(default_factory=lambda: [0.6, 0.0, 0.225])
    workbench_scale: list = field(default_factory=lambda: [0.8, 0.6, 0.05])
    workbench_color: list = field(default_factory=lambda: [0.45, 0.35, 0.25])

    # Overhead camera
    camera_position: list = field(default_factory=lambda: [0.3, 0.0, 1.5])
    camera_resolution: tuple = (640, 480)

    # Human avatar operator station placeholder
    avatar_position: list = field(default_factory=lambda: [0.8, 0.0, 0.0])

    # Physics
    physics_dt: float = 1.0 / 60.0  # 60 Hz (NFR6)

    # Room environment
    add_room: bool = True
    room_size: list = field(default_factory=lambda: [6.0, 6.0, 3.0])  # width, depth, height (m)
    room_wall_color: list = field(default_factory=lambda: [0.82, 0.80, 0.74])   # warm off-white
    room_ceiling_color: list = field(default_factory=lambda: [0.90, 0.90, 0.88])
    # Floor slab: top surface sits at z=0; robot and objects are placed at z >= 0
    floor_thickness: float = 0.4   # 40 cm concrete slab
    floor_color: list = field(default_factory=lambda: [0.28, 0.28, 0.30])      # dark concrete

    # Lighting (RTX renderer needs explicit lights — no lights = black on play)
    dome_light_intensity: float = 800.0    # soft ambient sky
    key_light_intensity: float = 4000.0    # directional sun/overhead key
    fill_light_intensity: float = 1500.0   # softer fill from front-left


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
        """Build complete assembly cell: lights, room, robot, workbench, camera, avatar."""
        self._add_lighting()
        self._add_room(world)
        self._add_robot(world)
        self._add_workbench(world)
        self._add_camera(world)
        self._add_avatar_placeholder(world)

    def get_component(self, name: str):
        """Return a loaded scene component by name."""
        return self._components.get(name)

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
        workbench = world.scene.add(FixedCuboid(
            prim_path="/World/Workbench",
            name="workbench",
            position=np.array(self._config.workbench_position),
            scale=np.array(self._config.workbench_scale),
            color=np.array(self._config.workbench_color),
        ))
        self._components["workbench"] = workbench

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

    def _add_avatar_placeholder(self, world) -> None:
        avatar = world.scene.add(SingleXFormPrim(
            prim_path="/World/AvatarStation",
            name="avatar_station",
            position=np.array(self._config.avatar_position),
        ))
        self._components["avatar"] = avatar
