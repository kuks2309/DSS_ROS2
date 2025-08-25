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
            default_value='--delete_db_on_start --udebug',
            description='RTAB-Map arguments'
        ),
        
        # Set environment variable for RTAB-Map
        SetEnvironmentVariable('RTABMAP_SYNC_MULTI_RGBD', '0'),
        
        # RTAB-Map 메인 노드 (3D Lidar SLAM)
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
                'tf_delay': 0.1,
                'wait_for_transform_duration': 0.2,
                
                # 입력 토픽 설정
                'subscribe_depth': False,
                'subscribe_rgb': False,
                'subscribe_scan_cloud': True,
                'subscribe_odom_info': False,
                'approx_sync': True,
                
                # 3D 클라우드 처리 설정
                'cloud_max_depth': 30.0,
                'cloud_min_depth': 0.5,
                'cloud_decimation': 2,
                'cloud_voxel_size': 0.1,
                'cloud_noise_filtering_radius': 0.05,
                'cloud_noise_filtering_min_neighbors': 2,
                'cloud_floor_culling_height': 0.1,
                'cloud_ceiling_culling_height': 3.0,
                
                # 그리드 맵 설정
                'grid_3d': False,
                'grid_max_ground_height': 0.1,
                'grid_max_obstacle_height': 2.0,
                'grid_noise_filtering_radius': 0.0,
                'grid_noise_filtering_min_neighbors': 5,
                'grid_cell_size': 0.05,
                
                # SLAM 파라미터
                'Mem/IncrementalMemory': 'true',
                'Mem/InitWMWithAllNodes': 'false',
                'Mem/RehearsalSimilarity': '0.6',
                'Mem/NotLinkedNodesKept': 'false',
                'Mem/STMSize': '30',
                'Mem/LazyCreation': 'true',
                
                # ICP 설정
                'Icp/VoxelSize': '0.05',
                'Icp/MaxCorrespondenceDistance': '0.1',
                'Icp/MaxIterations': '30',
                'Icp/PointToPlane': 'true',
                'Icp/Epsilon': '0.001',
                'Icp/PointToPlaneK': '5',
                'Icp/PointToPlaneRadius': '0.3',
                'Icp/MaxTranslation': '2.0',
                'Icp/MaxRotation': '0.78',
                
                # Loop closure 설정
                'Rtabmap/TimeThr': '0',
                'Rtabmap/MemoryThr': '0',
                'Rtabmap/DetectionRate': '1.0',
                'Rtabmap/CreateIntermediateNodes': 'false',
                'Rtabmap/MaxRetrieved': '2',
                'Rtabmap/LoopClosureReextractFeatures': 'false',
                
                # Registration 설정
                'Reg/Strategy': '1',  # ICP
                'Reg/Force3DoF': 'false',
                
                # Graph optimization
                'RGBD/OptimizeFromGraphEnd': 'false',
                'RGBD/OptimizeMaxError': '1.0',
                'Optimizer/Strategy': '1',  # g2o
                'Optimizer/Iterations': '20',
                'Optimizer/Epsilon': '0.0001',
                
                # Database 설정
                'database_path': '~/.ros/rtabmap_dss.db',
                'Db/SqliteInMemory': 'false',
                
                # 기타
                'queue_size': '30',
                'scan_normal_k': '0'
            }],
            remappings=[
                ('cloud', '/velodyne_points'),
                ('imu', '/imu/data'),
                ('odom', '/odom'),
                ('scan_cloud', '/velodyne_points'),
                ('gps/fix', '/fix')
            ],
            arguments=[rtabmap_args]
        ),
        
        # RTAB-Map 시각화 노드 (올바른 실행 파일명)
        Node(
            package='rtabmap_viz',
            executable='rtabmap_viz',
            name='rtabmap_viz',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'subscribe_depth': False,
                'subscribe_rgb': False,
                'subscribe_scan_cloud': True,
                'frame_id': 'base_link',
                'wait_for_transform_duration': 0.2,
                'approx_sync': True
            }],
            remappings=[
                ('cloud', '/velodyne_points'),
                ('odom', '/odom'),
                ('scan_cloud', '/velodyne_points')
            ]
        ),
        
        # Static transform publishers for coordinate frames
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
