#!/usr/bin/env python3
# turtle_controller/turtle_controller/move_straight.py

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

class MoveStraightController(Node):
    def __init__(self):
        super().__init__('move_straight_controller')
        
        # cmd_vel 토픽에 Twist 메시지 발행자 생성
        self.cmd_vel_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        # 거북이 위치 정보 구독자 생성
        self.pose_subscriber = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        
        # 타이머 생성 (0.1초 마다 실행)
        self.timer = self.create_timer(0.1, self.control_callback)
        
        # 초기 설정
        self.target_distance = 3.0  # 3미터 이동
        self.linear_speed = 1.0     # 1m/s 속도
        self.start_x = 0.0
        self.start_y = 0.0
        self.distance_traveled = 0.0
        self.is_moving = False
        self.current_pose = None
        
        self.get_logger().info('MoveStraight Controller 시작! 3미터 직진합니다.')

    def pose_callback(self, msg):
        """Pose 콜백 함수: 거북이 위치 정보 수신"""
        self.current_pose = msg
        
        # 첫 번째 위치 정보를 시작점으로 설정
        if not self.is_moving:
            self.start_x = self.current_pose.x
            self.start_y = self.current_pose.y
            self.is_moving = True
            self.get_logger().info(f'시작 위치: ({self.start_x:.2f}, {self.start_y:.2f})')
        
        # 이동 거리 계산
        self.distance_traveled = math.sqrt(
            (self.current_pose.x - self.start_x)**2 + 
            (self.current_pose.y - self.start_y)**2
        )
    
    def control_callback(self):
        """Twist 메시지 발행 콜백 함수"""
        twist_msg = Twist()
        
        if self.distance_traveled < self.target_distance:
            # 목표 거리에 달성할 때까지 직진
            twist_msg.linear.x = self.linear_speed
            twist_msg.angular.z = 0.0
            
            # 1초마다 로그 출력 (제한)
            if int(self.get_clock().now().nanoseconds / 1e9) % 1 == 0:
                self.get_logger().info(f'이동 중... 현재 거리: {self.distance_traveled:.2f}m / 목표: {self.target_distance:.2f}m')
        else:
            # 목표 도달 시 정지
            twist_msg.linear.x = 0.0
            twist_msg.angular.z = 0.0
            
            self.get_logger().info(f'목표 도달! 총 이동 거리: {self.distance_traveled:.2f}m', once=True)
        
        self.cmd_vel_publisher.publish(twist_msg)

def main(args=None):
    """Main 함수"""
    rclpy.init(args=args)
    
    try:
        node = MoveStraightController()
        rclpy.spin(node)
    except KeyboardInterrupt:
        print('\n사용자가 중단했습니다.')
    finally:
        if 'node' in locals():
            node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()