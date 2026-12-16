from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, RegisterEventHandler, TimerAction
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    robot_type_arg = DeclareLaunchArgument(
        'robot_type',
        default_value='turtlebot',
        description='Typ robota (turtlebot lub ur5)',
    )

    is_turtlebot = IfCondition(
        PythonExpression(["'", LaunchConfiguration('robot_type'), "' == 'turtlebot'"])
    )
    not_turtlebot = UnlessCondition(
        PythonExpression(["'", LaunchConfiguration('robot_type'), "' == 'turtlebot'"])
    )

    # KROK 1: Start serwera i klienta Gazebo w tle
    gazebo_sim = ExecuteProcess(
        cmd=[
            'bash', '-lc',
            'source /opt/ros/humble/setup.bash && '
            '[ -f /usr/share/gazebo/setup.sh ] && source /usr/share/gazebo/setup.sh && '
            'export GAZEBO_PLUGIN_PATH=/opt/ros/humble/lib:${GAZEBO_PLUGIN_PATH} && '
            'export GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models:${GAZEBO_MODEL_PATH} && '
            'export LIBGL_ALWAYS_SOFTWARE=1 && '
            'gzserver /opt/ros/humble/share/turtlebot3_gazebo/worlds/empty_world.world '
            '-s libgazebo_ros_init.so -s libgazebo_ros_factory.so & '
            'GZ_PID=$!; '
            'gzclient & '
            'CL_PID=$!; '
            'trap "kill $GZ_PID $CL_PID 2>/dev/null" EXIT; '
            'wait $GZ_PID',
        ],
        output='screen',
        condition=is_turtlebot,
    )

    # KROK 1b: Wstawienie robota (kończy się kodem 0 dopiero gdy robot pojawi się w Gazebo)
    spawn_robot = ExecuteProcess(
        cmd=[
            'bash', '-lc',
            'source /opt/ros/humble/setup.bash && '
            'sleep 4 && '
            'ros2 run gazebo_ros spawn_entity.py -entity burger '
            '-file /opt/ros/humble/share/turtlebot3_gazebo/models/turtlebot3_burger/model.sdf '
            '-x 0.0 -y 0.0 -z 0.01',
        ],
        output='screen',
        condition=is_turtlebot,
    )

    # KROK 2: Okno do klikania oraz węzeł sterujący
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

    # KROK 3: Podgląd komend /cmd_vel (odpalany jako ostatni)
    cmd_vel_monitor = ExecuteProcess(
        cmd=[
            'bash', '-lc',
            "source /opt/ros/humble/setup.bash && ros2 topic echo /cmd_vel | awk '/^---$/{c++} c%5==0 {print; fflush()}'",
        ],
        output='screen',
    )

    # Zdarzenie: po udanym wstawieniu robota uruchom sterowanie, a 1.5s później podgląd
    start_ui_after_spawn = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[
                click_window_node,
                robot_controller_node,
                TimerAction(period=1.5, actions=[cmd_vel_monitor]),
            ],
        ),
        condition=is_turtlebot,
    )

    # Fallback dla trybu ur5 (uruchamia okno klikania i kontroler bez Gazebo)
    ur5_click_node = Node(
        package='robot_click_controller',
        executable='click_window_node',
        name='click_window_node',
        output='screen',
        condition=not_turtlebot,
    )
    ur5_controller_node = Node(
        package='robot_click_controller',
        executable='robot_controller_node',
        name='robot_controller_node',
        output='screen',
        parameters=[{'robot_type': LaunchConfiguration('robot_type')}],
        condition=not_turtlebot,
    )

    return LaunchDescription([
        robot_type_arg,
        gazebo_sim,
        spawn_robot,
        start_ui_after_spawn,
        ur5_click_node,
        ur5_controller_node,
    ])
