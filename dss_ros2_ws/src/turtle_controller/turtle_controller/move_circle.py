#!/usr/bin/env python3
# turtle_controller/turtle_controller/move_circle.py

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

class MoveCircleController(Node):
    def __init__(self):
        super().__init__('move_circle_controller')
        
        # cmd_vel 토픽에 Twist 메시지 발행자 생성
        self.cmd_vel_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        # 거북이 위치 정보 구독자 생성
        self.pose_subscriber = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        
        # 타이머 생성 (0.1초 마다 실행)
        self.timer = self.create_timer(0.1, self.control_callback)
        
        # 초기 설정
        self.linear_speed = 2.0     # 2m/s 선형 속도
        self.angular_speed = 1.0    # 1rad/s 각속도 (반지름 2m 원)
        self.total_time = 2 * math.pi / self.angular_speed  # 한 바퀴 도는 시간
        self.start_time = self.get_clock().now()
        self.current_pose = None
        
        self.get_logger().info('MoveCircle Controller 시작! 원형 주행을 시작합니다.')
        self.get_logger().info(f'예상 소요 시간: {self.total_time:.1f}초')

    def pose_callback(self, msg):
        """Pose 콜백 함수: 거북이 위치 정보 수신"""
        self.current_pose = msg
    
    def control_callback(self):
        """Twist 메시지 발행 콜백 함수"""
        twist_msg = Twist()
        current_time = self.get_clock().now()
        elapsed_time = (current_time - self.start_time).nanoseconds / 1e9
        
        if elapsed_time < self.total_time:
            # 원형 주행
            twist_msg.linear.x = self.linear_speed
            twist_msg.angular.z = self.angular_speed
            
            progress = (elapsed_time / self.total_time) * 100.0
            # 1초마다 로그 출력 (제한)
            if int(elapsed_time) % 1 == 0 and int(elapsed_time * 10) % 10 == 0:
                self.get_logger().info(f'원형 주행 중... 진행률: {progress:.1f}%')
        else:
            # 한 바퀴 완료 후 정지
            twist_msg.linear.x = 0.0
            twist_msg.angular.z = 0.0
            
            self.get_logger().info('원형 주행 완료!', once=True)
        
        self.cmd_vel_publisher.publish(twist_msg)

def main(args=None):
    """Main 함수"""
    rclpy.init(args=args)
    
    try:
        node = MoveCircleController()
        rclpy.spin(node)
    except KeyboardInterrupt:
        print('\n사용자가 중단했습니다.')
    finally:
        if 'node' in locals():
            node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()