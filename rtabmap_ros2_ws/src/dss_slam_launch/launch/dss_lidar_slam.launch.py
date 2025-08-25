#!/usr/bin/env python3
"""
DSS LiDAR SLAM Launch File for RTAB-Map
Optimized for DSS robot with /dss/lidar topic
Uses binary-installed rtabmap-ros packages
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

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
        DeclareLaunchArgument('rtabmap_viz', default_value='false',
                              description='Launch RTAB-Map visualization'),
        DeclareLaunchArgument('lidar_topic', default_value='/dss/lidar',
                              description='LiDAR topic name'),
        DeclareLaunchArgument('odom_topic', default_value='/dss/odom',
                              description='Odometry topic name'),
        DeclareLaunchArgument('frame_id', default_value='base_link',
                              description='Base frame ID'),
        DeclareLaunchArgument('database_path', default_value='~/.ros/rtabmap_dss.db',
                              description='Path to RTAB-Map database'),
        DeclareLaunchArgument('queue_size', default_value='50',
                              description='Queue size for subscribers'),
    ]
    
    # Get configurations
    use_sim_time = LaunchConfiguration('use_sim_time')
    delete_db_on_start = LaunchConfiguration('delete_db_on_start')
    localization = LaunchConfiguration('localization')
    rviz = LaunchConfiguration('rviz')
    rtabmap_viz = LaunchConfiguration('rtabmap_viz')
    lidar_topic = LaunchConfiguration('lidar_topic')
    odom_topic = LaunchConfiguration('odom_topic')
    frame_id = LaunchConfiguration('frame_id')
    database_path = LaunchConfiguration('database_path')
    queue_size = LaunchConfiguration('queue_size')
    
    # RTAB-Map parameters for mapping
    rtabmap_mapping_parameters = {
        'use_sim_time': use_sim_time,
        'frame_id': frame_id,
        'odom_frame_id': 'odom',
        'map_frame_id': 'map',
        'database_path': database_path,
        'queue_size': queue_size,
        'approx_sync': True,
        
        # Subscribe settings
        'subscribe_scan_cloud': True,
        'subscribe_scan': False,
        'subscribe_depth': False,
        'subscribe_rgb': False,
        'subscribe_stereo': False,
        'subscribe_user_data': False,
        'subscribe_odom': True,
        
        # SLAM parameters
        'Mem/IncrementalMemory': 'true',
        'Mem/InitWMWithAllNodes': 'false',
        'Rtabmap/TimeThr': '700',
        'Mem/RehearsalSimilarity': '0.45',
        'Reg/Force3DoF': 'true',
        
        # ICP parameters
        'Reg/Strategy': '1',  # ICP
        'Icp/PointToPlane': 'true',
        'Icp/Iterations': '30',
        'Icp/VoxelSize': '0.05',
        'Icp/MaxCorrespondenceDistance': '0.15',
        'Icp/CorrespondenceRatio': '0.4',
        
        # Grid parameters for occupancy map
        'Grid/Sensor': '1',    # Laser scan
        'Grid/3D': 'false',    # 2D grid map
        'Grid/RayTracing': 'true',
        'Grid/RangeMax': '30.0',
        'Grid/CellSize': '0.05',
        'Grid/FromDepth': 'false',
        
        # Optimization
        'Optimizer/Strategy': '1',     # g2o
        'RGBD/ProximityBySpace': 'true',
        'RGBD/OptimizeFromGraphEnd': 'false',
        'RGBD/ProximityPathMaxNeighbors': '10',
    }
    
    # RTAB-Map parameters for localization
    rtabmap_localization_parameters = dict(rtabmap_mapping_parameters)
    rtabmap_localization_parameters.update({
        'Mem/IncrementalMemory': 'false',
        'Mem/InitWMWithAllNodes': 'true',
    })
    
    # RViz configuration file path
    rviz_config_file = None
    try:
        pkg_share = get_package_share_directory('dss_slam_launch')
        rviz_config_file = os.path.join(pkg_share, 'rviz', 'dss_slam.rviz')
        print(f"RViz config file path: {rviz_config_file}")
        print(f"File exists: {os.path.exists(rviz_config_file)}")
    except Exception as e:
        print(f"Error finding RViz config: {e}")
        rviz_config_file = None
    
    return LaunchDescription(declared_arguments + [
        
        # Static transforms
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_lidar_tf',
            arguments=['0', '0', '0.1', '0', '0', '0', frame_id, 'lidar_frame'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # RTAB-Map SLAM mode (mapping)
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[rtabmap_mapping_parameters],
            remappings=[
                ('scan_cloud', lidar_topic),
                ('odom', odom_topic)
            ],
            arguments=['--delete_db_on_start'] if delete_db_on_start else [],
            condition=UnlessCondition(localization)
        ),
        
        # RTAB-Map Localization mode
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            name='rtabmap',
            output='screen',
            parameters=[rtabmap_localization_parameters],
            remappings=[
                ('scan_cloud', lidar_topic),
                ('odom', odom_topic)
            ],
            condition=IfCondition(localization)
        ),
        
        # RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file] if rviz_config_file and os.path.exists(rviz_config_file) else [],
            parameters=[{'use_sim_time': use_sim_time}],
            condition=IfCondition(rviz)
        ),
        
        # RTAB-Map Visualization
        Node(
            package='rtabmap_viz',
            executable='rtabmap_viz',
            name='rtabmap_viz',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'subscribe_scan_cloud': True,
                'subscribe_odom': True,
                'frame_id': frame_id
            }],
            remappings=[
                ('scan_cloud', lidar_topic),
                ('odom', odom_topic)
            ],
            condition=IfCondition(rtabmap_viz)
        )
    ])
