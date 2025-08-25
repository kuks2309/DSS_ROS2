#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import os

def generate_launch_description():
    return LaunchDescription([
        # Launch argument
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        
        # 포인트클라우드 수정 노드 (핵심!)
        Node(
            package='dss_rtabmap_slam',
            executable='pointcloud_fixer.py',
            name='pointcloud_fixer',
            output='screen',
            parameters=[{
                'use_sim_time': LaunchConfiguration('use_sim_time')
            }],
            remappings=[
                ('velodyne_points_raw', '/velodyne_points'),  # rosbag의 원본 토픽
                ('velodyne_points', '/velodyne_points_fixed')  # 수정된 토픽
            ]
        ),
        
        # RTAB-Map (수정된 포인트클라우드 사용)
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[{
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'frame_id': 'base_link',
                'subscribe_scan_cloud': True,
                'subscribe_depth': False,
                'subscribe_rgb': False,
                'subscribe_scan': False,
                
                # 오류 방지를 위한 설정
                'cloud_max_depth': 0.0,
                'cloud_min_depth': 0.0,
                'cloud_voxel_size': 0.0,
                'scan_cloud_max_points': 0,
                'cloud_noise_filtering_radius': 0.0,
                
                'sync_queue_size': 5,
                'approx_sync': True
            }],
            remappings=[
                ('scan_cloud', '/velodyne_points_fixed'),  # 수정된 포인트클라우드
                ('odom', '/odom')
            ],
            arguments=['--delete_db_on_start']
        ),
        
        # 좌표 변환
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_velodyne',
            arguments=['0', '0', '0.5', '0', '0', '0', 'base_link', 'velodyne']
        )
    ])
