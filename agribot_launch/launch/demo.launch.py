import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    pkg_agribot_gazebo = get_package_share_directory('agribot_gazebo')
    pkg_agribot_joystick = get_package_share_directory('agribot_joystick')
    # pkg_agribot_navigation = get_package_share_directory('agribot_navigation')

    return LaunchDescription([
        DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Set to "true" to run with gui.'
        ),

        DeclareLaunchArgument(
            'verbose',
            default_value='true',
            description='Set to "true" to run verbose logging.'
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_agribot_gazebo, 'launch', 'agribot_farm.launch.py')
            ),
            launch_arguments={
                'gui': LaunchConfiguration('gui'),
                'verbose': LaunchConfiguration('verbose')
            }.items(),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_agribot_joystick, 'launch', 'agribot_joystick.launch.py')
            ),
        ),

        # Navigation would go here
        # IncludeLaunchDescription(
        #     PythonLaunchDescriptionSource(
        #         os.path.join(pkg_agribot_navigation, 'launch', 'agribot_navigation.launch.py')
        #     ),
        # ),
    ])
