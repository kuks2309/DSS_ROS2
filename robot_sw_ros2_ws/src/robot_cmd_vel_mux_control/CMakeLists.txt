cmake_minimum_required(VERSION 3.8)
project(robot_cmd_vel_mux_control)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)

# robot_cmd_vel_mux 노드 생성
add_executable(robot_cmd_vel_mux_node src/robot_cmd_vel_mux_node.cpp)
ament_target_dependencies(robot_cmd_vel_mux_node
  rclcpp std_msgs geometry_msgs
)


target_include_directories(robot_cmd_vel_mux_node PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
target_compile_features(robot_cmd_vel_mux_node PUBLIC c_std_99 cxx_std_17)  # Require C99 and C++17

# C++ 실행 파일 설치
install(TARGETS robot_cmd_vel_mux_node
  DESTINATION lib/${PROJECT_NAME})

# Python 실행 파일 설치
install(PROGRAMS
  scripts/py_cmd_vel_control_gui.py 
  DESTINATION lib/${PROJECT_NAME}
)  
  
  

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
