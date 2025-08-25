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
from std_msgs.msg import Bool
from std_msgs.msg import String

form_class = uic.loadUiType('/home/amap/robot_sw_ros2_ws/src/amr_basic_job_pkg/scripts/node_test_gui.ui')[0]


class WindowClass(QDialog, form_class):
	def __init__(self):
		super(WindowClass, self).__init__()
		self.setupUi(self)
		self.setWindowTitle("T-Robotics ROS2 Basic Job GUI")
		
		# 종료 플래그
		self.running = True

		rclpy.init(args=None)
		self.node = Node('Qt_control_node')

		# Publisher
		self.node_run_command_pub = self.node.create_publisher(Bool, '/command/run_command', 2)

		# Subscriber
		self.node.create_subscription(String, '/status/program', self.program_run_status_callback, 2)

		self.pushButton_command_start.clicked.connect(self.pushButton_command_start_clicked)
		self.pushButton_command_stop.clicked.connect(self.pushButton_command_stop_clicked)

		# ROS2 executor and threading
		self.executor = rclpy.executors.SingleThreadedExecutor()
		self.executor.add_node(self.node)
		
		# ROS2 스레드 시작
		self.ros_thread = threading.Thread(target=self.ros_spin, daemon=True)
		self.ros_thread.start()
		
		 

	#status를 subscriber callback 함수로 수신하는 함수

	def program_run_status_callback(self, msg):  
		print("receive")  #수신 확인 하도록 출력
		if msg.data == "RUN":
			print("Program is running")
			self.label_text.setText("Program is running")  #GUI 라벨로 표시함
		elif msg.data == "COMPLETE":    
			print("Mission is Completed")
			self.label_text.setText("Mission is Completed")  #GUI 라벨로 표시함
		else:
			print("Program is stopped")
			self.label_text.setText("Program is stopping")
			
			

	#프로그램 작동을 publish 함  bool 형태로 표시함
	def ros_spin(self):
		try:
			while self.running and rclpy.ok():
				self.executor.spin_once(timeout_sec=0.1)
		except Exception as e:
			self.node.get_logger().error(f'Error in ROS thread: {str(e)}')
		finally:
			self.node.get_logger().info('ROS thread is shutting down')
			
	def pushButton_command_start_clicked(self):
		msg = Bool()
		msg.data = True
		self.node_run_command_pub.publish(msg)

	def pushButton_command_stop_clicked(self):
		msg = Bool()
		msg.data = False
		self.node_run_command_pub.publish(msg)

	# subscriber 수신하기 위해서 thread 함수를 종료

	def closeEvent(self, event):
		self.running = False
		if self.ros_thread.is_alive():
			self.ros_thread.join(timeout=1.0)
		self.node.destroy_node()
		rclpy.shutdown()
		event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    myWindow = WindowClass()
    myWindow.show()
    sys.exit(app.exec_())
