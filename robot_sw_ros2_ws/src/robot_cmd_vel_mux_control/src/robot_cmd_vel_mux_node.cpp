#include <chrono>
#include <functional>
#include <memory>
#include <string>
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
#include "std_msgs/msg/int8.hpp"
#include "geometry_msgs/msg/twist.hpp"

          
using namespace std::chrono_literals;

class Cmd_Vel_Mux : public rclcpp::Node
{
public: 
	  Cmd_Vel_Mux() : Node("robot_cmd_vel_mux"), count_(0)
	  {
		    // publisher
			pub_cmd_vel_out = this->create_publisher<geometry_msgs::msg::Twist>("cmd_vel_br", 10);
			timer_ = this->create_wall_timer(10ms, std::bind(&Cmd_Vel_Mux::timerCallback, this));
			
			// subscriber			
			sub_cmd_vel_selection   = this->create_subscription<std_msgs::msg::Int8>("/cmd_vel/mux_selection",10,std::bind(&Cmd_Vel_Mux::sub_cmd_vel_selection_Callback, this, std::placeholders::_1));
			sub_cmd_vel_in1         = this->create_subscription<geometry_msgs::msg::Twist>("/cmd_vel",10,std::bind(&Cmd_Vel_Mux::sub_cmd_vel_in1_Callback, this, std::placeholders::_1));
			sub_cmd_vel_in2         = this->create_subscription<geometry_msgs::msg::Twist>("/cmd_vel/yaw_control",10,std::bind(&Cmd_Vel_Mux::sub_cmd_vel_in2_Callback, this, std::placeholders::_1));
	  }
	 
private:
	int test_int               = 0;  
	int cmd_vel_selection      = 0;
	geometry_msgs::msg::Twist cmd_vel_out_msg;
	geometry_msgs::msg::Twist cmd_vel_in_msg[5];

	void timerCallback()
	{
		cmd_vel_out_msg.linear.x  = 0;
		cmd_vel_out_msg.angular.x = 0;

		switch(cmd_vel_selection)
		{
		  case 0:
				  cmd_vel_out_msg = cmd_vel_in_msg[0];
				  pub_cmd_vel_out->publish(cmd_vel_out_msg); 
				  break;  

		  case 1:
				  cmd_vel_out_msg = cmd_vel_in_msg[1];
				  pub_cmd_vel_out->publish(cmd_vel_out_msg); 
				  break;  
		}

		RCLCPP_INFO(this->get_logger(), "cmd_vel_out: linear=%.2lf, angular=%.2lf",cmd_vel_out_msg.linear.x, cmd_vel_out_msg.angular.z);
		RCLCPP_INFO(this->get_logger(), "Receive: %d", cmd_vel_selection);
		count_++;
	}
  


	void sub_cmd_vel_selection_Callback(const std_msgs::msg::Int8::SharedPtr msg)
	{
		RCLCPP_INFO(this->get_logger(), "cmd_vel selection: %d", msg->data);
		cmd_vel_selection = msg->data;
	}


	void sub_cmd_vel_in1_Callback(const geometry_msgs::msg::Twist::SharedPtr msg)
	{
	    //RCLCPP_INFO(this->get_logger(), "cmd_vel selection: %d", msg->data);
		cmd_vel_in_msg[0] = *msg;
	}

	void sub_cmd_vel_in2_Callback(const geometry_msgs::msg::Twist::SharedPtr msg)
	{
		//RCLCPP_INFO(this->get_logger(), "cmd_vel selection: %d", msg->data);
		cmd_vel_in_msg[1] = *msg;
	}   

	rclcpp::TimerBase::SharedPtr timer_;
	rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;


	rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr pub_cmd_vel_out;

	//////////////////////////// subscriber ////////////////////////////

	
	rclcpp::Subscription<std_msgs::msg::Int8>::SharedPtr sub_cmd_vel_selection;

	rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr sub_cmd_vel_in1;
	rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr sub_cmd_vel_in2;


	size_t count_;
};

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Cmd_Vel_Mux>());
  rclcpp::shutdown();

  return 0;
}
