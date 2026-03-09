from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Dashboard only: for UI development against pre-recorded ROS2 bags."""
    return LaunchDescription([
        # TODO Epic 7: Dashboard node
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
