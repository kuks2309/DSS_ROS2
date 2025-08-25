# DSS Keyboard Control

DSS 시뮬레이션 차량을 키보드로 제어하는 ROS2 C++ 패키지입니다.

## 🚀 빌드 및 실행

### 1. 의존성 설치

```bash
# ROS2 C++ 개발 도구
sudo apt install ros-humble-rclcpp ros-humble-std-msgs ros-humble-geometry-msgs

# ncurses 라이브러리
sudo apt install libncurses5-dev libncursesw5-dev

# 빌드 도구
sudo apt install build-essential cmake
```

### 2. 빌드

```bash
cd /mnt/c/Project/DSS_ROS2/dss_ros2_ws
colcon build --packages-select dss_keyboard_control
source install/setup.bash
```

### 3. 실행

```bash
# 터미널 1: DSS Bridge 실행
ros2 run dss_bridge dss_bridge_node

# 터미널 2: 키보드 제어 실행
ros2 run dss_keyboard_control keyboard_control_node
```

## 🎮 키보드 조작법 (노션 매핑)

### 기본 조작
- **W** - 가속 증가 (+0.05씩, 최대 1.0)
- **S** - 가속 감소 (-0.05씩, 최소 0.0)
- **J** - 왼쪽으로 조향 (-0.05씩, 최소 -1.0)
- **L** - 오른쪽으로 조향 (+0.05씩, 최대 1.0)
- **K** - 조향 초기화 (steer를 0.0으로 설정)
- **X** - 브레이크 증가 (+0.05씩, 최대 1.0)
- **Z** - 브레이크 감소 (-0.05씩, 최소 0.0)
- **SPACE** - 비상정지

### 기어 조작
- **R** - 후진
- **N** - 중립
- **F** - 전진

### 라이트 조작
- **H** - 전조등 토글
- **T** - 후미등 토글
- **U** 또는 **←** - 좌측 방향지시등
- **I** 또는 **→** - 우측 방향지시등

### 기타 조작
- **O** - 경적
- **P** - 주차 브레이크 토글
- **r** - 모든 제어 리셋 (throttle, steer, brake 전부 0.0으로 초기화)
- **Q** 또는 **ESC** - 종료

## 📊 화면 구성

```
=== DSS Vehicle Keyboard Control (Notion Mapping) ===    Current Status:
                                                          Steer:      0.00
Movement Controls:                                        Throttle:   0.00
  W - Accelerate (+0.05)                                  Brake:      0.00
  S - Decelerate (-0.05)                                  Gear:       F (Forward)
  J - Steer Left (-0.05)                                  
  L - Steer Right (+0.05)                                 Headlight:  OFF
  K - Center Steering (0.0)                               Taillight:  OFF
  X - Brake (+0.05)                                       Turn:       OFF
  Z - Release Brake (-0.05)                               Horn:       OFF
  SPACE - Emergency Stop                                  ParkBrake:  OFF

Gear Controls:                                            Visual Status:
  R - Reverse                                             Steer: [----------|----------]
  N - Neutral                                             Accel: [----------]
  F - Forward                                             Brake: [----------]

Light Controls:
  H - Toggle Headlight
  T - Toggle Taillight
  U/← - Left Turn Signal
  I/→ - Right Turn Signal

Other Controls:
  O - Horn
  P - Park Brake
  r - Reset All
  Q/ESC - Quit
```

## 🔧 기술 세부사항

### 아키텍처
- **언어**: C++17
- **UI 라이브러리**: ncurses
- **ROS2 노드**: rclcpp
- **제어 주기**: 60Hz
- **멀티스레딩**: 키보드 입력과 ROS2 스핀 분리

### 제어 세부 설정
- **스텝 크기**: 0.05 (노션 매핑 기준)
- **가속 범위**: 0.0 ~ 1.0
- **조향 범위**: -1.0 ~ 1.0 (좌측 음수, 우측 양수)
- **브레이크 범위**: 0.0 ~ 1.0

### 제어 메시지 형식
```json
{
  "steer": 0.50,
  "throttle": 0.30,
  "brake": 0.00,
  "parkBrake": false,
  "targetGear": 1,
  "headLight": true,
  "tailLight": false,
  "turnSignal": 1,
  "horn": false,
  "lightMode": 0,
  "wiperMode": 0
}
```

### 토픽
- **Publisher**: `/dss/SetControl` (std_msgs/String)

## 📋 키보드 매핑 테이블

| 키 입력 | 기능 설명 | 적용 범위 |
|---------|-----------|-----------|
| `w` | 가속 증가 (throttle 증가) | +0.05씩 증가, 최대 1.0 |
| `s` | 가속 감소 (throttle 감소) | -0.05씩 감소, 최소 0.0 |
| `j` | 왼쪽으로 조향 (steer 감소) | -0.05씩 감소, 최소 -1.0 |
| `l` | 오른쪽으로 조향 (steer 증가) | +0.05씩 증가, 최대 1.0 |
| `k` | 조향 초기화 (steer를 0.0으로 설정) | 직진 복귀 |
| `x` | 브레이크 증가 (brake 증가) | +0.05씩 증가, 최대 1.0 |
| `z` | 브레이크 감소 (brake 감소) | -0.05씩 감소, 최소 0.0 |
| `r` | 모든 제어 값 초기화 | 리셋 기능 |
| `Esc` | 프로그램 종료 | 전체 종료 |

## 🐛 문제 해결

### 빌드 오류
```bash
# ncurses 라이브러리 설치 확인
pkg-config --cflags ncurses

# 권한 문제
sudo chown -R $USER:$USER /mnt/c/Project/DSS_ROS2
```

### 실행 오류
```bash
# ROS2 환경 확인
echo $ROS_DISTRO

# 토픽 확인
ros2 topic list | grep SetControl

# 의존성 재설치
sudo apt install ros-humble-rclcpp ros-humble-std-msgs ros-humble-geometry-msgs
```

### 키보드 입력 문제
- ncurses 터미널에서는 대소문자를 구분합니다
- 터미널 포커스가 있는지 확인하세요
- WSL2에서 X11 포워딩이 필요할 수 있습니다

## 📝 라이센스

MIT License

## 🔄 변경 이력

- v1.0.0: 노션 키보드 매핑 테이블에 맞춘 초기 구현
- 키 매핑: WASD 대신 WSJL 조작 방식 적용
- 스텝 크기: 0.05로 세밀한 제어 지원
