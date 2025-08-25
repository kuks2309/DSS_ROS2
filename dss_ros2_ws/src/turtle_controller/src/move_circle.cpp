// turtle_controller/src/move_circle.cpp
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <turtlesim/msg/pose.hpp>
#include <memory>
#include <chrono>

using namespace std::chrono_literals;

class MoveCircleController : public rclcpp::Node
{
public:
    MoveCircleController() : Node("move_circle_controller")
    {
        // cmd_vel 토픽에 Twist 메시지 발행자 생성
        cmd_vel_publisher_ = this->create_publisher<geometry_msgs::msg::Twist>("/turtle1/cmd_vel", 10);
        
        // 거북이 위치 정보 구독자 생성
        pose_subscriber_ = this->create_subscription<turtlesim::msg::Pose>(
            "/turtle1/pose", 10,
            std::bind(&MoveCircleController::pose_callback, this, std::placeholders::_1));
        
        // 타이머 생성 (100ms 마다 실행)
        timer_ = this->create_wall_timer(
            100ms, std::bind(&MoveCircleController::control_callback, this));
        
        // 초기 설정
        linear_speed_ = 2.0;     // 2m/s 선형 속도
        angular_speed_ = 1.0;    // 1rad/s 각속도 (반지름 2m 원)
        total_time_ = 2 * M_PI / angular_speed_;  // 한 바퀴 도는 시간
        start_time_ = this->get_clock()->now();
        
        RCLCPP_INFO(this->get_logger(), "MoveCircle Controller 시작! 원형 주행을 시작합니다.");
        RCLCPP_INFO(this->get_logger(), "예상 소요 시간: %.1f초", total_time_);
    }

private:
    void pose_callback(const turtlesim::msg::Pose::SharedPtr msg)
    {
        current_pose_ = *msg;
    }
    
    void control_callback()
    {
        auto twist_msg = geometry_msgs::msg::Twist();
        auto current_time = this->get_clock()->now();
        double elapsed_time = (current_time - start_time_).seconds();
        
        if (elapsed_time < total_time_) {
            // 원형 주행
            twist_msg.linear.x = linear_speed_;
            twist_msg.angular.z = angular_speed_;
            
            double progress = (elapsed_time / total_time_) * 100.0;
            RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 1000,
                               "원형 주행 중... 진행률: %.1f%%", progress);
        } else {
            // 한 바퀴 완료 후 정지
            twist_msg.linear.x = 0.0;
            twist_msg.angular.z = 0.0;
            
            RCLCPP_INFO_ONCE(this->get_logger(), "원형 주행 완료!");
        }
        
        cmd_vel_publisher_->publish(twist_msg);
    }

    // 멤버 변수
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_publisher_;
    rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr pose_subscriber_;
    rclcpp::TimerBase::SharedPtr timer_;
    
    turtlesim::msg::Pose current_pose_;
    double linear_speed_;
    double angular_speed_;
    double total_time_;
    rclcpp::Time start_time_;
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<MoveCircleController>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}