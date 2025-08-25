#!/usr/bin/env python3
"""
DSS Debug Launch - 토픽 상태 확인용
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    # Launch arguments
    declared_arguments = [
        DeclareLaunchArgument('check_topics', default_value='true',
                              description='Check topic status'),
        DeclareLaunchArgument('rviz_simple', default_value='true',
                              description='Launch simple RViz'),
    ]
    
    check_topics = LaunchConfiguration('check_topics')
    rviz_simple = LaunchConfiguration('rviz_simple')
    
    return LaunchDescription(declared_arguments + [
        
        # Topic 확인
        ExecuteProcess(
            cmd=['ros2', 'topic', 'list'],
            name='topic_list',
            condition=IfCondition(check_topics)
        ),
        
        # Simple RViz (설정 파일 없이)
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            condition=IfCondition(rviz_simple)
        ),
        
        # TF publisher (base_link -> lidar_link)
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_lidar_tf',
            arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'lidar_link']
        ),
    ])
