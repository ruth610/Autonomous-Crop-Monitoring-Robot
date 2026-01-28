import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():
    pkg_agribot_gazebo = get_package_share_directory('agribot_gazebo')
    pkg_agribot_control = get_package_share_directory('agribot_control')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    world_file_name = 'farmWith1CropRow.world'
    world = os.path.join(pkg_agribot_gazebo, 'worlds', world_file_name)

    xacro_file = os.path.join(pkg_agribot_control, 'urdf', 'agribot.xacro')

    # We substitute xacro command into robot_state_publisher parameters
    robot_description_content = Command(['xacro ', xacro_file])

    return LaunchDescription([
        DeclareLaunchArgument(
            'world',
            default_value=world,
            description='World file'),

        DeclareLaunchArgument(
            'verbose',
            default_value='true',
            description='Set to "true" to run verbose logging.'
        ),

        DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Set to "true" to run with gui.'
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
            ),
            launch_arguments={
                'world': LaunchConfiguration('world'),
                'verbose': LaunchConfiguration('verbose'),
                'gui': LaunchConfiguration('gui')
            }.items(),
        ),

        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description_content, 'use_sim_time': True}]
        ),

        # Spawn Entity
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_entity',
            output='screen',
            arguments=[
                '-topic', 'robot_description',
                '-entity', 'agribot',
                '-x', '-6.0',
                '-y', '-0.5',
                '-z', '1.15',
                '-Y', '0.0' # Yaw
            ]
        ),
    ])
