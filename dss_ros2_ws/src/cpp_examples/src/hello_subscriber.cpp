#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class HelloSubscriber : public rclcpp::Node
{
public:
  HelloSubscriber() : Node("hello_subscriber")
  {
    // Subscriber 생성
    subscription_ = this->create_subscription<std_msgs::msg::String>(
      "hello_topic", 10,
      std::bind(&HelloSubscriber::topic_callback, this, std::placeholders::_1));
      
    RCLCPP_INFO(this->get_logger(), "Hello Subscriber 노드가 시작되었습니다.");
  }

private:
  void topic_callback(const std_msgs::msg::String::SharedPtr msg)
  {
    RCLCPP_INFO(this->get_logger(), "Received: '%s'", msg->data.c_str());
  }
  
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<HelloSubscriber>());
  rclcpp::shutdown();
  return 0;
}