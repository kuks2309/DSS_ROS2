#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        
        # RTAB-Map 노드 - 최소한의 설정으로 오류 방지
        Node(
            package='rtabmap_slam',  # ROS2에서는 rtabmap_slam 패키지 사용
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[{
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'frame_id': 'base_link',
                'subscribe_scan_cloud': True,
                'subscribe_scan': False,
                'subscribe_depth': False,
                'subscribe_rgb': False,
                
                # 핵심 수정: 포인트클라우드 처리 파라미터
                'cloud_max_depth': 0.0,      # 깊이 필터링 비활성화
                'cloud_min_depth': 0.0,      # 최소 깊이 필터링 비활성화  
                'cloud_voxel_size': 0.0,     # 복셀 필터링 비활성화
                'scan_cloud_max_points': 0,  # 포인트 개수 제한 해제
                'cloud_noise_filtering_radius': 0.0,  # 노이즈 필터링 비활성화
                
                # 안정성을 위한 설정
                'queue_size': 5,
                'approx_sync': True,
                'wait_for_transform_duration': 0.2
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
            name='base_to_velodyne_tf',
            arguments=['0', '0', '0.5', '0', '0', '0', 'base_link', 'velodyne']
        )
    ])
