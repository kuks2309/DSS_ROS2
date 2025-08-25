#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument('rgb_topic', default_value='/camera/color/image_raw'),
        DeclareLaunchArgument('depth_topic', default_value='/camera/depth/image_raw'),
        DeclareLaunchArgument('camera_info_topic', default_value='/camera/color/camera_info'),
        DeclareLaunchArgument('frame_id', default_value='base_link'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('rtabmapviz', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='false'),
        
        # Static Transform: base_link to camera_link
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_camera',
            arguments=['0.0', '0.0', '0.2', '0.0', '0.0', '0.0', 'base_link', 'camera_link'],
            output='screen'
        ),

        # RGB-D Sync Node
        Node(
            package='rtabmap_sync',
            executable='rgbd_sync',
            name='rgbd_sync',
            output='screen',
            parameters=[{
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'approx_sync': True,
                'queue_size': 10,
            }],
            remappings=[
                ('rgb/image', LaunchConfiguration('rgb_topic')),
                ('depth/image', LaunchConfiguration('depth_topic')),
                ('rgb/camera_info', LaunchConfiguration('camera_info_topic')),
                ('rgbd_image', 'rgbd_image')  # for rtabmap
            ]
        ),

        # RTAB-Map Node (Visual SLAM without GPS/Odom)
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[{
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                
                # Frame settings
                'frame_id': LaunchConfiguration('frame_id'),
                'subscribe_depth': True,
                'subscribe_rgb': True,
                'subscribe_odom': False,  # Odom 사용 안함
                'subscribe_scan': False,
                'subscribe_scan_cloud': False,
                
                # Visual SLAM 모드 설정
                'Reg/Strategy': '0',              # Visual registration only
                'Vis/EstimationType': '1',        # Visual odometry
                'RGBD/Enabled': True,             # RGB-D SLAM
                
                # Grid/OctoMap 설정
                'Grid/3D': True,                  # 3D 맵 생성
                'Grid/Sensor': '1',               # 센서 기반 그리드
                'Grid/RayTracing': True,          # 레이 트레이싱
                'Grid/MaxObstacleHeight': '2.0',  # 최대 장애물 높이
                'Grid/MaxGroundHeight': '0.1',    # 최대 지면 높이
                'Grid/CellSize': '0.05',          # 그리드 셀 크기
                
                # Visual Feature 파라미터 강화
                'Vis/MaxFeatures': '1000',        # 최대 특징점 수
                'Vis/MinInliers': '20',           # 최소 인라이어 수
                'Vis/InlierDistance': '0.1',      # 인라이어 거리
                'SURF/HessianThreshold': '100',   # SURF 검출 임계값
                'SURF/OctaveLayers': '3',         # SURF 옥타브 레이어
                'SURF/Extended': False,           # SURF 확장 기술자
                
                # Loop Closure 설정
                'Mem/RehearsalSimilarity': '0.6', # 메모리 유사도
                'Mem/ImagePreDecimation': '2',    # 이미지 전처리 감소
                'Mem/ImagePostDecimation': '1',   # 이미지 후처리 감소
                
                # RTAB-Map 핵심 설정
                'Rtabmap/TimeThr': '700',         # 시간 임계값 (ms)
                'Rtabmap/DetectionRate': '1',     # 감지 비율
                'Rtabmap/StartNewMapOnLoopClosure': False,
                
                # 메모리 관리
                'Mem/IncrementalMemory': True,    # 증분 메모리
                'Mem/InitWMWithAllNodes': False,  # 모든 노드로 WM 초기화 안함
                'Mem/STMSize': '30',              # 단기 메모리 크기
                
                # RGBD 파라미터
                'RGBD/NeighborLinkRefining': True,  # 이웃 링크 정제
                'RGBD/ProximityBySpace': True,      # 공간 근접성
                'RGBD/AngularUpdate': '0.1',        # 각도 업데이트
                'RGBD/LinearUpdate': '0.1',         # 선형 업데이트
                
                # 최적화 설정
                'Optimizer/Strategy': '0',        # TORO 최적화
                'Optimizer/Iterations': '20',     # 최적화 반복
                
                # 기타 설정
                'queue_size': 10,
                'approx_sync': True
            }],
            remappings=[
                ('rgb/image', LaunchConfiguration('rgb_topic')),
                ('depth/image', LaunchConfiguration('depth_topic')),
                ('rgb/camera_info', LaunchConfiguration('camera_info_topic'))
            ],
            arguments=['--delete_db_on_start']
        ),

        # RTAB-Map Visualization
        Node(
            package='rtabmap_viz',
            executable='rtabmap_viz',
            name='rtabmapviz',
            output='screen',
            condition=IfCondition(LaunchConfiguration('rtabmapviz')),
            parameters=[{
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'subscribe_depth': True,
                'subscribe_rgb': True,
                'subscribe_odom_info': False,
                'frame_id': LaunchConfiguration('frame_id'),
                'queue_size': 10,
                'approx_sync': True
            }],
            remappings=[
                ('rgb/image', LaunchConfiguration('rgb_topic')),
                ('depth/image', LaunchConfiguration('depth_topic')),
                ('rgb/camera_info', LaunchConfiguration('camera_info_topic'))
            ]
        ),

        # RViz (optional)
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            condition=IfCondition(LaunchConfiguration('rviz')),
            arguments=['-d', '$(find-pkg-share rtabmap_demos)/launch/config/rgbd.rviz'],
            output='screen'
        )
    ])
