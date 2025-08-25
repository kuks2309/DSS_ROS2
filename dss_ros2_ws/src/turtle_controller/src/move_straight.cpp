// turtle_controller/src/move_straight.cpp
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <turtlesim/msg/pose.hpp>
#include <memory>
#include <chrono>

using namespace std::chrono_literals;

class MoveStraightController : public rclcpp::Node
{
public:
    MoveStraightController() : Node("move_straight_controller")
    {
        // cmd_vel 토픽에 Twist 메시지 발행자 생성
        cmd_vel_publisher_ = this->create_publisher<geometry_msgs::msg::Twist>("/turtle1/cmd_vel", 10);
        
        // 거북이 위치 정보 구독자 생성
        pose_subscriber_ = this->create_subscription<turtlesim::msg::Pose>(
            "/turtle1/pose", 10,
            std::bind(&MoveStraightController::pose_callback, this, std::placeholders::_1));
        
        // 타이머 생성 (100ms 마다 실행)
        timer_ = this->create_wall_timer(
            100ms, std::bind(&MoveStraightController::control_callback, this));
        
        // 초기 설정
        target_distance_ = 3.0;  // 3미터 이동
        linear_speed_ = 1.0;     // 1m/s 속도
        start_x_ = 0.0;
        start_y_ = 0.0;
        distance_traveled_ = 0.0;
        is_moving_ = false;
        
        RCLCPP_INFO(this->get_logger(), "MoveStraight Controller 시작!");
    }

private:
    void pose_callback(const turtlesim::msg::Pose::SharedPtr msg)
    {
        current_pose_ = *msg;
        
        // 첫 번째 위치 정보를 시작점으로 설정
        if (!is_moving_) {
            start_x_ = current_pose_.x;
            start_y_ = current_pose_.y;
            is_moving_ = true;
            RCLCPP_INFO(this->get_logger(), "시작 위치: (%.2f, %.2f)", start_x_, start_y_);
        }
        
        // 이동 거리 계산
        distance_traveled_ = sqrt(pow(current_pose_.x - start_x_, 2) + 
                                pow(current_pose_.y - start_y_, 2));
    }
    
    void control_callback()
    {
        auto twist_msg = geometry_msgs::msg::Twist();
        
        if (distance_traveled_ < target_distance_) {
            // 목표 거리에 달성할 때까지 직진
            twist_msg.linear.x = linear_speed_;
            twist_msg.angular.z = 0.0;
            
            RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 1000,
                               "이동 중... 현재 거리: %.2fm", distance_traveled_);
        } else {
            // 목표 도달 시 정지
            twist_msg.linear.x = 0.0;
            twist_msg.angular.z = 0.0;
            
            RCLCPP_INFO_ONCE(this->get_logger(), "목표 도달!");
        }
        
        cmd_vel_publisher_->publish(twist_msg);
    }

    // 멤버 변수
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_publisher_;
    rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr pose_subscriber_;
    rclcpp::TimerBase::SharedPtr timer_;
    
    turtlesim::msg::Pose current_pose_;
    double target_distance_;
    double linear_speed_;
    double start_x_, start_y_;
    double distance_traveled_;
    bool is_moving_;
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<MoveStraightController>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}