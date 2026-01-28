import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_agribot_joystick = get_package_share_directory('agribot_joystick')
    config_file_path = os.path.join(pkg_agribot_joystick, 'config', 'agribot_joystick.yaml')

    return LaunchDescription([
        DeclareLaunchArgument(
            'joy_dev',
            default_value='/dev/input/js0',
            description='Joystick device file'
        ),

        Node(
            package='joy',
            executable='joy_node',
            name='joy_node',
            parameters=[{
                'dev': LaunchConfiguration('joy_dev'),
                'deadzone': 0.3,
                'autorepeat_rate': 20.0,
            }]
        ),

        Node(
            package='agribot_joystick',
            executable='agribot_joystick',
            name='agribot_joystick',
            output='screen',
            parameters=[config_file_path]
        )
    ])
