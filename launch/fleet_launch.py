import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. Launch the Worker Drone Node in Standby
        Node(
            package='wall_follower_ros2',
            executable='worker_node.py',
            name='worker_physics_node',
            output='screen'
        ),
        
        # 2. Launch the Scout Drone Node to begin the patrol sweep
        Node(
            package='wall_follower_ros2',
            executable='scout_node.py',
            name='scout_physics_node',
            output='screen'
        )
    ])