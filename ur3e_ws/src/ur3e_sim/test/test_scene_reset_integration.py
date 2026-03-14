# test_scene_reset_integration.py
# Requires Isaac Sim — run manually via:
#   D:\Phd\Projects\UR3eTestCase\isaac-sim-5.1.0\python.bat -m pytest
#     D:\Phd\Projects\UR3eTestCase\ur3e_ws\src\ur3e_sim\test\test_scene_reset_integration.py -v
# Not part of WSL pytest suite (Isaac Sim not available there).

import pytest

try:
    from isaacsim.core.api import World
    from ur3e_sim.scene_builder import SceneBuilder, SceneConfig
    from ur3e_sim.scene_reset import SceneReset
    _ISAAC_SIM = True
except ImportError:
    _ISAAC_SIM = False


@pytest.mark.skipif(not _ISAAC_SIM, reason="Isaac Sim not available (run inside Isaac Sim Python)")
def test_100_consecutive_resets_no_errors():
    """AC #6, #7: Run 100 reset cycles; assert no errors and scene still valid."""
    world = World(physics_dt=1.0 / 60.0, rendering_dt=1.0 / 60.0, stage_units_in_meters=1.0)
    config = SceneConfig()
    builder = SceneBuilder(config)
    builder.build(world)
    world.reset()
    world.play()

    resetter = SceneReset()
    for i in range(100):
        resetter.reset(world, builder)
        # Optional: step once so physics runs
        world.step(render=False)

    # After 100 resets, components should still be present
    assert builder.get_component("robot") is not None
    assert builder.get_component("avatar") is not None
