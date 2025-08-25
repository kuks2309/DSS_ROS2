#!/usr/bin/env python3
# turtle_controller/turtle_controller/move_square.py

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

class MoveSquareController(Node):
    def __init__(self):
        super().__init__('move_square_controller')
        
        # cmd_vel 토픽에 Twist 메시지 발행자 생성
        self.cmd_vel_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        # 거북이 위치 정보 구독자 생성
        self.pose_subscriber = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        
        # 타이머 생성 (0.1초 마다 실행)
        self.timer = self.create_timer(0.1, self.control_callback)
        
        # 초기 설정
        self.side_length = 3.0      # 정사각형 한 변의 길이
        self.linear_speed = 1.0     # 직진 속도
        self.angular_speed = 1.0    # 회전 속도
        
        # 상태 관리
        self.state = 'move'  # 'move' 또는 'turn'
        self.side_count = 0  # 완성된 변의 수
        self.start_x = 0.0
        self.start_y = 0.0
        self.start_theta = 0.0
        self.is_initialized = False
        self.current_pose = None
        
        self.get_logger().info('MoveSquare Controller 시작! 정사각형 경로를 그립니다.')

    def pose_callback(self, msg):
        """Pose 콜백 함수: 거북이 위치 정보 수신"""
        self.current_pose = msg
        
        # 첫 번째 위치 정보를 시작점으로 설정
        if not self.is_initialized:
            self.start_x = self.current_pose.x
            self.start_y = self.current_pose.y
            self.start_theta = self.current_pose.theta
            self.is_initialized = True
            self.get_logger().info(f'시작 위치: ({self.start_x:.2f}, {self.start_y:.2f})')
    
    def control_callback(self):
        """Twist 메시지 발행 콜백 함수"""
        if not self.is_initialized or self.current_pose is None:
            return
            
        twist_msg = Twist()
        
        if self.side_count >= 4:
            # 정사각형 완성
            twist_msg.linear.x = 0.0
            twist_msg.angular.z = 0.0
            self.get_logger().info('정사각형 경로 완성!', once=True)
        elif self.state == 'move':
            # 직진 상태
            distance_traveled = math.sqrt(
                (self.current_pose.x - self.start_x)**2 + 
                (self.current_pose.y - self.start_y)**2
            )
            
            if distance_traveled < self.side_length:
                twist_msg.linear.x = self.linear_speed
                twist_msg.angular.z = 0.0
                self.get_logger().info(f'변 {self.side_count + 1} 이동 중... {distance_traveled:.2f}m / {self.side_length:.2f}m')
            else:
                # 한 변 완성, 회전 시작
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = 0.0
                self.state = 'turn'
                self.start_theta = self.current_pose.theta
                self.get_logger().info(f'변 {self.side_count + 1} 완성! 회전 시작')
                
        elif self.state == 'turn':
            # 회전 상태 (90도 회전)
            angle_rotated = abs(self.current_pose.theta - self.start_theta)
            target_angle = math.pi / 2  # 90도
            
            if angle_rotated < target_angle:
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.angular_speed
                self.get_logger().info(f'회전 중... {math.degrees(angle_rotated):.1f}° / 90.0°')
            else:
                # 회전 완성, 다음 변으로
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = 0.0
                self.state = 'move'
                self.side_count += 1
                self.start_x = self.current_pose.x
                self.start_y = self.current_pose.y
                self.get_logger().info(f'회전 완성! 다음 변({self.side_count + 1})으로 이동')
        
        self.cmd_vel_publisher.publish(twist_msg)

def main(args=None):
    """Main 함수"""
    rclpy.init(args=args)
    
    try:
        node = MoveSquareController()
        rclpy.spin(node)
    except KeyboardInterrupt:
        print('\n사용자가 중단했습니다.')
    finally:
        if 'node' in locals():
            node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()