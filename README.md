# robot-click-controller

Pakiet ROS 2 Humble umożliwiający sterowanie robotem (TurtleBot3 / UR 5) kliknięciami myszy w oknie OpenCV.

## Szybkie uruchomienie jednym poleceniem (`launch`)

Po sklonowaniu i zbudowaniu paczki całość (symulacja Gazebo z robotem TurtleBot3, okno do klikania oraz podgląd komend `/cmd_vel`) uruchamia się automatycznie jednym poleceniem:

~~~bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_click_controller --symlink-install
source ~/ros2_ws/install/setup.bash
ros2 launch robot_click_controller all_nodes.launch.py robot_type:=turtlebot
~~~

### Kolejność startu:
1. Uruchamia się symulator **Gazebo** i wstawiany jest robot TurtleBot3 Burger.
2. Po pojawieniu się robota otwiera się okno sterowania **`robot_control_ui`** (kliknięcie powyżej środkowej linii = jazda do przodu, poniżej = jazda do tyłu).
3. W terminalu uruchamia się podgląd publikowanych poleceń `/cmd_vel` (co 5. wiadomość).

Uruchomienie w trybie manipulatora **UR 5** (`/scaled_joint_trajectory_controller/joint_trajectory`):

~~~bash
ros2 launch robot_click_controller all_nodes.launch.py robot_type:=ur5
~~~

---

## Stara instrukcja uruchomienia (ręcznie w osobnych terminalach)

### Wymagania wstępne
- Ubuntu 22.04 (np. WSL2) z zainstalowanym **ROS 2 Humble**
- Zainstalowane pakiety `turtlebot3-gazebo` oraz `gazebo-ros-pkgs` (dla symulacji TurtleBot3)
- Zbudowany workspace ROS 2 (np. `~/ros2_ws`)

### 1. Pobranie repozytorium i budowa paczki
~~~bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/kaleklukasz721/robot-click-controller.git
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_click_controller --symlink-install
source ~/ros2_ws/install/setup.bash
~~~

### 2. Uruchomienie symulacji robota w Gazebo (TurtleBot3)
W **pierwszym terminalu** załaduj środowisko ROS 2 i Gazebo, ustaw model robota oraz uruchom świat:
~~~bash
source /opt/ros/humble/setup.bash
[ -f /usr/share/gazebo/setup.sh ] && source /usr/share/gazebo/setup.sh
[ -f /opt/ros/humble/share/gazebo_ros/local_setup.bash ] && source /opt/ros/humble/share/gazebo_ros/local_setup.bash
export GAZEBO_PLUGIN_PATH=/opt/ros/humble/lib:${GAZEBO_PLUGIN_PATH}
export GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models:${GAZEBO_MODEL_PATH}
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo empty_world.launch.py
~~~

### 3. Uruchomienie okna sterowania kliknięciami
W **drugim terminalu** uruchom sterownik dla TurtleBota (otwiera okno `robot_control_ui`):
~~~bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_click_controller teleop_launch.py robot_type:=turtlebot
~~~
Kliknięcie powyżej środkowej linii wysyła komendę jazdy do przodu, a poniżej — do tyłu.

### 4. Podgląd wysyłanych poleceń (`/cmd_vel`)
W **trzecim terminalu** podejrzyj na żywo wiadomości publikowane na topic `/cmd_vel`:
~~~bash
source /opt/ros/humble/setup.bash
ros2 topic echo /cmd_vel
~~~
