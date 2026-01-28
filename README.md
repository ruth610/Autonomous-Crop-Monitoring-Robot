# 🌱 Agribot – Autonomous Crop Monitoring Robot (ROS 2 + Gazebo)
## Overview
Agribot is a simulated autonomous agricultural robot developed using **ROS 2** and **Gazebo**.
The system is designed to navigate a farm environment, monitor crop rows using a camera sensor,
and detect crop stress conditions such as dryness or unhealthy vegetation.

This project demonstrates key robotics concepts including:
- Robot modeling (URDF/Xacro)
- Gazebo simulation
- Camera-based perception
- Vision-guided navigation behaviors
- ROS 2 modular architecture

---

## Features
- 🚜 Differential-drive mobile robot simulation  
- 🌾 Custom Gazebo farm world with crop rows  
- 📷 Camera sensor integration  
- 🧠 Crop stress detection using image processing  
- 🧭 Vision-based navigation behaviors  
- 🎮 Optional joystick teleoperation  
- 📡 Real-time ROS topic communication  

---

## Project Structure
```bash
Autonomous-Crop-Monitoring-Robot/
├── agribot_control/
├── agribot_description/
├── agribot_gazebo/
├── agribot_croprow_generator/
├── agribot_perception/
├── agribot_joystick/
├── agribot_launch/
├── agribot_imu/
├── agribot_servo/
└── README.md
```


## System Requirements

### OS
- Ubuntu 20.04 / 22.04

### ROS 2
- ROS 2 Humble

### ROS Dependencies
```bash
sudo apt update
sudo apt install -y \\
  ros-humble-desktop \\
  ros-humble-gazebo-ros \\
  ros-humble-gazebo-ros-pkgs \\
  ros-humble-robot-state-publisher \\
  ros-humble-xacro \\
  ros-humble-joint-state-publisher \\
  ros-humble-joint-state-publisher-gui \\
  ros-humble-joy \\
  ros-humble-rqt-image-view \\
  ros-humble-image-transport \\
  ros-humble-cv-bridge
```
### Python Dependencies
```bash
pip3 install --user numpy matplotlib opencv-python
```
### Build Instructions 
```bash 
rm -rf build install log
colcon build --symlink-install
source install/setup.bash
```

### Running the Simulation
```bash 
source install/setup.bash
ros2 launch agribot_launch demo.launch.py gui:=true
```
### Running Perception Nodes 
```bash 
ros2 run agribot_perception vision_navigator_node
ros2 run agribot_perception crop_monitor_node
```

### Monitoring 
```bash 
ros2 topic echo /agribot/crop_health
ros2 run rqt_image_view rqt_image_view
```

---

**Developed for academic and educational purposes.**
