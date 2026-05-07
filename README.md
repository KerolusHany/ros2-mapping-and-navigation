# ROS2 Mobile Robot Final Project

This project demonstrates a complete ROS2-based mobile robot simulation system with autonomous navigation, path recording, and multi-simulator integration. The system integrates Gazebo for realistic robot simulation, Nav2 for autonomous navigation, and Turtlesim for simplified path replay with velocity mirroring.

## Project Overview

The project is structured in three main phases:

### Phase 1: Autonomous Navigation in Gazebo
- **Robot Description**: A differential drive mobile robot with LIDAR sensor
- **Simulation Environment**: Gazebo with custom world
- **Navigation Stack**: Nav2 (Navigation2) with AMCL localization and path planning
- **Features**: 
  - Real-time localization using LIDAR
  - Autonomous navigation to goals
  - RViz visualization
- **Video Demonstration**: [Watch here](https://youtu.be/Z7NixyPDW08)

### Phase 2: Path Recording
- **Functionality**: Records robot odometry during navigation
- **Output**: CSV file with timestamped pose data (x, y, yaw)
- **Purpose**: Captures navigation trajectories for analysis and replay

### Phase 3: Path Replay with Multi-Simulator Bridge
- **Turtlesim Integration**: Simplified 2D simulation environment
- **Velocity Mirroring**: Bridge node that mirrors Gazebo robot velocity to Turtlesim turtle
- **Path Replay**: Replays recorded paths in Turtlesim with proportional scaling

## Project Structure

```
src/
├── gazebo_turtle_bridge_pkg/          # Bridge between Gazebo and Turtlesim
│   ├── gazebo_turtle_bridge_pkg/
│   │   └── bridge.py                  # Velocity mirroring node
│   └── package.xml
├── mobile_robot_bringup/              # Launch configurations
│   ├── CMakeLists.txt
│   ├── config/
│   │   ├── mapper_params_online_async.yaml
│   │   └── nav2_params.yaml           # Nav2 configuration
│   ├── launch/
│   │   └── mobile_robot.launch.py     # Robot launch
│   ├── full_system.launch.py          # Complete system launch
│   └── package.xml
├── mobile_robot_description/          # Robot URDF and Gazebo config
│   ├── CMakeLists.txt
│   ├── package.xml
│   ├── rviz/
│   │   ├── mobile_robot.rviz
│   │   └── nav2_default_view.rviz
│   ├── urdf/
│   │   ├── lidar.xacro                # LIDAR sensor
│   │   ├── material.xacro
│   │   ├── mobile_robot.xacro         # Main robot model
│   │   ├── mobile_robot.urdf.xacro    # Complete URDF
│   │   └── mobile_robot_gazebo.xacro  # Gazebo plugins
│   └── worlds/
│       ├── co.world
│       ├── edges_academy.world
│       └── fc.world
├── path_recorder/                     # Path recording package
│   ├── package.xml
│   ├── setup.py
│   ├── path_recorder/
│   │   └── path_to_csv_recorder.py    # Recording node
│   └── test/
├── turtlesim_replay/                  # Path replay package
│   ├── package.xml
│   ├── setup.py
│   ├── turtlesim_replay/
│   │   └── turtlesim_player.py        # Replay node
│   └── test/
└── files/                             # Data and utilities
    ├── co_map.pgm                    # Occupancy grid map
    ├── co_map.yaml                   # Map metadata
    ├── finalmap.pgm
    ├── finalmap.yaml
    ├── path.csv                      # Recorded path data
    ├── path_to_csv_recorder.py       # Standalone recorder
    └── turtlesim_player.py           # Standalone player
```

## Dependencies

- ROS2 Humble
- Gazebo
- Nav2
- Turtlesim
- Python packages: rclpy, geometry_msgs, nav_msgs, turtlesim

## Installation and Setup

1. **Clone and build the workspace**:
   ```bash
   cd ~/ros2_ws/src
   # Copy project files here
   cd ..
   colcon build
   source install/setup.bash
   ```

2. **Install dependencies**:
   ```bash
   sudo apt-get install ros-humble-nav2-bringup
   sudo apt-get install ros-humble-turtlesim
   ```

## Usage

### Launch the Complete System
```bash
ros2 launch mobile_robot_bringup full_system.launch.py
```

This launches:
- Gazebo with the robot
- Nav2 navigation stack
- RViz for visualization
- Path recorder
- Turtlesim
- Bridge node
- Path replay

### Individual Components

**Launch robot only**:
```bash
ros2 launch mobile_robot_bringup mobile_robot.launch.py
```

**Run path recorder**:
```bash
ros2 run path_recorder path_recorder
```

**Run turtlesim replay**:
```bash
ros2 run turtlesim_replay turtlesim_replay
```

**Run bridge**:
```bash
ros2 run gazebo_turtle_bridge_pkg turtle_bridge_node
```

## Configuration

- **Navigation parameters**: `mobile_robot_bringup/config/nav2_params.yaml`
- **Map files**: `files/*.yaml` and `files/*.pgm`
- **World files**: `mobile_robot_description/worlds/`

## Key Features

- **Multi-simulator integration**: Seamless bridge between Gazebo and Turtlesim
- **Real-time path recording**: Captures navigation data for analysis
- **Proportional scaling**: Adapts robot paths for Turtlesim replay
- **Modular design**: Independent packages for each functionality
- **RViz integration**: Visual monitoring of navigation and localization

## Video Demonstration

[![Project Demo](https://img.youtube.com/vi/Z7NixyPDW08/0.jpg)](https://youtu.be/Z7NixyPDW08)

Click the image above to watch the complete project demonstration.

## Author

Kerolus Hany
- Email: kerolushany8@gmail.com
- License: Apache-2.0

## Acknowledgments

This project was developed as part of the ROS2 learning curriculum, demonstrating integration of multiple ROS2 packages and simulators for comprehensive mobile robot simulation.