from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Full neuro-symbolic pipeline: Sim + AI + Maude + Control + Dashboard."""
    return LaunchDescription([
        # TODO Epic 2: Isaac Sim bridge
        # Node(package='ur3e_sim', executable='sim_bridge_node', name='sim_bridge'),

        # TODO Epic 5: AI perception
        # Node(package='ur3e_ai', executable='perception_node', name='ai_perception'),

        # TODO Epic 5: AI anomaly detection
        # Node(package='ur3e_ai', executable='anomaly_node', name='ai_anomaly'),

        # TODO Epic 6: AI recovery generation
        # Node(package='ur3e_ai', executable='recovery_node', name='ai_recovery'),

        # TODO Epic 4: Maude formal verification service
        # Node(package='ur3e_maude', executable='verification_node', name='maude_verifier'),

        # TODO Epic 3: Safety controller
        # Node(package='ur3e_control', executable='controller_node', name='safety_controller'),

        # TODO Epic 7: Dashboard
        # Node(package='ur3e_dashboard', executable='dashboard_node', name='dashboard'),
    ])
