#!/usr/bin/env python3
"""
DSS LiDAR SLAM Launch File - Debug Version
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    
    # Launch arguments
    declared_arguments = [
        DeclareLaunchArgument('use_sim_time', default_value='false', 
                              description='Use simulation time'),
        DeclareLaunchArgument('delete_db_on_start', default_value='true',
                              description='Delete database on start'),
        DeclareLaunchArgument('localization', default_value='false',
                              description='Launch in localization mode'),
        DeclareLaunchArgument('rviz', default_value='true',
                              description='Launch RViz'),
        DeclareLaunchArgument('debug', default_value='true',
                              description='Enable debug output'),
    ]
    
    # Get configurations
    use_sim_time = LaunchConfiguration('use_sim_time')
    delete_db_on_start = LaunchConfiguration('delete_db_on_start')
    localization = LaunchConfiguration('localization')
    rviz = LaunchConfiguration('rviz')
    debug = LaunchConfiguration('debug')
    
    # RTAB-Map parameters with debug settings
    rtabmap_parameters = {
        'use_sim_time': use_sim_time,
        'frame_id': 'base_link',
        'odom_frame_id': 'odom',
        'map_frame_id': 'map',
        'database_path': '~/.ros/rtabmap_dss_debug.db',
        'queue_size': 100,  # 큐 사이즈 증가
        'approx_sync': True,
        
        # Subscribe settings
        'subscribe_scan_cloud': True,
        'subscribe_scan': False,
        'subscribe_depth': False,
        'subscribe_rgb': False,
        'subscribe_stereo': False,
        'subscribe_user_data': False,
        'subscribe_odom': True,
        
        # Debug parameters
        'topic_queue_size': 30,  # 토픽 큐 증가
        'sync_queue_size': 100,  # 동기화 큐 증가
        
        # SLAM parameters
        'Mem/IncrementalMemory': 'true',
        'Mem/InitWMWithAllNodes': 'false',
        'Rtabmap/TimeThr': '0',  # 시간 제한 해제
        'Mem/RehearsalSimilarity': '0.45',
        'Reg/Force3DoF': 'true',
        
        # ICP parameters
        'Reg/Strategy': '1',  # ICP
        'Icp/PointToPlane': 'true',
        'Icp/Iterations': '30',
        'Icp/VoxelSize': '0.05',
        'Icp/MaxCorrespondenceDistance': '0.15',
        
        # Grid parameters
        'Grid/Sensor': '1',    # Laser scan
        'Grid/3D': 'false',    # 2D grid map
        'Grid/RayTracing': 'true',
        'Grid/RangeMax': '30.0',
        'Grid/CellSize': '0.05',
        'Grid/FromDepth': 'false',
    }
    
    return LaunchDescription(declared_arguments + [
        
        # Static transforms
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_lidar_tf',
            arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'lidar_frame'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # RTAB-Map with debug output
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
            arguments=['--delete_db_on_start', '-d'] if delete_db_on_start else ['-d'],
            condition=UnlessCondition(localization)
        ),
        
        # Simple RViz (no config file)
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}],
            condition=IfCondition(rviz)
        ),
    ])
