# robot_click_controller

Pakiet ROS 2 (Humble) w Pythonie z oknem klikniec do sterowania robotem (TurtleBot oraz UR 5).

## Instalacja i uruchomienie

~~~bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone [https://github.com/kaleklukasz721/robot-click-controller.git](https://github.com/kaleklukasz721/robot-click-controller.git)
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_click_controller
source ~/ros2_ws/install/setup.bash

ros2 launch robot_click_controller teleop_launch.py robot_type:=turtlebot
# lub dla UR 5:
ros2 launch robot_click_controller teleop_launch.py robot_type:=ur5
~~~
