from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'robot_click_controller'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Lukasz',
    maintainer_email='lukasz@example.com',
    description='ROS 2 click interface for TurtleBot and UR5',
    license='MIT',
    entry_points={
        'console_scripts': [
            'click_window_node = robot_click_controller.click_window_node:main',
            'robot_controller_node = robot_click_controller.robot_controller_node:main',
        ],
    },
)
