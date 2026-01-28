cmake_minimum_required(VERSION 3.5)
project(agribot_gazebo)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch worlds models STLs
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
