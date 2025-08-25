#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Launch argument
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        
        # RTAB-Map 최소 설정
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
                
                # 오류 방지를 위한 핵심 설정
                'cloud_max_depth': 0.0,       # 필터링 비활성화
                'cloud_min_depth': 0.0,       # 필터링 비활성화
                'cloud_voxel_size': 0.0,      # 복셀 필터링 비활성화
                'scan_cloud_max_points': 0,   # 포인트 제한 해제
                'cloud_noise_filtering_radius': 0.0,  # 노이즈 필터링 비활성화
                
                'queue_size': 5,
                'approx_sync': True
            }],
            remappings=[
                ('scan_cloud', '/velodyne_points'),
                ('odom', '/odom')
            ],
            arguments=['--delete_db_on_start']
        ),
        
        # 기본 좌표 변환
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_velodyne',
            arguments=['0', '0', '0.5', '0', '0', '0', 'base_link', 'velodyne']
        )
    ])
