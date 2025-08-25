cmake_minimum_required(VERSION 3.8)
project(dss_keyboard_control)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

# Include directories
include_directories(include)

# Find ncurses library
find_package(PkgConfig REQUIRED)
pkg_check_modules(NCURSES REQUIRED ncurses)

# Add executable
add_executable(keyboard_control_node src/keyboard_control_node.cpp)

# Link dependencies
ament_target_dependencies(keyboard_control_node
  rclcpp
  std_msgs
  geometry_msgs
)

# Link ncurses library
target_link_libraries(keyboard_control_node ${NCURSES_LIBRARIES})
target_include_directories(keyboard_control_node PRIVATE ${NCURSES_INCLUDE_DIRS})
target_compile_options(keyboard_control_node PRIVATE ${NCURSES_CFLAGS_OTHER})

# Install targets
install(TARGETS
  keyboard_control_node
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch files, config files, etc.
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/
  OPTIONAL
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
