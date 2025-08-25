#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/string.hpp"
#include "std_msgs/msg/int8.hpp"
#include "std_msgs/msg/float32.hpp"
#include "geometry_msgs/msg/twist.hpp"  // 속도 명령을 위한 헤더 추가
#include "sensor_msgs/msg/imu.hpp"      // IMU 메시지를 위한 헤더 추가
#include <tf2/LinearMath/Quaternion.h>  // 쿼터니언 변환을 위한 헤더
#include <tf2/LinearMath/Matrix3x3.h>   // 행렬 연산을 위한 헤더


#include <chrono>
#include <functional>
#include <memory>
#include <string>
#include <thread>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/poll.h>
#include <termios.h>
#include <fcntl.h>
#include <errno.h>

#define RAD2DEG(x) ((x)*180./M_PI)
#define DEG2RAD(x) ((x)/180.*M_PI)


using namespace std::chrono_literals;

// PID 컨트롤러 클래스 추가
class PIDController {
public:
    PIDController(double Kp, double Ki, double Kd) : Kp(Kp), Ki(Ki), Kd(Kd), prev_error(0), integral(0) {}

    double calculate(double setpoint, double process_variable) 
    {
        double error = setpoint - process_variable;
        integral += error;
        double derivative = (error - prev_error);
        prev_error = error;
        
        double output = Kp * error + Ki * integral + Kd * derivative;
        
        output = (output >  1.0) ? 1.0 : output;
        output = (output < -1.0) ? -1.0 : output;
        
        return output;
    }

private:
    double Kp, Ki, Kd;
    double prev_error, integral;
};

class Robot_Yaw_Control : public rclcpp::Node {
public:

	
    Robot_Yaw_Control() : Node("Robot_Yaw_Control"), pid_controller(0.04, 0.00, 0.1),count_(0),current_yaw(0.0), target_yaw(0.0) {
        
        // Timer
        timer_1 = this->create_wall_timer(10ms, std::bind(&Robot_Yaw_Control::timerCallback, this));
        
        // Publisher
        pub_progam_status = this->create_publisher<std_msgs::msg::String>("/status/program", 10);
		pub_cmd_vel       = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel/yaw_control", 10);  // 속도 명령 발행자 추가
		pub_imu_yaw_angle = this->create_publisher<std_msgs::msg::Float32>("/imu_yaw_degree", 10);  // 속도 명령 발행자 추가
        

        // Subscriber
        sub_receive_control_command = this->create_subscription<std_msgs::msg::Bool>(
            "/command/run_command", 10,std::bind(&Robot_Yaw_Control::receive_control_command_Callback, this, std::placeholders::_1)
        );
        
        // IMU Subscriber 추가
        sub_imu = this->create_subscription<sensor_msgs::msg::Imu>(
            "/imu", 10, std::bind(&Robot_Yaw_Control::imuCallback, this, std::placeholders::_1)
        );
        // target_heading_angle Subscriber 추가
        sub_target_angle = this->create_subscription<std_msgs::msg::Float32>(
        "/target_heading_angle", 10, std::bind(&Robot_Yaw_Control::target_heading_anlge_Callback, this,std::placeholders::_1)
        );
        
    }

    ~Robot_Yaw_Control() {
        // Close the UART port
        if (thread_uart_receive.joinable()) 
        {
            thread_uart_receive.join();
        }
    }
    
    static bool get_run_flag() 
    { 
		return run_flag; 
	}
    static void set_run_flag(bool flag) 
    { 
		run_flag = flag; 
	}

private:
       
    PIDController pid_controller;
    size_t count_ ;
    double current_yaw  = 0.0;
    double target_yaw   = 0.0;
	static bool run_flag;
    // ros 실행 루틴을 실행하는 함수 
    void timerCallback() 
    {
        std_msgs::msg::String status_msg;
      
        if(get_run_flag()) 
        {
            printf("node is running: \n"); 
            status_msg.data = "RUN";
            
            // PID 제어 실행            
            double control_output = pid_controller.calculate(target_yaw, current_yaw);
            RCLCPP_INFO(this->get_logger(), "Target Yaw: %.2f, Current Yaw: %.2f, Control Output: %.2f",target_yaw, current_yaw, control_output);
            
            // 속도 명령 생성 및 발행
            geometry_msgs::msg::Twist cmd_vel;
            cmd_vel.angular.z = control_output;  // 요 속도 설정
            pub_cmd_vel->publish(cmd_vel);
			
			std_msgs::msg::Float32 yaw_angle;
			yaw_angle.data = current_yaw;
			pub_imu_yaw_angle->publish(yaw_angle);
			
            if(std::abs(target_yaw - current_yaw) < 1.0) 
            {  // 1도 이내로 접근하면 완료로 간주
                status_msg.data = "COMPLETE";
            }
        } 
        else 
        {
            printf("node is stop: \n");
            status_msg.data = "STOP";
        }
        pub_progam_status->publish(status_msg);  
    }
    
    // 프로그램을 구동하기 위해 명령어를 bool 형태로 받기 위한 코드
    void receive_control_command_Callback(const std_msgs::msg::Bool::SharedPtr msg) 
    {
        set_run_flag(msg->data);
        
        //RCLCPP_INFO(this->get_logger(), "command %d", msg->data);
    }
    // IMU 콜백 함수 추가
    void imuCallback(const sensor_msgs::msg::Imu::SharedPtr msg) 
    {
        tf2::Quaternion q(
            msg->orientation.x,
            msg->orientation.y,
            msg->orientation.z,
            msg->orientation.w);

        tf2::Matrix3x3 m(q);
        double roll, pitch, yaw;
        m.getRPY(roll, pitch, yaw);

        current_yaw = RAD2DEG(yaw);  // 라디안을 도로 변환

        //RCLCPP_INFO(this->get_logger(), "Current Yaw: %.2f degrees", current_yaw);
    }
    
    // target_heading_angle 콜백 함수 추가
    void target_heading_anlge_Callback(const std_msgs::msg::Float32::SharedPtr msg) 
    {
		target_yaw = msg->data;
		RCLCPP_INFO(this->get_logger(), "Target Heading Angle: %.2f degrees", target_yaw);
	}
    
    rclcpp::TimerBase::SharedPtr timer_1;
    std::thread thread_uart_receive;

    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_progam_status;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr pub_cmd_vel; 
    rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr pub_imu_yaw_angle;   
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr sub_receive_control_command;
    rclcpp::Subscription<sensor_msgs::msg::Imu>::SharedPtr sub_imu;  // IMU Subscriber 추가
    rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr sub_target_angle;
    
    
};

bool Robot_Yaw_Control::run_flag = false;

int main(int argc, char **argv) 
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<Robot_Yaw_Control>());
    rclcpp::shutdown();

    return 0;
}
