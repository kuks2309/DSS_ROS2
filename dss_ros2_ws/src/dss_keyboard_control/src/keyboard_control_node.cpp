#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <ncurses.h>
#include <thread>
#include <atomic>
#include <string>
#include <sstream>
#include <iomanip>

class KeyboardControlNode : public rclcpp::Node
{
public:
    KeyboardControlNode() : Node("keyboard_control_node")
    {
        // Publisher 생성 (/dss/SetControl 토픽)
        control_publisher_ = this->create_publisher<std_msgs::msg::String>("/dss/SetControl", 10);
        
        // 차량 상태 초기화
        steer_ = 0.0;
        throttle_ = 0.0;
        brake_ = 0.0;
        park_brake_ = false;
        target_gear_ = 1;
        head_light_ = false;
        tail_light_ = false;
        turn_signal_ = 0;
        horn_ = false;
        
        running_ = true;
        
        RCLCPP_INFO(this->get_logger(), "DSS Keyboard Control Node Started");
        RCLCPP_INFO(this->get_logger(), "Use WSJL to control, ESC to quit");
        
        // 타이머로 제어 명령 주기적 전송 (60Hz)
        timer_ = this->create_wall_timer(
            std::chrono::milliseconds(16), // ~60Hz
            std::bind(&KeyboardControlNode::publish_control, this)
        );
    }
    
    ~KeyboardControlNode()
    {
        running_ = false;
    }
    
    void run()
    {
        // ncurses 초기화
        initscr();
        noecho();
        cbreak();
        nodelay(stdscr, TRUE);
        keypad(stdscr, TRUE);
        
        // 화면 설정
        clear();
        print_instructions();
        
        int ch;
        while (running_ && rclcpp::ok()) 
        {
            ch = getch();
            process_key(ch);
            update_display();
            
            // ROS2 스핀 (논블로킹)
            rclcpp::spin_some(this->shared_from_this());
            
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }
        
        // ncurses 정리
        endwin();
    }
    
    void stop()
    {
        running_ = false;
    }

private:
    void process_key(int key)
    {
        // 노션 키보드 매핑에 맞춘 스텝 크기 (0.05)
        const double STEER_STEP = 0.05;
        const double THROTTLE_STEP = 0.05;
        const double BRAKE_STEP = 0.05;
        
        switch(key) 
        {
            // 가속 제어 (노션 매핑)
            case 'w': case 'W':
                throttle_ = std::min(1.0, throttle_ + THROTTLE_STEP);
                break;
            case 's': case 'S':
                throttle_ = std::max(0.0, throttle_ - THROTTLE_STEP);
                break;
                
            // 조향 제어 (노션 매핑)
            case 'j': case 'J':
                steer_ = std::max(-1.0, steer_ - STEER_STEP); // 왼쪽
                break;
            case 'l': case 'L':
                steer_ = std::min(1.0, steer_ + STEER_STEP); // 오른쪽
                break;
            case 'k': case 'K':
                steer_ = 0.0; // 조향 초기화
                break;
                
            // 브레이크 제어 (노션 매핑)
            case 'x': case 'X':
                brake_ = std::min(1.0, brake_ + BRAKE_STEP);
                break;
            case 'z': case 'Z':
                brake_ = std::max(0.0, brake_ - BRAKE_STEP);
                break;
                
            // 정지
            case ' ': // 스페이스바
                throttle_ = 0.0;
                brake_ = 0.5;
                break;
                
            // 기어 변경
            case 'R': // 대문자 R
                target_gear_ = -1; // 후진
                break;
            case 'N': // 대문자 N
                target_gear_ = 0;  // 중립
                break;
            case 'F': // 대문자 F
                target_gear_ = 1;  // 전진
                break;
                
            // 라이트 제어
            case 'h': case 'H':
                head_light_ = !head_light_;
                break;
            case 't': case 'T': // tail light
                tail_light_ = !tail_light_;
                break;
                
            // 방향지시등
            case KEY_LEFT:
            case 'u': case 'U': // 좌측 방향지시등
                turn_signal_ = (turn_signal_ == 1) ? 0 : 1;
                break;
            case KEY_RIGHT:
            case 'i': case 'I': // 우측 방향지시등
                turn_signal_ = (turn_signal_ == 2) ? 0 : 2;
                break;
                
            // 경적
            case 'o': case 'O':
                horn_ = true;
                break;
                
            // 주차 브레이크
            case 'p': case 'P':
                park_brake_ = !park_brake_;
                break;
                
            // 종료
            case 'q': case 'Q':
            case 27: // ESC
                running_ = false;
                break;
                
            // 리셋 (노션 매핑)
            case 'r':
                reset_controls();
                break;
                
            default:
                // 키를 떼면 horn을 끔
                if (horn_) {
                    horn_ = false;
                }
                break;
        }
    }
    
    void reset_controls()
    {
        steer_ = 0.0;
        throttle_ = 0.0;
        brake_ = 0.0;
        park_brake_ = false;
        target_gear_ = 1;
        head_light_ = false;
        tail_light_ = false;
        turn_signal_ = 0;
        horn_ = false;
    }
    
    void publish_control()
    {
        if (!running_) return;
        
        // JSON 형식의 제어 메시지 생성
        std::ostringstream json_stream;
        json_stream << std::fixed << std::setprecision(2);
        json_stream << "{"
                   << "\"steer\":" << steer_ << ","
                   << "\"throttle\":" << throttle_ << ","
                   << "\"brake\":" << brake_ << ","
                   << "\"parkBrake\":" << (park_brake_ ? "true" : "false") << ","
                   << "\"targetGear\":" << target_gear_ << ","
                   << "\"headLight\":" << (head_light_ ? "true" : "false") << ","
                   << "\"tailLight\":" << (tail_light_ ? "true" : "false") << ","
                   << "\"turnSignal\":" << turn_signal_ << ","
                   << "\"horn\":" << (horn_ ? "true" : "false") << ","
                   << "\"lightMode\":0,"
                   << "\"wiperMode\":0"
                   << "}";
        
        auto message = std_msgs::msg::String();
        message.data = json_stream.str();
        control_publisher_->publish(message);
    }
    
    void print_instructions()
    {
        mvprintw(0, 0, "=== DSS Vehicle Keyboard Control (Notion Mapping) ===");
        mvprintw(2, 0, "Movement Controls:");
        mvprintw(3, 2, "W - Accelerate (+0.05)");
        mvprintw(4, 2, "S - Decelerate (-0.05)");
        mvprintw(5, 2, "J - Steer Left (-0.05)");
        mvprintw(6, 2, "L - Steer Right (+0.05)");
        mvprintw(7, 2, "K - Center Steering (0.0)");
        mvprintw(8, 2, "X - Brake (+0.05)");
        mvprintw(9, 2, "Z - Release Brake (-0.05)");
        mvprintw(10, 2, "SPACE - Emergency Stop");
        
        mvprintw(12, 0, "Gear Controls:");
        mvprintw(13, 2, "R - Reverse");
        mvprintw(14, 2, "N - Neutral");
        mvprintw(15, 2, "F - Forward");
        
        mvprintw(17, 0, "Light Controls:");
        mvprintw(18, 2, "H - Toggle Headlight");
        mvprintw(19, 2, "T - Toggle Taillight");
        mvprintw(20, 2, "U/← - Left Turn Signal");
        mvprintw(21, 2, "I/→ - Right Turn Signal");
        
        mvprintw(23, 0, "Other Controls:");
        mvprintw(24, 2, "O - Horn");
        mvprintw(25, 2, "P - Park Brake");
        mvprintw(26, 2, "r - Reset All");
        mvprintw(27, 2, "Q/ESC - Quit");
    }
    
    void update_display()
    {
        // 현재 상태 표시
        mvprintw(2, 50, "Current Status:");
        mvprintw(3, 52, "Steer:     %6.2f", steer_);
        mvprintw(4, 52, "Throttle:  %6.2f", throttle_);
        mvprintw(5, 52, "Brake:     %6.2f", brake_);
        
        std::string gear_str;
        switch(target_gear_) {
            case -1: gear_str = "R (Reverse)"; break;
            case 0:  gear_str = "N (Neutral)"; break;
            case 1:  gear_str = "F (Forward)"; break;
            default: gear_str = "Unknown"; break;
        }
        mvprintw(6, 52, "Gear:      %s", gear_str.c_str());
        
        mvprintw(8, 52, "Headlight: %s", head_light_ ? "ON" : "OFF");
        mvprintw(9, 52, "Taillight: %s", tail_light_ ? "ON" : "OFF");
        
        std::string turn_str;
        switch(turn_signal_) {
            case 0: turn_str = "OFF"; break;
            case 1: turn_str = "LEFT"; break;
            case 2: turn_str = "RIGHT"; break;
            default: turn_str = "Unknown"; break;
        }
        mvprintw(10, 52, "Turn:      %s", turn_str.c_str());
        
        mvprintw(11, 52, "Horn:      %s", horn_ ? "ON" : "OFF");
        mvprintw(12, 52, "ParkBrake: %s", park_brake_ ? "ON" : "OFF");
        
        // 상태 바 (시각적 표시)
        mvprintw(15, 50, "Visual Status:");
        
        // 조향 바
        mvprintw(16, 52, "Steer: [");
        int steer_pos = (int)((steer_ + 1.0) * 10); // -1~1 을 0~20으로 변환
        for (int i = 0; i < 20; i++) {
            if (i == 10) addch('|'); // 중앙
            else if (i == steer_pos) addch('*');
            else addch('-');
        }
        addch(']');
        
        // 가속/브레이크 바
        mvprintw(17, 52, "Accel: [");
        int throttle_bars = (int)(throttle_ * 10);
        for (int i = 0; i < 10; i++) {
            if (i < throttle_bars) addch('#');
            else addch('-');
        }
        addch(']');
        
        mvprintw(18, 52, "Brake: [");
        int brake_bars = (int)(brake_ * 10);
        for (int i = 0; i < 10; i++) {
            if (i < brake_bars) addch('#');
            else addch('-');
        }
        addch(']');
        
        refresh();
    }
    
    // ROS2 멤버 변수
    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr control_publisher_;
    rclcpp::TimerBase::SharedPtr timer_;
    
    // 차량 제어 변수
    std::atomic<double> steer_;
    std::atomic<double> throttle_;
    std::atomic<double> brake_;
    std::atomic<bool> park_brake_;
    std::atomic<int> target_gear_;
    std::atomic<bool> head_light_;
    std::atomic<bool> tail_light_;
    std::atomic<int> turn_signal_;
    std::atomic<bool> horn_;
    
    std::atomic<bool> running_;
};

int main(int argc, char* argv[])
{
    rclcpp::init(argc, argv);
    
    auto node = std::make_shared<KeyboardControlNode>();
    
    // 별도 스레드에서 키보드 입력 처리
    std::thread keyboard_thread([&node]() {
        node->run();
    });
    
    // 메인 스레드에서 ROS2 스핀
    try {
        rclcpp::spin(node);
    } catch (const std::exception& e) {
        RCLCPP_ERROR(node->get_logger(), "Exception: %s", e.what());
    }
    
    // 정리
    node->stop();
    keyboard_thread.join();
    
    rclcpp::shutdown();
    return 0;
}
