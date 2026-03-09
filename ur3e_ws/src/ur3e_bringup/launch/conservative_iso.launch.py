from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Conservative ISO baseline: Sim + fixed ISO/TS 15066 rules only (no AI)."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),

        # NOTE: AI perception, anomaly, recovery nodes intentionally excluded
        # TODO Epic 3: Safety controller (iso_only mode)
        # Node(package='ur3e_control', executable='controller_node', name='safety_controller',
        #      parameters=[{'mode': 'iso_only'}]),

        # TODO Epic 7: Dashboard
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
