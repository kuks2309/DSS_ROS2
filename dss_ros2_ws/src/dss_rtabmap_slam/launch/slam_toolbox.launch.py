#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time for bag file playback'
        ),
        
        # SLAM Toolbox (2D SLAM)
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'slam_toolbox.odom_frame': 'odom',
                'slam_toolbox.map_frame': 'map',
                'slam_toolbox.base_frame': 'base_link',
                'slam_toolbox.scan_topic': '/scan',
                'slam_toolbox.map_update_interval': 5.0,
                'slam_toolbox.resolution': 0.05,
                'slam_toolbox.max_laser_range': 30.0,
                'slam_toolbox.minimum_time_interval': 0.5,
                'slam_toolbox.transform_timeout': 0.2,
                'slam_toolbox.tf_buffer_duration': 30.0,
                'slam_toolbox.stack_size_to_use': 40000000,
            }]
        ),
        
        # Point Cloud to LaserScan 변환
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'target_frame': 'base_link',
                'transform_tolerance': 0.01,
                'min_height': -0.5,
                'max_height': 2.0,
                'angle_min': -3.14159,
                'angle_max': 3.14159,
                'angle_increment': 0.017453,  # 1 degree
                'scan_time': 0.1,
                'range_min': 0.5,
                'range_max': 30.0,
                'use_inf': True,
                'inf_epsilon': 1.0
            }],
            remappings=[
                ('cloud_in', '/velodyne_points'),
                ('scan', '/scan')
            ]
        ),
        
        # Static transform publishers
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_link_to_velodyne',
            arguments=['0', '0', '0.5', '0', '0', '0', 'base_link', 'velodyne']
        ),
        
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_link_to_imu',
            arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'imu_link']
        )
    ])
