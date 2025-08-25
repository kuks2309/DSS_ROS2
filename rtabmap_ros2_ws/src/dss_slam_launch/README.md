# DSS SLAM Launch Package

DSS 로봇용 RTAB-Map SLAM 실행을 위한 전용 패키지입니다.

## 특징

- **DSS LiDAR 최적화**: `/dss/lidar` 토픽에 최적화된 설정
- **전용 RViz 설정**: DSS SLAM 전용 시각화 설정
- **바이너리 호환**: 바이너리 설치된 rtabmap-ros와 호환
- **매핑/로컬라이제이션**: 두 모드 모두 지원

## 구성 요소

```
dss_slam_launch/
├── launch/
│   └── dss_lidar_slam.launch.py    # 메인 launch 파일
├── rviz/
│   └── dss_slam.rviz               # RViz 설정 파일
├── CMakeLists.txt
├── package.xml
└── README.md
```

## 사용법

### 빌드
```bash
cd /mnt/c/Project/DSS_ROS2/rtabmap_ros2_ws
colcon build --packages-select dss_slam_launch
source install/setup.bash
```

### 실행

#### 기본 SLAM (매핑 모드)
```bash
ros2 launch dss_slam_launch dss_lidar_slam.launch.py
```

#### 로컬라이제이션 모드
```bash
ros2 launch dss_slam_launch dss_lidar_slam.launch.py \
    localization:=true \
    delete_db_on_start:=false
```

#### 커스텀 설정
```bash
ros2 launch dss_slam_launch dss_lidar_slam.launch.py \
    lidar_topic:=/dss/lidar \
    odom_topic:=/odom \
    frame_id:=base_link \
    rviz:=true \
    rtabmap_viz:=false \
    database_path:=~/.ros/rtabmap_dss.db
```

## RViz 시각화 구성

DSS SLAM RViz 설정에는 다음이 포함됩니다:

- **라이다 포인트클라우드**: `/dss/lidar` 실시간 표시
- **점유 맵**: `/map` 2D 그리드 맵
- **로봇 궤적**: `/rtabmap/global_path` 경로
- **오도메트리**: `/odom` 로봇 위치
- **TF 프레임**: 좌표계 시각화
- **RTAB-Map 그래프**: 노드 및 루프 클로저
- **RTAB-Map 정보**: 실시간 SLAM 통계

## 파라미터

| 파라미터 | 기본값 | 설명 |
|---------|--------|------|
| `use_sim_time` | `false` | 시뮬레이션 시간 사용 |
| `delete_db_on_start` | `true` | 시작시 데이터베이스 삭제 |
| `localization` | `false` | 로컬라이제이션 모드 |
| `rviz` | `true` | RViz 실행 |
| `rtabmap_viz` | `false` | RTAB-Map 전용 뷰어 |
| `lidar_topic` | `/dss/lidar` | 라이다 토픽 |
| `odom_topic` | `/odom` | 오도메트리 토픽 |
| `frame_id` | `base_link` | 베이스 프레임 |
| `database_path` | `~/.ros/rtabmap_dss.db` | DB 경로 |
| `queue_size` | `50` | 큐 크기 |

## 요구사항

### 하드웨어/시뮬레이터
- DSS 시뮬레이터가 실행되어 `/dss/lidar` 토픽 제공
- 오도메트리 토픽 (`/odom`) 제공

### 소프트웨어
- ROS2 Humble
- rtabmap-ros (바이너리 설치)
- rviz2
- tf2_ros

### TF 변환
- `map` → `odom` → `base_link` → `lidar_link`

## 출력 토픽

- `/map`: 점유 맵 (nav_msgs/OccupancyGrid)
- `/rtabmap/cloud_map`: 3D 포인트클라우드 맵
- `/rtabmap/graph_nodes`: SLAM 그래프
- `/rtabmap/global_path`: 로봇 궤적
- `/rtabmap/info`: SLAM 정보

## 문제해결

### 1. 라이다 토픽이 없는 경우
```bash
# DSS 시뮬레이터 실행 확인
ros2 topic list | grep dss
```

### 2. TF 변환 문제
```bash
# TF 트리 확인
ros2 run tf2_tools view_frames
```

### 3. RViz 플러그인 문제
```bash
# RTAB-Map RViz 플러그인 설치 확인
ros2 pkg list | grep rtabmap_rviz_plugins
```

## 라이센스

Apache-2.0
