#!/usr/bin/env python3
# turtle_controller/launch/turtle_circle.launch.py

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # TurtleSim 노드
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='turtlesim',
            output='screen'
        ),
        
        # Python 원형 주행 노드
        Node(
            package='turtle_controller',
            executable='move_circle_py',
            name='move_circle_controller',
            output='screen'
        ),
    ])