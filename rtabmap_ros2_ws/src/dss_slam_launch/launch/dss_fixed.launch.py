#!/usr/bin/env python3
"""
DSS LiDAR SLAM Launch File - Fixed TF Version
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import os

def generate_launch_description():
    
    # Launch arguments
    declared_arguments = [
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('delete_db_on_start', default_value='true'),
        DeclareLaunchArgument('localization', default_value='false'),
        DeclareLaunchArgument('rviz', default_value='true'),
    ]
    
    # Get configurations
    use_sim_time = LaunchConfiguration('use_sim_time')
    delete_db_on_start = LaunchConfiguration('delete_db_on_start')
    localization = LaunchConfiguration('localization')
    rviz = LaunchConfiguration('rviz')
    
    # RTAB-Map parameters
    rtabmap_parameters = {
        'use_sim_time': use_sim_time,
        'frame_id': 'base_link',
        'odom_frame_id': 'odom',
        'map_frame_id': 'map',
        'database_path': '~/.ros/rtabmap_dss.db',
        'queue_size': 100,
        'approx_sync': True,
        'wait_for_transform': 0.5,  # TF 대기 시간 증가
        
        # Subscribe settings
        'subscribe_scan_cloud': True,
        'subscribe_scan': False,
        'subscribe_depth': False,
        'subscribe_rgb': False,
        'subscribe_stereo': False,
        'subscribe_user_data': False,
        'subscribe_odom': True,
        
        # Queue parameters  
        'topic_queue_size': 30,
        'sync_queue_size': 100,
        
        # SLAM parameters
        'Mem/IncrementalMemory': 'true',
        'Mem/InitWMWithAllNodes': 'false',
        'Rtabmap/TimeThr': '0',
        'Mem/RehearsalSimilarity': '0.45',
        'Reg/Force3DoF': 'true',
        
        # ICP parameters
        'Reg/Strategy': '1',
        'Icp/PointToPlane': 'true',
        'Icp/Iterations': '30',
        'Icp/VoxelSize': '0.05',
        'Icp/MaxCorrespondenceDistance': '0.15',
        
        # Grid parameters
        'Grid/Sensor': '1',
        'Grid/3D': 'false',
        'Grid/RayTracing': 'true',
        'Grid/RangeMax': '30.0',
        'Grid/CellSize': '0.05',
        'Grid/FromDepth': 'false',
    }
    
    return LaunchDescription(declared_arguments + [
        
        # TF Publishers
        # map -> odom (초기 위치, RTAB-Map이 나중에 업데이트)
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom_tf',
            arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # base_link -> lidar_frame
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_lidar_tf',
            arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'lidar_frame'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # RTAB-Map SLAM
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[rtabmap_parameters],
            remappings=[
                ('scan_cloud', '/dss/lidar'),
                ('odom', '/dss/odom')
            ],
            arguments=['--delete_db_on_start'] if delete_db_on_start else [],
            condition=UnlessCondition(localization)
        ),
        
        # RViz
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}],
            condition=IfCondition(rviz)
        ),
    ])
