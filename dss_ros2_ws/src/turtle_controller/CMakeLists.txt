cmake_minimum_required(VERSION 3.8)
project(turtle_controller)

# 사용할 C++ 표준 설정
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# ROS2 패키지 찾기
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclpy REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(turtlesim REQUIRED)

# C++ 실행 파일 빌드 및 설치
add_executable(move_straight_cpp src/move_straight.cpp)
ament_target_dependencies(move_straight_cpp rclcpp geometry_msgs turtlesim)

add_executable(move_circle_cpp src/move_circle.cpp)
ament_target_dependencies(move_circle_cpp rclcpp geometry_msgs turtlesim)

# C++ 실행 파일 설치
install(TARGETS
  move_straight_cpp
  move_circle_cpp
  DESTINATION lib/${PROJECT_NAME}
)

# Python 스크립트를 원하는 이름으로 직접 설치
install(FILES turtle_controller/move_straight.py
  DESTINATION lib/${PROJECT_NAME}
  RENAME move_straight_py
  PERMISSIONS OWNER_READ OWNER_WRITE OWNER_EXECUTE GROUP_READ GROUP_EXECUTE WORLD_READ WORLD_EXECUTE
)

install(FILES turtle_controller/move_circle.py
  DESTINATION lib/${PROJECT_NAME}
  RENAME move_circle_py
  PERMISSIONS OWNER_READ OWNER_WRITE OWNER_EXECUTE GROUP_READ GROUP_EXECUTE WORLD_READ WORLD_EXECUTE
)

install(FILES turtle_controller/move_square.py
  DESTINATION lib/${PROJECT_NAME}
  RENAME move_square_py
  PERMISSIONS OWNER_READ OWNER_WRITE OWNER_EXECUTE GROUP_READ GROUP_EXECUTE WORLD_READ WORLD_EXECUTE
)

# Launch 파일 설치
install(DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
)

# 테스트 설정
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()