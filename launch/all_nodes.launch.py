from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription,
                            RegisterEventHandler, TimerAction)
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, PythonExpression
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot_type_arg = DeclareLaunchArgument(
        'robot_type',
        default_value='turtlebot',
        description='Typ robota (turtlebot lub ur5)',
    )

    # Argumenty dla UR5 (domyslnie: symulacja bez prawdziwego robota)
    ur5_fake_arg = DeclareLaunchArgument(
        'use_fake_hardware',
        default_value='true',
        description='UR5: true = symulacja (fake hardware), false = prawdziwy robot',
    )
    ur5_ip_arg = DeclareLaunchArgument(
        'robot_ip',
        default_value='yyy.yyy.yyy.yyy',
        description='UR5: adres IP prawdziwego robota (przy fake hardware bez znaczenia)',
    )
    ur5_controller_arg = DeclareLaunchArgument(
        'ur5_controller',
        default_value='joint_trajectory_controller',
        description='UR5: kontroler ramienia (na prawdziwym robocie: scaled_joint_trajectory_controller)',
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

    # Tryb UR5, KROK 1: sterownik UR5 (ros2_control + kontrolery + RViz)
    ur5_driver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([FindPackageShare('ur_robot_driver'), 'launch', 'ur_control.launch.py'])
        ),
        launch_arguments={
            'ur_type': 'ur5',
            'robot_ip': LaunchConfiguration('robot_ip'),
            'use_fake_hardware': LaunchConfiguration('use_fake_hardware'),
            'initial_joint_controller': LaunchConfiguration('ur5_controller'),
            'launch_rviz': 'true',
        }.items(),
        condition=not_turtlebot,
    )

    # Tryb UR5, KROK 2: okno klikania i kontroler (startuja kilka sekund po sterowniku)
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
        parameters=[{
            'robot_type': LaunchConfiguration('robot_type'),
            'ur5_topic': ['/', LaunchConfiguration('ur5_controller'), '/joint_trajectory'],
        }],
        condition=not_turtlebot,
    )

    # Tryb UR5, KROK 3: podglad wysylanych trajektorii w terminalu (co 5. wiadomosc)
    ur5_traj_monitor = ExecuteProcess(
        cmd=[
            'bash', '-lc',
            [
                'source /opt/ros/humble/setup.bash && ros2 topic echo /',
                LaunchConfiguration('ur5_controller'),
                "/joint_trajectory | awk '/^---$/{c++} c%5==0 {print; fflush()}'",
            ],
        ],
        output='screen',
    )

    ur5_nodes_delayed = TimerAction(
        period=6.0,
        actions=[ur5_click_node, ur5_controller_node, ur5_traj_monitor],
        condition=not_turtlebot,
    )

    return LaunchDescription([
        robot_type_arg,
        ur5_fake_arg,
        ur5_ip_arg,
        ur5_controller_arg,
        gazebo_sim,
        spawn_robot,
        start_ui_after_spawn,
        ur5_driver,
        ur5_nodes_delayed,
    ])
