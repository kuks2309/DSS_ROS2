#!/usr/bin/env python3
# turtle_controller/launch/turtle_square.launch.py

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
        
        # Python 정사각형 이동 노드
        Node(
            package='turtle_controller',
            executable='move_square_py',
            name='move_square_controller',
            output='screen'
        ),
    ])