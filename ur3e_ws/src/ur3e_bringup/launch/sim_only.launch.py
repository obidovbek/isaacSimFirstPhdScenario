from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Simulation only: Isaac Sim bridge for scene testing."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),
    ])
