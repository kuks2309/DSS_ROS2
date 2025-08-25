from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan',
            output='screen',
            remappings=[
                ('cloud_in', 'dss/lidar'),  # DSS LiDAR 입력
                ('scan', 'scan_2d')         # 2D 스캔 출력
            ],
            parameters=[{
                'min_height': -1.0,
                'max_height': 1.0,
                'angle_min': -3.14159,
                'angle_max': 3.14159,
                'range_min': 0.1,
                'range_max': 50.0,
                'use_inf': True,
                'transform_tolerance': 1.0
            }]
        )
    ])
