#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Form implementation generated from reading ui file 'test.ui'
#
# Created by: PyQt5 UI code generator 5.10.1
#
# WARNING! All changes made in this file will be lost!

from __future__ import print_function
import math
import os, sys
import time
import rclpy
import threading

from PyQt5.QtCore import *
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import *
from PyQt5 import uic
from pyqtgraph import PlotWidget
from PyQt5.QtWidgets import QWidget, QTabWidget, QAction
from PyQt5.QtGui import *
from PyQt5.QtCore import QEvent
from PyQt5.QtCore import QTimer

import numpy as np
import math
import tf_transformations

from rclpy.node import Node
from std_msgs.msg import Float32
from std_msgs.msg import Float64
from std_msgs.msg import Float64MultiArray
from std_msgs.msg import String
from std_msgs.msg import Bool
from std_msgs.msg import Int8
from geometry_msgs.msg import TransformStamped
from geometry_msgs.msg import Pose2D
from scipy.spatial.transform import Rotation as R
from geometry_msgs.msg import PoseStamped  # Pose with ref frame and timestamp
from rclpy.duration import Duration  # Handles time for ROS 2

from action_msgs.msg import GoalStatusArray
from rclpy.callback_groups import ReentrantCallbackGroup


from action_msgs.msg import GoalStatus
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient

from nav_msgs.msg import Odometry


ui_file_path = os.path.join(os.path.dirname(__file__), 'amr_wsc_gui.ui')
form_class = uic.loadUiType(ui_file_path)[0]

class WindowClass(QDialog, form_class, Node):

	def __init__(self):
		super(QDialog, self).__init__()    
		Node.__init__(self, 'amr_wcs_gui')  # ROS2 Node 초기화 추가
		self.setupUi(self)
		self.setWindowTitle("AMR WCS GUI")	
		
		self.waypoint_id = -1
		self.X   = np.zeros(500)
		self.Y   = np.zeros(500)
		self.Yaw = np.zeros(500)
		
		# 현재 위치 저장 변수
		self.current_x = 0.0
		self.current_y = 0.0
		self.current_yaw = 0.0
					
		# Create callback group for subscribers
		self.callback_group = ReentrantCallbackGroup()
				
		# Create publisher for Nav2 goal pose
		self.goal_publisher = self.create_publisher(PoseStamped,'/goal_pose',10)
		
		# Create publisher for Target Yaw
		self.target_angle_publisher = self.create_publisher(Float32, '/target_heading_angle', 10)
		
		# Create publisher for Cmd_vel_mux 
		self.cmd_mux_select_publisher = self.create_publisher(Int8, '/cmd_vel/mux_selection', 10)
		
		# Create publisher for Cmd_vel_mux run  
		self.run_command_publisher = self.create_publisher(Bool, '/command/run_command', 10)
		
		 # Cancel publisher 추가
		self.cancel_publisher = self.create_publisher(
			PoseStamped,
			'/navigate_to_pose/_action/cancel_goal',
			10
		)
		
		# Create subscriber for Nav2 status
		self.status_subscriber = self.create_subscription(
			GoalStatusArray,
			'/navigate_to_pose/_action/status',
			self.status_callback,
			10,
			callback_group=self.callback_group
		)
		
		# Odometry subscriber 추가
		self.odom_subscriber = self.create_subscription(
			Odometry,
			'/odom',
			self.odom_callback,
			10,
			callback_group=self.callback_group
		)
		
		# Action client 추가
		self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
		self.goal_handle = None  # 현재 goal handle 저장
		self.server_connected = False
		
		# 현재의 goal handle을 저장할 변수 추가
		self.current_goal_handle = None
		
		# Navigation status
		self.nav_status = "Unknown"
		self.last_status = None
		self.label_Nav_Feedback_Result.setText("Status: Waiting for navigation command...")
		
		self.pushButton_Read_Waypoint.clicked.connect(self.pushButton_Read_Waypoint_Function)
		self.pushButton_Send_Goal_Pos.clicked.connect(self.pushButton_Send_Goal_Pos_Function)
		
		
		# 테이블 위젯 설정
		self.tableWidget_waypoints.setSelectionBehavior(QAbstractItemView.SelectRows)  # 행 단위 선택
		self.tableWidget_waypoints.setSelectionMode(QAbstractItemView.SingleSelection)  # 단일 행 선택만 가능
		self.tableWidget_waypoints.itemSelectionChanged.connect(self.on_row_selected)  # 선택 변경 시 호출될 함수 연결
			
		self.lineEdit_Start_Wp.setText( str(1) )		
				
		# 선택된 행 번호를 저장할 변수
		self.selected_row = -1
		
		# Toggle 상태를 저장할 변수 추가
		self.is_running = False
		
		# Pause 상태를 저장할 변수 추가
		self.is_paused = False
		
		# Start 버튼 초기 텍스트 설정
		self.pushButton_Start.setText("Start")
		
		# 버튼 클릭 시그널 연결
		self.pushButton_Start.clicked.connect(self.pushButton_Start_Function)		
		self.pushButton_Home.clicked.connect(self.pushButton_Home_Function)
		
		# Pause 버튼 초기 설정
		self.pushButton_Pause.setText("Pause")
		self.pushButton_Pause.clicked.connect(self.pushButton_Pause_Function)
		
		self.pushButton_Cancel.clicked.connect(self.pushButton_Cancel_Function)

		# Create timer for ROS2 spin
		self.timer = QTimer()
		self.timer.timeout.connect(self.timer_callback)
		self.timer.start(100)  # 100ms interval
		
		
		# 서버 연결 상태 확인을 위한 타이머 추가
		self.check_server_timer = QTimer()
		self.check_server_timer.timeout.connect(self.check_action_server)
		self.check_server_timer.start(1000)  # 1초마다 체크
		
		 # 서버 연결 상태 표시
		self.server_connected = False
		print("Waiting for Nav2 Action Server...")
		self.label_Nav2_Result.setText("Waiting for Nav2 Action Server...")
		
		
		# 위치 표시를 위한 타이머 추가
		self.position_timer = QTimer()
		self.position_timer.timeout.connect(self.update_position_display)
		self.position_timer.start(100)  # 100ms마다 업데이트
		
		# yaw control을 위한 타이머 추가
		self.yaw_control_active = False  # yaw 제어 상태를 추적하는 변수 추가
		self.yaw_check_timer = QTimer()  # yaw 체크를 위한 타이머 추가
		self.yaw_check_timer.timeout.connect(self.check_yaw_difference)
		self.yaw_check_timer.setInterval(100)  # 100ms 간격으로 체크
		
		# pub for cmd_mux_pub 0 - cmd_vel
		self.cmd_vel_mux_pub(0)
		self.cmd_vel_mux_pub(0)
		
	def cmd_mux_run_command_pub(self, run):
		msg = Bool()
		msg.data = run
		self.run_command_publisher.publish(msg)
        		
	def cmd_vel_mux_pub(self,select):		
		select_msg = Int8()
		select_msg.data = select
		self.cmd_mux_select_publisher.publish(select_msg)
	
	def target_yaw_pub(self,target_yaw_d):	
		target_yaw_msg = Float32();
		target_yaw_msg.data = target_yaw_d					
		self.target_angle_publisher.publish(target_yaw_msg)	
			
	def odom_callback(self, msg):
		"""Handle incoming odometry messages"""
		# 위치 정보 추출
		self.current_x = msg.pose.pose.position.x
		self.current_y = msg.pose.pose.position.y
		
		# 방향 정보 추출 (quaternion을 euler angles로 변환)
		orientation_q = msg.pose.pose.orientation
		q = [orientation_q.x, orientation_q.y, orientation_q.z, orientation_q.w]
		_, _, yaw = tf_transformations.euler_from_quaternion(q)
		self.current_yaw = yaw	
		
		
	def update_position_display(self):
		"""Update position display in GUI"""
		# lineEdit_Current_X, lineEdit_Current_Y, lineEdit_Current_Yaw에 현재 위치 표시
		
		self.label_Current_X.setText(f"Current X   :{self.current_x:.2f}")
		self.label_Current_Y.setText(f"Current Y   :{self.current_y:.2f}")
		self.label_Current_Yaw.setText(f"Current Yaw :{math.degrees(self.current_yaw):.2f}")	
		
		pass
			
	def check_action_server(self):
		"""서버 연결 상태를 주기적으로 확인"""
		if not self.server_connected:
			if self._action_client.wait_for_server(timeout_sec=0.1):
				print("Nav2 Action Server connected!")
				self.label_Nav2_Result.setText("Nav2 Action Server connected!")
				self.server_connected = True
				self.check_server_timer.stop()  # 연결되면 타이머 중지
			else:
				if not self.server_connected:  # 처음 연결 실패 시에만 메시지 출력
					print("Nav2 Action Server 접속 불가")
					self.label_Nav2_Result.setText("Nav2 Action Server 접속 불가")
					
	def send_goal_callback(self, future):
		goal_handle = future.result()
		if not goal_handle.accepted:
			print('Goal rejected')
			return
		print('Goal accepted')
		# goal handle 저장
		self.current_goal_handle = goal_handle
	
	def pushButton_Home_Function(self):
		
		x = 0.0
		y = 0.0
		yaw = 0.0
		goal_msg = self.create_pose_stamped_msg(x, y, yaw)
		self.goal_publisher.publish(goal_msg)
		
	def pushButton_Pause_Function(self):
		if not self.is_running or not self.is_navigating:
			return
			
		self.is_paused = not self.is_paused  # Toggle pause 상태
		
		if self.is_paused and self.current_goal_handle:
			try:
				# Pause current navigation by canceling current goal
				cancel_future = self.current_goal_handle.cancel_goal_async()
				self.pushButton_Pause.setText("Resume")
				self.pushButton_Pause.setStyleSheet("background-color: yellow;")
				print("Navigation paused")
				self.label_Nav_Feedback_Result.setText("Navigation paused")
				
			except Exception as e:
				print(f"Pause failed: {str(e)}")
				self.is_paused = False  # Reset pause state if failed
				
		else:
			# Resume navigation by sending the current waypoint again
			self.pushButton_Pause.setText("Pause")
			self.pushButton_Pause.setStyleSheet("")
			print("Navigation resumed")
			self.label_Nav_Feedback_Result.setText("Navigation resumed")
			
			# 일시정지 해제 시 현재 waypoint에서 다시 시작
			if self.is_running and self.is_navigating:
				try:
					x = self.X[self.current_wp]
					y = self.Y[self.current_wp]
					yaw = self.Yaw[self.current_wp]
					
					# Create goal message
					goal_msg = NavigateToPose.Goal()
					goal_msg.pose = self.create_pose_stamped_msg(x, y, yaw)
					
					# Send goal and store future
					send_goal_future = self._action_client.send_goal_async(
						goal_msg,
						feedback_callback=self.feedback_callback
					)
					send_goal_future.add_done_callback(self.send_goal_callback)
					
					print(f"Resuming navigation to waypoint {self.current_wp + 1}")
					
				except Exception as e:
					print(f"Resume failed: {str(e)}")
					self.label_Nav_Feedback_Result.setText("Resume failed")
			
			
	def pushButton_Cancel_Function(self):
		if hasattr(self, 'current_goal_handle') and self.current_goal_handle and self.is_navigating and self.server_connected:
			try:
				# Cancel current goal
				if self.current_goal_handle:
					cancel_future = self.current_goal_handle.cancel_goal_async()
					print("Canceling navigation...")
				
				# Reset navigation states
				self.is_running = False
				self.is_navigating = False
				self.is_paused = False
				self.current_goal_handle = None  # goal handle 초기화
				
				# Reset button states
				self.pushButton_Start.setText("Start")
				self.pushButton_Start.setStyleSheet("")
				self.pushButton_Pause.setText("Pause")
				self.pushButton_Pause.setStyleSheet("")
				
				print("Navigation cancelled")
				self.label_Nav_Feedback_Result.setText("Navigation cancelled")
				
			except Exception as e:
				print(f"Cancel failed: {str(e)}")
				self.label_Nav_Feedback_Result.setText("Cancel failed")
		else:
			print("No active navigation to cancel")
			self.label_Nav_Feedback_Result.setText("No active navigation to cancel")
			
	def pushButton_Start_Function(self):
		self.is_running = not self.is_running  # Toggle 상태 변경
		
		if self.is_running:
			self.pushButton_Start.setText("Stop")
			# Navigation 시작
			print("Started")
			self.start_sequential_navigation()
		else:
			self.pushButton_Start.setText("Start")
			# Navigation 중지
			print("Stopped")
			self.stop_sequential_navigation()
			
		# 버튼 스타일 변경 (선택사항)
		if self.is_running:
			self.pushButton_Start.setStyleSheet("background-color: red;")
		else:
			self.pushButton_Start.setStyleSheet("")  # 기본 스타일로 복귀
			
	def start_sequential_navigation(self):
		try:
			# 시작 waypoint 설정
			self.current_wp = int(self.lineEdit_Start_Wp.text()) - 1  # 0-based index로 변환
			self.finish_wp  = int(self.lineEdit_Finish_Wp.text()) - 1
			
			if self.current_wp >= 0 and self.current_wp <= self.finish_wp:
				self.is_navigating = True
				self.send_next_waypoint()
			else:
				print("Invalid waypoint range")
				self.is_running = False
				self.pushButton_Start.setText("Start")
				self.pushButton_Start.setStyleSheet("")
		except ValueError:
			print("Invalid waypoint numbers")
			self.is_running = False
			self.pushButton_Start.setText("Start")
			self.pushButton_Start.setStyleSheet("")

	def stop_sequential_navigation(self):
		self.is_navigating = False
		print("Navigation stopped")

	def send_next_waypoint(self):
		if not self.is_running or not self.is_navigating or self.is_paused:
			return
				
		if not self.server_connected:
			print("Nav2 Action Server 접속 불가")
			self.label_Nav_Feedback_Result.setText("Nav2 Action Server 접속 불가")
			self.stop_sequential_navigation()
			return
				
		if self.current_wp <= self.finish_wp:
			try:
				x = self.X[self.current_wp]
				y = self.Y[self.current_wp]
				yaw = self.Yaw[self.current_wp]
				
				# Create goal message
				goal_msg = NavigateToPose.Goal()
				goal_msg.pose = self.create_pose_stamped_msg(x, y, yaw)
				
				# Send goal and store future
				send_goal_future = self._action_client.send_goal_async(
					goal_msg,
					feedback_callback=self.feedback_callback
				)
				send_goal_future.add_done_callback(self.send_goal_callback)
				
				print(f"[WAYPOINT] ID:{self.current_wp + 1} - Position(X:{x:.2f}, Y:{y:.2f}, Yaw:{yaw:.2f})")
			except Exception as e:
				print(f"Failed to send goal: {str(e)}")
				self.label_Nav_Feedback_Result.setText("Failed to send goal")
				
		else:
			print("Navigation sequence completed")
			self.is_running = False
			self.is_navigating = False
			self.pushButton_Start.setText("Start")
			self.pushButton_Start.setStyleSheet("")	
	def feedback_callback(self, feedback_msg):
		feedback = feedback_msg.feedback
		# 필요한 경우 피드백 처리
		pass
		
	def status_callback(self, msg):
		"""Handle incoming navigation status messages"""
		print("status_callback")
		if not msg.status_list:
			return
			
		status = msg.status_list[-1].status  # Get the latest status
		print("status : ", status)
		
		if status != self.last_status:
			self.last_status = status
			
			# Update status text based on status code
			status_dict = {
				1: "ACCEPTED",
				2: "EXECUTING",
				3: "CANCELING",
				4: "SUCCEEDED",
				5: "CANCELED",
				6: "ABORTED"
			}
			
			self.nav_status = status_dict.get(status, "UNKNOWN")
			print(f"Navigation Status: {self.nav_status}")	
			self.label_Nav_Feedback_Result.setText(f"{self.nav_status}")
			
		# Navigation이 완료되면 다음 waypoint로 이동 (pause 상태가 아닐 때만)
		if self.is_running and self.is_navigating and not self.is_paused:
			if status == 4:  # SUCCEEDED
				print("Waypoint reached, moving to next waypoint")
				
				current_yaw_deg = math.degrees(self.current_yaw)
				target_yaw_deg = self.Yaw[self.current_wp]
				
				if abs(current_yaw_deg - target_yaw_deg ) > 2.0:  # 5도 이상 차이나면
					print("Yaw Control Activated")
					self.yaw_control_active = True
					self.yaw_check_timer.start()  # yaw 체크 타이머 시작		
					
					print(f"Target yaw: {target_yaw_deg}")
					
					
				else:
					# 차이가 작으면 바로 다음 waypoint로
					time.sleep(2)
					self.current_wp += 1
					self.send_next_waypoint()

			elif status == 5 or status == 6:  # CANCELED or ABORTED
				print("Navigation failed or canceled")
				self.is_running = False
				self.is_navigating = False
				self.is_paused = False  # Reset pause state
				self.pushButton_Start.setText("Start")
				self.pushButton_Start.setStyleSheet("")
				self.pushButton_Pause.setText("Pause")
				self.pushButton_Pause.setStyleSheet("")


	def check_yaw_difference(self):
		"""주기적으로 yaw 각도 차이를 확인"""
		if self.yaw_control_active:
			current_yaw_deg = math.degrees(self.current_yaw)
			target_yaw_deg  = self.Yaw[self.current_wp]
			yaw_diff = abs(current_yaw_deg - target_yaw_deg )
			print("current wp :", self.current_wp,self.Yaw[self.current_wp]  )
			print(f"Current Yaw: {current_yaw_deg:.2f}, Target Yaw: {target_yaw_deg :.2f}, Difference: {yaw_diff:.2f}")
			
			if yaw_diff > 2.0:
				print("Yaw Control Activated")
				self.yaw_control_active = True
				self.yaw_check_timer.start()  # yaw 체크 타이머 시작
				
				# Yaw 제어 명령을 여기에 추가
				self.cmd_mux_run_command_pub(True)
				self.cmd_vel_mux_pub(1)       # cmd_vel_mux for yaw control
				self.target_yaw_pub(target_yaw_deg)
				
			else:
				print("Yaw aligned, moving to next waypoint")
				self.yaw_control_active = False
				self.yaw_check_timer.stop()
				self.cmd_mux_run_command_pub(False)
				self.cmd_vel_mux_pub(0)       # cmd_vel_mux for yaw control
				
				time.sleep(2)
				self.current_wp += 1
				self.send_next_waypoint()
				
				
	def timer_callback(self):
		rclpy.spin_once(self, timeout_sec=0)
	
	def on_row_selected(self):
		selected_items = self.tableWidget_waypoints.selectedItems()
		if selected_items:
			self.selected_row = selected_items[0].row()
			self.waypoint_id = self.selected_row
			print(f"Selected row: {self.selected_row}")
		
	def pushButton_Send_Goal_Pos_Function(self):
		if not self.server_connected:
			print("Nav2 Action Server 접속 불가")
			self.label_Nav_Feedback_Result.setText("Nav2 Action Server 접속 불가")
			return
			
		if self.waypoint_id >= 0:
			x = self.X[self.waypoint_id]
			y = self.Y[self.waypoint_id]
			yaw = self.Yaw[self.waypoint_id]
			
			# Create and publish goal pose
			goal_msg = self.create_pose_stamped_msg(x, y, yaw)
			self.goal_publisher.publish(goal_msg)
			
			print(f"[WAYPOINT] ID:{self.waypoint_id} - Position(X:{x:.2f}, Y:{y:.2f}, Yaw:{yaw:.2f})")
			print("Goal pose published to Nav2")	 	
		
	def pushButton_Read_Waypoint_Function(self):
		print("push button")    
		fname = QFileDialog.getOpenFileName(self, 'Open file', './')
		print(fname[0])
		self.waypoint_file_open(fname[0])
			
	def waypoint_file_open(self, file_name):
		if file_name:
			print(file_name)
			f = open(file_name, 'r')			
			read_lines = f.readlines()
			no_line = len(read_lines)
			read_lines = list(map(lambda s: s.strip(), read_lines))
			self.tableWidget_waypoints.setRowCount(no_line)  # tableWidget으로 수정
			self.lineEdit_Finish_Wp.setText( str(no_line) )
			
			for i in range(no_line):
				Data = read_lines[i].split()
				self.X[i]   = float(Data[0])
				self.Y[i]   = float(Data[1])
				self.Yaw[i] = float(Data[2])
				
				for j in range(4):
					item = QTableWidgetItem(Data[j])
					item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
					self.tableWidget_waypoints.setItem(i, j, item)
					self.tableWidget_waypoints.resizeColumnToContents(j)
				
				
			f.close()  # 파일 닫기 추가
	
	def create_pose_stamped_msg(self, x, y, yaw):
		msg = PoseStamped()
		msg.header.stamp = self.get_clock().now().to_msg()
		msg.header.frame_id = 'map'
		
		# Set position
		msg.pose.position.x = x
		msg.pose.position.y = y
		msg.pose.position.z = 0.0
		
		# Convert yaw to quaternion
		q = tf_transformations.quaternion_from_euler(0, 0, yaw)
		msg.pose.orientation.x = q[0]
		msg.pose.orientation.y = q[1]
		msg.pose.orientation.z = q[2]
		msg.pose.orientation.w = q[3]
		
		return msg
    	
		
		
def main():
    rclpy.init()
    
    app = QApplication(sys.argv)
    myWindow = WindowClass()
    myWindow.show()
    
    exit_code = app.exec_()
    
    rclpy.shutdown()
    sys.exit(exit_code)

if __name__ == '__main__':
    main()
