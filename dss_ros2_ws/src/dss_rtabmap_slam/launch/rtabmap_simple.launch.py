#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time')
    rtabmap_args = LaunchConfiguration('rtabmap_args')
    
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time for bag file playback'
        ),
        
        DeclareLaunchArgument(
            'rtabmap_args',
            default_value='--delete_db_on_start',
            description='RTAB-Map arguments'
        ),
        
        # Set environment variable for RTAB-Map
        SetEnvironmentVariable('RTABMAP_SYNC_MULTI_RGBD', '0'),
        
        # RTAB-Map 메인 노드만 (3D Lidar SLAM)
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[{
                # 기본 설정
                'use_sim_time': use_sim_time,
                'frame_id': 'base_link',
                'map_frame_id': 'map',
                'odom_frame_id': 'odom',
                'publish_tf': True,
                'wait_for_transform_duration': 0.2,
                
                # 입력 토픽 설정
                'subscribe_depth': False,
                'subscribe_rgb': False,
                'subscribe_scan_cloud': True,
                'approx_sync': True,
                
                # 3D 클라우드 처리 설정
                'cloud_decimation': 2,
                'cloud_voxel_size': 0.1,
                'cloud_max_depth': 30.0,
                'cloud_min_depth': 0.5,
                
                # SLAM 파라미터
                'Mem/IncrementalMemory': 'true',
                'Reg/Strategy': '1',  # ICP
                'database_path': '~/.ros/rtabmap_dss.db',
                'queue_size': '30'
            }],
            remappings=[
                ('cloud', '/velodyne_points'),
                ('imu', '/imu/data'),
                ('odom', '/odom'),
                ('scan_cloud', '/velodyne_points')
            ],
            arguments=[rtabmap_args]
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
