#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String, Float32
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Imu
from tf_transformations import euler_from_quaternion
import math

def rad2deg(x):
    return x * 180.0 / math.pi

def deg2rad(x):
    return x / 180.0 * math.pi

class PIDController:
    def __init__(self, Kp, Ki, Kd):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.prev_error = 0
        self.integral = 0

    def calculate(self, setpoint, process_variable):
        error = setpoint - process_variable
        self.integral += error
        derivative = (error - self.prev_error)
        self.prev_error = error
        return self.Kp * error + self.Ki * self.integral + self.Kd * derivative

class RobotYawControl(Node):
    def __init__(self):
        super().__init__('Pi_Robot_Yaw_Control')
        self.pid_controller = PIDController(0.1, 0.01, 0.05)
        self.count = 0
        self.current_yaw = 0.0
        self.target_yaw = 0.0
        self.run_flag = False

        # Timer
        self.timer = self.create_timer(0.1, self.timer_callback)

        # Publishers
        self.pub_program_status = self.create_publisher(String, '/status/program', 10)
        self.pub_cmd_vel = self.create_publisher(Twist, '/cmd_vel', 10)

        # Subscribers
        self.sub_receive_control_command = self.create_subscription(
            Bool,
            '/command/run_command',
            self.receive_control_command_callback,
            10)
        self.sub_imu = self.create_subscription(
            Imu,
            '/imu',
            self.imu_callback,
            10)
        self.sub_target_angle = self.create_subscription(
            Float32,
            '/target_heading_angle',
            self.target_heading_angle_callback,
            10)

    def timer_callback(self):
        status_msg = String()

        if self.run_flag:
            self.get_logger().info("node is running")
            status_msg.data = "RUN"

            control_output = self.pid_controller.calculate(self.target_yaw, self.current_yaw)
            self.get_logger().info(f"Target Yaw: {self.target_yaw:.2f}, Current Yaw: {self.current_yaw:.2f}, Control Output: {control_output:.2f}")

            cmd_vel = Twist()
            cmd_vel.angular.z = control_output
            self.pub_cmd_vel.publish(cmd_vel)

            if abs(self.target_yaw - self.current_yaw) < 1.0:
                status_msg.data = "COMPLETE"
        else:
            self.get_logger().info("node is stop")
            status_msg.data = "STOP"

        self.pub_program_status.publish(status_msg)

    def receive_control_command_callback(self, msg):
        self.run_flag = msg.data
        self.get_logger().info(f"command {msg.data}")

    def imu_callback(self, msg):
        orientation_q = msg.orientation
        orientation_list = [orientation_q.x, orientation_q.y, orientation_q.z, orientation_q.w]
        (roll, pitch, yaw) = euler_from_quaternion(orientation_list)
        self.current_yaw = rad2deg(yaw)

    def target_heading_angle_callback(self, msg):
        self.target_yaw = msg.data
        self.get_logger().info(f"Target Heading Angle: {self.target_yaw:.2f} degrees")

def main(args=None):
    rclpy.init(args=args)
    robot_yaw_control = RobotYawControl()
    rclpy.spin(robot_yaw_control)
    robot_yaw_control.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
