# robot-click-controller

Pakiet ROS 2 Humble umożliwiający sterowanie robotem (TurtleBot3 / UR5) kliknięciami myszy w oknie OpenCV.

Kliknięcie **powyżej** środkowej linii okna:
- TurtleBot3 jedzie **do przodu**,
- UR5 **podnosi** ramię.

Kliknięcie **poniżej** środkowej linii:
- TurtleBot3 jedzie **do tyłu**,
- UR5 **opuszcza** ramię.

## Autorzy
- Lukasz Kalek ([kaleklukasz721](https://github.com/kaleklukasz721))
- Maksymilian Klosek ([Klosinhno](https://github.com/Klosinhno))

---

## Struktura pakietu

| Element | Opis |
|---|---|
| `click_window_node` | Okno OpenCV `robot_control_ui`. Po kliknięciu publikuje współrzędne kliknięcia na `/clicked_point_2d` (`geometry_msgs/Point`). |
| `robot_controller_node` | Odbiera kliknięcia i steruje robotem: TurtleBot3 przez `/cmd_vel` (`geometry_msgs/Twist`), UR5 przez `<kontroler>/joint_trajectory` (`trajectory_msgs/JointTrajectory`). |
| `launch/all_nodes.launch.py` | Uruchamia **wszystko jednym poleceniem** (symulator / sterownik robota + oba węzły). |
| `launch/teleop_launch.py` | Uruchamia tylko oba węzły (symulator / sterownik trzeba odpalić osobno). |
| `config/params.yaml` | Przykładowe parametry węzłów. |

---

## 1. Wymagania

- Ubuntu 22.04 (np. WSL2 na Windowsie) z zainstalowanym **ROS 2 Humble**
- Symulacja TurtleBot3 i OpenCV:

~~~bash
sudo apt install -y ros-humble-gazebo-ros-pkgs ros-humble-turtlebot3* python3-opencv
~~~

- **Tylko dla UR5:** sterownik Universal Robots zbudowany ze źródeł (gałąź `humble`) w osobnym workspace `~/ur_ws`:

~~~bash
sudo apt install -y python3-colcon-common-extensions python3-vcstool
mkdir -p ~/ur_ws/src && cd ~/ur_ws
git clone -b humble https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver.git src/Universal_Robots_ROS2_Driver
vcs import src --skip-existing --input src/Universal_Robots_ROS2_Driver/Universal_Robots_ROS2_Driver-not-released.${ROS_DISTRO}.repos
rosdep update
rosdep install --ignore-src --from-paths src -y
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release
echo "source ~/ur_ws/install/setup.bash" >> ~/.bashrc
~~~

## 2. Pobranie repozytorium i budowa paczki

~~~bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/kaleklukasz721/robot-click-controller.git
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_click_controller --symlink-install
source ~/ros2_ws/install/setup.bash
~~~

---

## 3. Szybkie uruchomienie jednym poleceniem (`launch`)

### TurtleBot3 (symulacja w Gazebo)

~~~bash
ros2 launch robot_click_controller all_nodes.launch.py robot_type:=turtlebot
~~~

Kolejność startu:
1. Uruchamia się symulator **Gazebo** i wstawiany jest robot TurtleBot3 Burger.
2. Po pojawieniu się robota otwiera się okno sterowania **`robot_control_ui`**.
3. W terminalu uruchamia się podgląd publikowanych poleceń `/cmd_vel` (co 5. wiadomość).

> Pierwsze uruchomienie Gazebo może trwać 1–2 minuty. Klikaj w okno dopiero, gdy robot pojawi się w symulacji.

### UR5 (symulacja, bez prawdziwego robota)

~~~bash
ros2 launch robot_click_controller all_nodes.launch.py robot_type:=ur5
~~~

Kolejność startu:
1. Uruchamia się sterownik UR5 (`ur_robot_driver`) w trybie `use_fake_hardware` razem z **RViz**.
2. Po ok. 6 s otwiera się okno **`robot_control_ui`** i węzeł sterujący.

Komendy są wysyłane na `/joint_trajectory_controller/joint_trajectory`, ponieważ kontroler `scaled_joint_trajectory_controller` nie działa w trybie fake hardware.

### UR5 (prawdziwy robot)

Adres IP robota można odczytać na panelu (zakładka *About*). Na panelu trzeba uruchomić program z `External Control`.

~~~bash
ros2 launch robot_click_controller all_nodes.launch.py robot_type:=ur5 \
  use_fake_hardware:=false robot_ip:=<IP_ROBOTA> \
  ur5_controller:=scaled_joint_trajectory_controller
~~~

Wtedy komendy trafiają na `/scaled_joint_trajectory_controller/joint_trajectory`.

### Argumenty `all_nodes.launch.py`

| Argument | Domyślnie | Opis |
|---|---|---|
| `robot_type` | `turtlebot` | `turtlebot` lub `ur5` |
| `use_fake_hardware` | `true` | UR5: symulacja (`true`) lub prawdziwy robot (`false`) |
| `robot_ip` | `yyy.yyy.yyy.yyy` | UR5: adres IP robota (przy symulacji bez znaczenia) |
| `ur5_controller` | `joint_trajectory_controller` | UR5: kontroler ramienia |

---

## 4. Uruchomienie ręczne (w osobnych terminalach)

### TurtleBot3

**Terminal 1** – symulacja Gazebo:
~~~bash
source /opt/ros/humble/setup.bash
[ -f /usr/share/gazebo/setup.sh ] && source /usr/share/gazebo/setup.sh
[ -f /opt/ros/humble/share/gazebo_ros/local_setup.bash ] && source /opt/ros/humble/share/gazebo_ros/local_setup.bash
export GAZEBO_PLUGIN_PATH=/opt/ros/humble/lib:${GAZEBO_PLUGIN_PATH}
export GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models:${GAZEBO_MODEL_PATH}
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo empty_world.launch.py
~~~

**Terminal 2** – okno sterowania i węzeł sterujący:
~~~bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_click_controller teleop_launch.py robot_type:=turtlebot
~~~

**Terminal 3** (opcjonalnie) – podgląd wysyłanych poleceń:
~~~bash
source /opt/ros/humble/setup.bash
ros2 topic echo /cmd_vel
~~~

### UR5 (symulacja)

**Terminal 1** – sterownik UR5 z RViz:
~~~bash
ros2 launch ur_robot_driver ur_control.launch.py ur_type:=ur5 robot_ip:=yyy.yyy.yyy.yyy \
  use_fake_hardware:=true launch_rviz:=true initial_joint_controller:=joint_trajectory_controller
~~~

**Terminal 2** – okno sterowania i węzeł sterujący:
~~~bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_click_controller teleop_launch.py robot_type:=ur5 \
  ur5_topic:=/joint_trajectory_controller/joint_trajectory
~~~

Sprawdzenie, czy kontroler ramienia działa:
~~~bash
ros2 control list_controllers
~~~
(przy `joint_trajectory_controller` powinno być `active`).

---

## 5. Rozwiązywanie problemów

- **Robot nie pojawia się w Gazebo** – zamknij wszystko (Ctrl+C), wyłącz pozostałe procesy i uruchom ponownie:
  ~~~bash
  killall -9 gzserver gzclient
  ~~~
- **TurtleBot odjechał poza widok** – w Gazebo: *Edit → Reset Model Poses*.
- **Komunikaty `RTPS_TRANSPORT_SHM Error ... open_and_lock_file failed`** – są nieszkodliwe (pozostałości po poprzednich procesach). Aby się ich pozbyć, zamknij wszystkie procesy ROS i wykonaj:
  ~~~bash
  rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_*
  ~~~
- **UR5: `Failed to connect to robot`** przy symulacji – upewnij się, że używasz `use_fake_hardware:=true` (w gałęzi `humble` sterownika argument nazywa się `use_fake_hardware`, a nie `use_mock_hardware`).