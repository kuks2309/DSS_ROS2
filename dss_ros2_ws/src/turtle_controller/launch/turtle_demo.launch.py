#!/usr/bin/env python3
# turtle_controller/launch/turtle_demo.launch.py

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
        
        # C++ 직선 이동 노드 (기본으로 비활성화)
        # Node(
        #     package='turtle_controller',
        #     executable='move_straight_cpp',
        #     name='move_straight_controller',
        #     output='screen'
        # ),
        
        # Python 직선 이동 노드 (활성화)
        Node(
            package='turtle_controller',
            executable='move_straight_py',
            name='move_straight_controller',
            output='screen'
        ),
    ])