"""Launch the complete simulation without the Gazebo graphical client."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    """Create a low-resource, server-only simulation."""
    package_share = get_package_share_directory('robot_obstacle_avoidance')
    ros_gz_share = get_package_share_directory('ros_gz_sim')
    world = os.path.join(package_share, 'worlds', 'obstacle_course.sdf')
    bridge_config = os.path.join(package_share, 'config', 'bridge.yaml')
    controller_config = os.path.join(
        package_share, 'config', 'obstacle_avoidance.yaml'
    )

    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r -s {world}'}.items(),
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        output='screen',
        parameters=[{'config_file': bridge_config}],
    )

    controller = Node(
        package='robot_obstacle_avoidance',
        executable='obstacle_avoidance',
        name='obstacle_avoidance',
        output='screen',
        parameters=[controller_config],
    )

    return LaunchDescription([gazebo_server, bridge, controller])
