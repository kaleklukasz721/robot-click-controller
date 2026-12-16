from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    robot_type_arg = DeclareLaunchArgument(
        'robot_type', default_value='turtlebot', description='turtlebot or ur5'
    )
    return LaunchDescription([
        robot_type_arg,
        Node(
            package='robot_click_controller',
            executable='click_window_node',
            name='click_window_node',
            output='screen',
        ),
        Node(
            package='robot_click_controller',
            executable='robot_controller_node',
            name='robot_controller_node',
            output='screen',
            parameters=[{'robot_type': LaunchConfiguration('robot_type')}],
        ),
    ])
