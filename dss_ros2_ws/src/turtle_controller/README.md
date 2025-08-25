# Turtle Controller Package

TurtleSim 제어를 위한 ROS2 패키지입니다. DSS Autonomous Driving Academy ROS2 Class1 실습용으로 제작되었습니다.

## 패키지 구성

### C++ 노드
- `move_straight_cpp`: 직선 이동 제어 노드
- `move_circle_cpp`: 원형 주행 제어 노드

### Python 노드
- `move_straight_py`: 직선 이동 제어 노드 (Python)
- `move_circle_py`: 원형 주행 제어 노드 (Python)
- `move_square_py`: 정사각형 경로 이동 노드 (Python)

### Launch 파일
- `turtle_demo.launch.py`: TurtleSim + 직선 이동 노드
- `turtle_circle.launch.py`: TurtleSim + 원형 주행 노드
- `turtle_square.launch.py`: TurtleSim + 정사각형 이동 노드

## 빌드 및 설치

```bash
# 워크스페이스로 이동
cd ~/dss_ros2_ws

# 패키지 빌드
colcon build --packages-select turtle_controller

# 환경 설정 소싱
source install/setup.bash
```

## 사용법

### 1. 개별 노드 실행

#### TurtleSim 실행
```bash
ros2 run turtlesim turtlesim_node
```

#### 직선 이동 (C++)
```bash
ros2 run turtle_controller move_straight_cpp
```

#### 직선 이동 (Python)
```bash
ros2 run turtle_controller move_straight_py
```

#### 원형 주행 (Python)
```bash
ros2 run turtle_controller move_circle_py
```

#### 정사각형 이동 (Python)
```bash
ros2 run turtle_controller move_square_py
```

### 2. Launch 파일 사용

#### 직선 이동 데모
```bash
ros2 launch turtle_controller turtle_demo.launch.py
```

#### 원형 주행 데모
```bash
ros2 launch turtle_controller turtle_circle.launch.py
```

#### 정사각형 이동 데모
```bash
ros2 launch turtle_controller turtle_square.launch.py
```

## 토픽 확인

```bash
# 토픽 목록 확인
ros2 topic list

# cmd_vel 토픽 모니터링
ros2 topic echo /turtle1/cmd_vel

# pose 토픽 모니터링
ros2 topic echo /turtle1/pose

# 토픽 주파수 확인
ros2 topic hz /turtle1/cmd_vel
```

## 노드 정보 확인

```bash
# 실행 중인 노드 확인
ros2 node list

# 노드 정보 확인
ros2 node info /move_straight_controller
```

## 주요 개념

### Publisher/Subscriber 패턴
- **Publisher**: `/turtle1/cmd_vel` 토픽에 `geometry_msgs/Twist` 메시지 발행
- **Subscriber**: `/turtle1/pose` 토픽에서 `turtlesim/Pose` 메시지 구독

### 메시지 타입
- **geometry_msgs/Twist**: 로봇 속도 제어 (linear.x, angular.z)
- **turtlesim/Pose**: 거북이 위치 및 자세 정보 (x, y, theta)

### 타이머 기반 제어
- 100ms 주기로 제어 루프 실행
- 거북이의 현재 위치를 기반으로 목표 달성 여부 판단

## 실습 과제

### 기초 과제
1. 거북이를 8자 형태로 주행시키는 노드 작성
2. 직선 이동 속도를 단계적으로 조절하는 노드 (가속/감속)
3. 거북이가 범위를 벗어나지 않도록 하는 범위 감지 노드
4. 정사각형 경로로 이동하는 노드 작성 ✅

### 심화 과제
1. 부드러운 경로 제어: 갑작스러운 속도 변화 없이 매끄럽게 이동
2. PID 제어: 목표 위치로 정확히 이동하는 노드
3. 다중 거북이 제어: 여러 거북이를 동시에 제어
4. Launch 파일 작성: 여러 노드를 한 번에 실행 ✅

## 문제 해결

### 패키지가 인식되지 않는 경우
```bash
# 빌드 후 환경 설정 다시 소싱
source install/setup.bash

# 패키지 목록 확인
ros2 pkg list | grep turtle_controller
```

### Python 실행 권한 문제
```bash
# Python 파일에 실행 권한 부여
chmod +x turtle_controller/turtle_controller/*.py
```

## 개발자 정보

- **패키지명**: turtle_controller
- **버전**: 0.0.0
- **라이센스**: MIT
- **ROS2 Distro**: Humble
- **언어**: C++17, Python 3

## 참고 자료

- [ROS2 Humble Documentation](https://docs.ros.org/en/humble/)
- [TurtleSim Tutorial](https://docs.ros.org/en/humble/Tutorials/Beginner-CLI-Tools/Introducing-Turtlesim/Introducing-Turtlesim.html)
- [geometry_msgs Reference](https://docs.ros2.org/latest/api/geometry_msgs/)
