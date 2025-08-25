#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2

class PointCloudFixer(Node):
    def __init__(self):
        super().__init__('pointcloud_fixer')
        
        # 구독자와 퍼블리셔 설정
        self.subscription = self.create_subscription(
            PointCloud2,
            '/velodyne_points_raw',  # 원본 토픽
            self.pointcloud_callback,
            10
        )
        
        self.publisher = self.create_publisher(
            PointCloud2,
            '/velodyne_points',  # 수정된 토픽
            10
        )
        
        self.get_logger().info('PointCloud Fixer Node Started - Velodyne 22-byte format')
    
    def pointcloud_callback(self, msg):
        try:
            # 새로운 메시지 생성
            fixed_msg = PointCloud2()
            
            # 헤더 및 필드 정보 복사
            fixed_msg.header = msg.header
            fixed_msg.fields = msg.fields
            fixed_msg.is_bigendian = msg.is_bigendian
            fixed_msg.is_dense = msg.is_dense
            
            # Velodyne 포인트 구조 확인 및 point_step 계산
            # x(4) + y(4) + z(4) + intensity(4) + ring(2) + time(4) = 22 bytes
            expected_point_step = 22
            
            # 원본 메시지의 point_step 사용 (22여야 함)
            if msg.point_step > 0:
                point_step = msg.point_step
            else:
                point_step = expected_point_step
                self.get_logger().warn(f'Original point_step was 0, using {expected_point_step}')
            
            # 포인트 개수 계산
            data_size = len(msg.data)
            if point_step > 0:
                num_points = data_size // point_step
                # 남는 바이트가 있으면 버림
                actual_data_size = num_points * point_step
            else:
                self.get_logger().error('Invalid point_step, skipping message')
                return
            
            # 메타데이터 설정
            fixed_msg.height = 1  # Unorganized point cloud
            fixed_msg.width = num_points
            fixed_msg.point_step = point_step
            fixed_msg.row_step = fixed_msg.width * fixed_msg.point_step  # 핵심 수정!
            
            # 데이터 복사 (크기 조정)
            if actual_data_size <= data_size:
                fixed_msg.data = msg.data[:actual_data_size]
            else:
                fixed_msg.data = msg.data
            
            # 최종 검증
            expected_size = fixed_msg.row_step * fixed_msg.height
            actual_size = len(fixed_msg.data)
            
            if (fixed_msg.row_step > 0 and 
                actual_size == expected_size and
                fixed_msg.width > 0):
                
                self.publisher.publish(fixed_msg)
                self.get_logger().debug(
                    f'Fixed pointcloud: {num_points} points, '
                    f'point_step={point_step}, row_step={fixed_msg.row_step}, '
                    f'data_size={actual_size}'
                )
            else:
                self.get_logger().warn(
                    f'Validation failed - width={fixed_msg.width}, '
                    f'point_step={point_step}, row_step={fixed_msg.row_step}, '
                    f'data_size={actual_size}, expected={expected_size}'
                )
                
        except Exception as e:
            self.get_logger().error(f'Error processing pointcloud: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = PointCloudFixer()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
