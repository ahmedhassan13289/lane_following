import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Retrieve path to the bridge YAML config file (adjust path as necessary)
    config_file_path = os.path.join(
        get_package_share_directory('lane_following_pkg'),
        'config',
        'gz_sim_bridge_car.yaml'
    )

    return LaunchDescription([
        # 1. ros_gz_bridge Parameter Bridge Node
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='ros_gz_bridge',
            output='screen',
            parameters=[{'config_file': config_file_path}]
        ),

        # 2. Perception Node (Lane Detector)
        Node(
            package='lane_following_pkg',
            executable='lane_detector',
            name='lane_detector',
            output='screen'
        ),

        # 3. Control Node (PID Lane Controller)
        Node(
            package='lane_following_pkg',
            executable='lane_controller',
            name='lane_controller',
            output='screen'
        ),
    ])