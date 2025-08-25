#! /usr/bin/env python3
# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'test.ui'
#
# Created by: PyQt5 UI code generator 5.10.1
#
# WARNING! All changes made in this file will be lost!

from __future__ import print_function
import sys
import threading
from PyQt5.QtWidgets import QDialog, QApplication
from PyQt5 import uic
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int8
from std_msgs.msg import Float32
from std_msgs.msg import Bool
from std_msgs.msg import String

form_class = uic.loadUiType('/home/amap/robot_sw_ros2_ws/src/robot_cmd_vel_mux_control/scripts/cmd_vel_mux_gui.ui')[0]

class YawControlNode(Node):
    def __init__(self):
        super().__init__('yaw_control_gui')
        self.run_command_publisher = self.create_publisher(Bool, '/command/run_command', 10)
        self.target_angle_publisher = self.create_publisher(Float32, '/target_heading_angle', 10)
        self.status_subscription = self.create_subscription(
            String,
            '/status/program',
            self.status_callback,
            10)
        self.yaw_angle_subscription = self.create_subscription(
            Float32,
            '/imu_yaw_degree',
            self.yaw_angle_callback,
            10)

    def publish_run_command(self, run):
        msg = Bool()
        msg.data = run
        self.run_command_publisher.publish(msg)
        self.get_logger().info(f'Published run command: {run}')

    def publish_target_angle(self, angle):
        msg = Float32()
        msg.data = angle
        self.target_angle_publisher.publish(msg)
        self.get_logger().info(f'Published target angle: {angle}')

    def status_callback(self, msg):
        self.get_logger().info(f'Received status: {msg.data}')
        # You can update GUI elements here based on the status

    def yaw_angle_callback(self, msg):
        self.get_logger().info(f'Received current yaw angle: {msg.data}')
        # You can update GUI elements here to show the current yaw angle
        
class CmdVelMuxNode(Node):
    def __init__(self):
        super().__init__('cmd_vel_mux_control_gui')
        self.publisher = self.create_publisher(Int8, '/cmd_vel/mux_selection', 10)

    def publish_mux_selection(self, selection):

        msg = Int8()
        msg.data = selection
        self.publisher.publish(msg)
        self.get_logger().info(f'Published: {selection}')

class WindowClass(QDialog, form_class):
    def __init__(self, cmd_vel_mux_node, yaw_control_node):
        super(WindowClass, self).__init__()
        self.setupUi(self)
        self.setWindowTitle("ROS2 cmd_vel_mux_control GUI")
        self.cmd_vel_mux_node = cmd_vel_mux_node
        self.yaw_control_node = yaw_control_node
        
        self.radioButton_select1.clicked.connect(self.radioButton_select1_Function)
        self.radioButton_select2.clicked.connect(self.radioButton_select2_Function)
        
        self.radioButton_yaw_control_enable.clicked.connect(self.radioButton_yaw_control_enable_Function)
        self.pushButton_traget_yaw.clicked.connect(self.pushButton_traget_yaw_Function)
        
        # Set radioButton_select1 as checked by default
        self.radioButton_select1.setChecked(True)
        self.radioButton_select1_Function()  # Call the function to print the initial selection
        
    def pushButton_traget_yaw_Function(self):
        target_yaw_text = self.lineEdit_target_yaw.text()
        try:
            target_yaw = float(target_yaw_text)
            print(f"Target yaw: {target_yaw}")
            self.yaw_control_node.publish_target_angle(target_yaw)
        except ValueError:
            print("Invalid input. Please enter a valid number for target yaw.")
		
    def radioButton_select1_Function(self):
        print("Rqt_robot_steering is selected")
        self.cmd_vel_mux_node.publish_mux_selection(0)    # 0 for Rqt_robot_steering
        self.yaw_control_node.publish_run_command(False)  # Disable yaw control
    
    def radioButton_select2_Function(self):
        print("Robot Yaw Control is selected")
        self.cmd_vel_mux_node.publish_mux_selection(1)   # 1 for Robot Yaw Control
        self.yaw_control_node.publish_run_command(True)  # Enable yaw control
        
    def radioButton_yaw_control_enable_Function(self):
        is_enabled = self.radioButton_yaw_control_enable.isChecked()
        if is_enabled:
            print("Yaw control is enabled")
        else:
            print("Yaw control is disabled")
        self.yaw_control_node.publish_run_command(is_enabled)

def main(args=None):
    rclpy.init(args=args)
    
    try:
        cmd_vel_mux_node = CmdVelMuxNode()
        yaw_control_node = YawControlNode()
        
        app = QApplication(sys.argv)
        myWindow = WindowClass(cmd_vel_mux_node, yaw_control_node)
        myWindow.show()
        
        def run_ros_spin():
            rclpy.spin(cmd_vel_mux_node)
            rclpy.spin(yaw_control_node)
        
        ros_thread = threading.Thread(target=run_ros_spin, daemon=True)
        ros_thread.start()
        
        sys.exit(app.exec_())
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
