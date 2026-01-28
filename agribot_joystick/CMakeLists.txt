cmake_minimum_required(VERSION 3.8)
project(agribot_joystick)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(std_msgs REQUIRED)

add_executable(agribot_joystick src/agribot_joystick.cpp)
target_include_directories(agribot_joystick PUBLIC
  $<BUILD_INTERFACE:/include>
  $<INSTALL_INTERFACE:include>)
target_compile_features(agribot_joystick PUBLIC c_std_99 cxx_std_17)
ament_target_dependencies(agribot_joystick
  geometry_msgs
  rclcpp
  sensor_msgs
  std_msgs
)

install(TARGETS agribot_joystick
  DESTINATION lib/${PROJECT_NAME})

install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME})
  
install(DIRECTORY config
    DESTINATION share/${PROJECT_NAME})

ament_package()
