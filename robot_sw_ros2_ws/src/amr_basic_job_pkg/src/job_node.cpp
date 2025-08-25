#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/string.hpp"
#include "std_msgs/msg/int8.hpp"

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

#define BAUDRATE B9600
#define SERIAL_DEVICE "/dev/ttyUSB0"

static int uart_fd = -1;
static bool run_flag = false;
using namespace std::chrono_literals;

class Robot_Control : public rclcpp::Node {
public:
    Robot_Control() : Node("Robot_Control"), count_(0) {
        
        /* 
        //통신 루틴으로 향후 사용을 위해서 준비해 둠
        uart_fd = init_serial_port();
        if (uart_fd == -1) {
            RCLCPP_ERROR(this->get_logger(), "Failed to open UART port");
            rclcpp::shutdown();
            return;
        } 
        else 
        {
            RCLCPP_INFO(this->get_logger(), "UART port is successfully opened");
        }
        */

        // Timer
        timer_1 = this->create_wall_timer(100ms, std::bind(&Robot_Control::timerCallback, this));

        // Thread
        thread_uart_receive = std::thread(&Robot_Control::readserial_thread, this);

        // Publisher
        pub_progam_status = this->create_publisher<std_msgs::msg::String>("/status/program", 10);

        // Subscriber
        sub_receive_control_command = this->create_subscription<std_msgs::msg::Bool>(
            "/command/run_command", 10,std::bind(&Robot_Control::receive_control_command_Callback, this, std::placeholders::_1)
        );
    }

    ~Robot_Control() {
        // Close the UART port
        if (uart_fd != -1) {
            close(uart_fd);
            uart_fd = -1;
            RCLCPP_INFO(this->get_logger(), "UART port closed");
        }
        if (thread_uart_receive.joinable()) {
            thread_uart_receive.join();
        }
    }

private:
    std_msgs::msg::Bool do_channel_msg[8];

    int init_serial_port() 
    {
        int serial_port = open(SERIAL_DEVICE, O_RDWR);

        if (serial_port < 0) 
        {
            printf("Error %i opening %s: %s\n", errno, SERIAL_DEVICE, strerror(errno));
            return -1;
        }

        struct termios tty;
        memset(&tty, 0, sizeof tty);

        if (tcgetattr(serial_port, &tty) != 0) 
        {
            printf("Error %i from tcgetattr: %s\n", errno, strerror(errno));
            return -1;
        }

        tty.c_cflag &= ~PARENB;
        tty.c_cflag &= ~CSTOPB;
        tty.c_cflag &= ~CSIZE;
        tty.c_cflag |= CS8;
        tty.c_cflag &= ~CRTSCTS;
        tty.c_cflag |= CREAD | CLOCAL;

        tty.c_lflag &= ~ICANON;
        tty.c_lflag &= ~ECHO;
        tty.c_lflag &= ~ECHOE;
        tty.c_lflag &= ~ECHONL;
        tty.c_lflag &= ~ISIG;
        tty.c_iflag &= ~(IXON | IXOFF | IXANY);
        tty.c_iflag &= ~(IGNBRK | BRKINT | PARMRK | ISTRIP | INLCR | IGNCR | ICRNL);
        tty.c_oflag &= ~OPOST;
        tty.c_oflag &= ~ONLCR;

        tty.c_cc[VTIME] = 10;
        tty.c_cc[VMIN] = 0;

        cfsetispeed(&tty, BAUDRATE);
        cfsetospeed(&tty, BAUDRATE);

        if (tcsetattr(serial_port, TCSANOW, &tty) != 0) 
        {
            printf("Error %i from tcsetattr: %s\n", errno, strerror(errno));
            return -1;
        }

        return serial_port;
    }

    // ros 실행 루틴을 실행하는 함수 
    void timerCallback() 
    {
        std_msgs::msg::String status_msg;
      
        if(run_flag) {
            printf("node is running: \n"); 
            status_msg.data = "RUN";

            // 여기에 시행하는 코드를 넣을 것

            if(false) { // 종료 조건에 다달하면
                status_msg.data = "COMPLETE";
            }
        } else {
            printf("node is stop: \n");
            status_msg.data = "STOP";
        }
        pub_progam_status->publish(status_msg);  
    }

    // UART를 사용하기 위한 샘플 코드
    void write_serial(unsigned char *buf, int len) 
    {
        for (int i = 0; i < len; i++) 
        {
            write(uart_fd, &buf[i], 1);
        }
    }

    // UART를 수신을 사용하기 위한 샘플 코드
    void readserial_thread() 
    {
        int num_bytes = -1;
        unsigned char insert_buf;

        while (rclcpp::ok()) 
        {
            while ((num_bytes = read(uart_fd, &insert_buf, 1)) > 0) 
            {
                for (int i = 0; i < 7; i++) 
                {
                    readbuf[i] = readbuf[i + 1];
                }
                readbuf[6] = insert_buf;
                if ((readbuf[0] == '#') && (readbuf[1] == 'E') && (readbuf[6] == '*')) 
                {
                    for (int i = 0; i < 4; i++) 
                    {
                        // Process the received data as needed
                    }
                }
            }
        }
    }
    
    // 프로그램을 구동하기 위해 명령어를 bool 형태로 받기 위한 코드
    void receive_control_command_Callback(const std_msgs::msg::Bool::SharedPtr msg) 
    {
        run_flag = msg->data;
        RCLCPP_INFO(this->get_logger(), "command %d", msg->data);
    }

    rclcpp::TimerBase::SharedPtr timer_1;
    std::thread thread_uart_receive;

    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_progam_status;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr sub_receive_control_command;

    size_t count_;
    unsigned char readbuf[20] = {0};
};

int main(int argc, char **argv) 
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<Robot_Control>());
    rclcpp::shutdown();

    return 0;
}
