from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    robot_type_arg = DeclareLaunchArgument(
        'robot_type',
        default_value='turtlebot',
        description='Typ robota (turtlebot lub ur5)',
    )

    click_window_node = Node(
        package='robot_click_controller',
        executable='click_window_node',
        name='click_window_node',
        output='screen',
    )

    robot_controller_node = Node(
        package='robot_click_controller',
        executable='robot_controller_node',
        name='robot_controller_node',
        output='screen',
        parameters=[{'robot_type': LaunchConfiguration('robot_type')}],
    )

    cmd_vel_monitor = ExecuteProcess(
        cmd=[
            'bash', '-lc',
            'source /opt/ros/humble/setup.bash && ros2 topic echo /cmd_vel | awk \'BEGIN{n=0} /^---/{n++} n%5==0{print; fflush()}\''
        ],
        output='screen',
    )

    return LaunchDescription([
        robot_type_arg,
        click_window_node,
        robot_controller_node,
        cmd_vel_monitor,
    ])
