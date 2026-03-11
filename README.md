<div align="center">

# 🤖 Lobe4 — Lobe-Shaped Differential Drive Robot for Stair Climbing

[![ROS](https://img.shields.io/badge/ROS-Noetic-blue?logo=ros)](http://wiki.ros.org/noetic)
[![Python](https://img.shields.io/badge/Python-3.8+-yellow?logo=python)](https://www.python.org/)
[![Gazebo](https://img.shields.io/badge/Simulator-Gazebo-orange)](http://gazebosim.org/)
[![License: BSD](https://img.shields.io/badge/License-BSD-green.svg)](https://opensource.org/licenses/BSD-3-Clause)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)]()
[![Platform](https://img.shields.io/badge/Platform-Ubuntu%2020.04-purple?logo=ubuntu)](https://ubuntu.com/)

<br/>

**An autonomous ROS-based mobile robot featuring 4-lobe wheels for stair climbing, equipped with LiDAR-based obstacle avoidance, differential skid-steer drive, and Gazebo simulation support.**

<br/>

> 📌 *Case Study — Cooperative and Autonomous Systems (Group 13)*  
> Technische Hochschule Deggendorf · Technologie Campus Cham

</div>

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Demo](#-demo)
- [Features](#-features)
- [Hardware Components](#-hardware-components)
- [Software Stack](#-software-stack)
- [Robot Model](#-robot-model)
- [ROS Architecture](#-ros-architecture)
- [Node Graph](#-node-graph)
- [Folder Structure](#-folder-structure)
- [Installation](#-installation)
- [Running the Project](#-running-the-project)
- [Launch Files](#-launch-files)
- [ROS Commands Reference](#-ros-commands-reference)
- [Python Stair Climbing Node](#-python-stair-climbing-node)
- [Future Improvements](#-future-improvements)
- [Contributing](#-contributing)
- [License](#-license)
- [Team](#-team)

---

## 🔍 Project Overview

**Lobe4** is a research-grade autonomous mobile robot designed to navigate environments with stairs. Traditional circular wheels fail on stepped terrain; the **4-lobe wheel geometry** solves this by providing grip points at each lobe tip, enabling the robot to step over stair edges rather than roll over them.

The robot uses a **differential (skid-steer) drive system** with independent motor control on each side, paired with a **Hokuyo-style 2D LiDAR sensor** for real-time obstacle detection and avoidance.

The full simulation pipeline covers:
- 3D CAD modelling in **SolidWorks**
- **URDF export** via SolidWorks-to-URDF plugin
- **Gazebo simulation** with physics, sensors, and environment
- **ROS-based Python node** for autonomous stair climbing behaviour
- Environment creation with stairs, trees, lamp posts, and walls

---

## 🎬 Demo

| SolidWorks CAD Model | URDF Viewer | Gazebo Simulation |
|:---:|:---:|:---:|
| 4-lobe wheel assembly with coordinate frames | Joint-animated URDF in browser | Robot in custom stair environment with LiDAR cone |

> 📹 *Video demo available — run the Gazebo launch file to see the robot in action.*

---

## ✨ Features

- **4-Lobe Wheel Design** — Each lobe grips stair edges for stable ascent
- **Skid-Steer Differential Drive** — Independent 4-wheel drive with precise turning
- **2D LiDAR Sensor (Hokuyo-style)** — 180° field of view, 6 m range, 40 Hz update rate
- **Stair Height Estimation** — LiDAR-based heuristic to determine climbable stair geometry
- **Reactive Obstacle Avoidance** — Left/front/right scan zone logic with turn decision
- **Gazebo Physics Simulation** — Full rigid-body simulation with torque-driven wheels
- **URDF from SolidWorks** — Clean URDF with 4 continuous wheel joints and Gazebo plugins
- **RViz Visualisation** — Real-time robot state, LiDAR scan, and TF frame display
- **Custom Gazebo World** — Stairs, walls, tree, lamp post, and walking person

---

## 🔩 Hardware Components

| Component | Description | Specification |
|---|---|---|
| **Chassis** | Rectangular base frame | Modelled in SolidWorks, exported as STL |
| **4-Lobe Wheels (×4)** | Custom lobe-shaped wheel | 4 lobes, Ø ≈ 215 mm, 20 Nm torque |
| **Axle / Joints** | Continuous revolute joints | Front-left, front-right, rear-left, rear-right |
| **LiDAR Sensor** | 2D laser range finder (Hokuyo) | 180° scan, 0.15–6.0 m, 360 samples, 40 Hz |
| **Drive Motors** | Simulated DC motor per wheel | Torque: 20 Nm, via Gazebo skid-steer plugin |
| **Wheel Encoders** | Simulated via joint state publisher | Published on `/joint_states` |
| **Microcontroller** | ROS-compatible compute unit | Ubuntu 20.04 + ROS Noetic (simulated) |

---

## 🛠️ Software Stack

| Layer | Tool / Framework |
|---|---|
| **Robot OS** | ROS 1 Noetic |
| **Simulation** | Gazebo 11 |
| **Visualisation** | RViz |
| **Robot Description** | URDF (exported from SolidWorks) |
| **CAD Modelling** | SolidWorks + SW2URDF plugin |
| **Control Node** | Python 3 (rospy) |
| **Drive Plugin** | `libgazebo_ros_skid_steer_drive.so` |
| **Sensor Plugin** | `libgazebo_ros_laser.so` |
| **Build System** | catkin (CMakeLists.txt) |
| **Messaging** | ROS Topics (`/scan`, `/cmd_vel`, `/joint_states`) |

---

## 🤖 Robot Model

### Link & Joint Hierarchy

```
base_link  (Parent / base_footprint)
├── leftlinkf   →  leftjointf   (continuous, Axis 1)  — Front Left Wheel
├── leftlinkr   →  leftjointr   (continuous, Axis 2)  — Rear Left Wheel
├── rightlinkf  →  rightjointf  (continuous, Axis 1)  — Front Right Wheel
└── rightlinkr  →  rightjointr  (continuous, Axis 2)  — Rear Right Wheel
     └── hokuyo_link            (fixed)               — LiDAR Sensor
```

### Key Physical Parameters

| Parameter | Value |
|---|---|
| Wheel Separation | 0.4 m |
| Wheel Diameter | 0.215 m |
| Drive Torque | 20 Nm |
| LiDAR Mount Height | ~0.2 m |
| LiDAR Scan Range | 0.15 – 6.0 m |
| LiDAR Scan Angle | −90° to +90° (180°) |
| LiDAR Update Rate | 40 Hz |

---

## 🏗️ ROS Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          ROS ECOSYSTEM                               │
│                                                                       │
│  ┌──────────────────────┐      /scan        ┌───────────────────┐   │
│  │   Gazebo Simulator   │ ───────────────►  │  stair_climbing_  │   │
│  │                      │                   │      _node        │   │
│  │  - Skid-Steer Plugin │ ◄─────────────── │  (obss.py)        │   │
│  │  - LiDAR Plugin      │     /cmd_vel      └───────────────────┘   │
│  │  - Physics Engine    │                                             │
│  └──────────┬───────────┘                                             │
│             │ /joint_states                                            │
│             ▼                                                          │
│  ┌──────────────────────┐                  ┌───────────────────┐     │
│  │  robot_state_pub     │ ──── /tf ──────► │       RViz        │     │
│  │  joint_state_pub     │                  │  (Visualisation)  │     │
│  └──────────────────────┘                  └───────────────────┘     │
└─────────────────────────────────────────────────────────────────────┘
```

### Topics

| Topic | Type | Direction | Description |
|---|---|---|---|
| `/scan` | `sensor_msgs/LaserScan` | Gazebo → Node | LiDAR scan data |
| `/cmd_vel` | `geometry_msgs/Twist` | Node → Gazebo | Velocity commands |
| `/joint_states` | `sensor_msgs/JointState` | Gazebo → ROS | Wheel encoder states |
| `/tf` | `tf2_msgs/TFMessage` | Pub → RViz | Coordinate frame transforms |
| `/robot_description` | `std_msgs/String` | Param → All | URDF robot model |
| `/calibrated` | `std_msgs/Bool` | rostopic → Gazebo | Fake joint calibration |

---

## 🔗 Node Graph

```
[joint_state_publisher_gui] ──► /joint_states ──► [robot_state_publisher]
                                                           │
                                                        /tf tree
                                                           │
[gazebo] ──► /scan ──► [stair_climbing_node] ──► /cmd_vel ──► [gazebo]
    │                                                               
    └──► /joint_states ──► [robot_state_publisher] ──► /tf ──► [rviz]
```

**Active Nodes (Gazebo Launch):**

| Node Name | Package | Purpose |
|---|---|---|
| `gazebo` | `gazebo_ros` | Physics simulation & sensor emulation |
| `spawn_model` | `gazebo_ros` | Loads URDF into Gazebo world |
| `tf_footprint_base` | `tf` | Static TF: `base_link` → `base_footprint` |
| `fake_joint_calibration` | `rostopic` | Publishes calibration signal |
| `stair_climbing_node` | `lobe4` | Autonomous navigation logic |

**Active Nodes (Display Launch):**

| Node Name | Package | Purpose |
|---|---|---|
| `joint_state_publisher_gui` | `joint_state_publisher_gui` | Manual joint control slider GUI |
| `robot_state_publisher` | `robot_state_publisher` | Publishes TF from URDF + joint states |
| `rviz` | `rviz` | 3D visualisation |

---

## 📁 Folder Structure

```
lobe4/
│
├── CMakeLists.txt              # catkin build configuration
├── package.xml                 # ROS package manifest (deps, metadata)
├── obss.py                     # 🐍 Stair climbing + obstacle avoidance node
│
├── config/
│   └── joint_names_lobe4.yaml  # Joint name mappings for state publisher
│
├── launch/
│   ├── display.launch          # RViz visualisation (URDF viewer + joint sliders)
│   └── gazebo.launch           # Full Gazebo simulation launch
│
├── meshes/
│   ├── base_link.STL           # Robot chassis mesh
│   ├── leftlinkf.STL           # Front-left 4-lobe wheel mesh
│   ├── leftlinkr.STL           # Rear-left 4-lobe wheel mesh
│   ├── rightlinkf.STL          # Front-right 4-lobe wheel mesh
│   └── rightlinkr.STL          # Rear-right 4-lobe wheel mesh
│
├── urdf/
│   ├── lobe4.urdf              # Full robot URDF (links, joints, Gazebo plugins)
│   └── lobe4.csv               # SolidWorks export data (joint/link metadata)
│
├── textures/                   # (Reserved for visual textures)
└── export.log                  # SolidWorks-to-URDF export log
```

---

## 🚀 Installation

### Prerequisites

- **Ubuntu 20.04 LTS**
- **ROS Noetic** — [Installation Guide](http://wiki.ros.org/noetic/Installation/Ubuntu)
- **Gazebo 11** (bundled with ROS Noetic desktop-full)
- **Python 3.8+**

### Step 1 — Install ROS Noetic (if not already installed)

```bash
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu focal main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654
sudo apt update
sudo apt install ros-noetic-desktop-full
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### Step 2 — Install Required ROS Packages

```bash
sudo apt install -y \
  ros-noetic-joint-state-publisher-gui \
  ros-noetic-robot-state-publisher \
  ros-noetic-gazebo-ros-pkgs \
  ros-noetic-gazebo-ros-control \
  ros-noetic-tf \
  ros-noetic-rviz
```

### Step 3 — Create Catkin Workspace & Clone Repository

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
git clone https://github.com/YOUR_USERNAME/lobe4.git
```

### Step 4 — Build the Package

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
echo "source ~/catkin_ws/devel/setup.bash" >> ~/.bashrc
```

### Step 5 — Verify Installation

```bash
rospack find lobe4
# Expected output: /home/<user>/catkin_ws/src/lobe4
```

---

## ▶️ Running the Project

### Option A — Visualise Robot in RViz (URDF Viewer)

```bash
# Terminal 1: Start ROS core
roscore

# Terminal 2: Launch display (joint sliders + RViz)
roslaunch lobe4 display.launch model:=lobe4
```

Use the **Joint State Publisher GUI** to animate each wheel joint interactively.

---

### Option B — Full Gazebo Simulation

```bash
# Terminal 1: Launch Gazebo with robot
roslaunch lobe4 gazebo.launch

# Terminal 2: Run the stair climbing / obstacle avoidance node
cd ~/catkin_ws/src/lobe4
python3 obss.py

# Terminal 3 (optional): Open RViz for visualisation
rviz
```

---

### Option C — Manual Teleoperation

```bash
# After launching Gazebo:
sudo apt install ros-noetic-teleop-twist-keyboard
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

Use `i / j / l / ,` keys to drive the robot manually.

---

## 📄 Launch Files

### `launch/gazebo.launch`

Starts a full Gazebo simulation session with the Lobe4 robot spawned in an empty world.

```xml
<launch>
  <!-- Load empty Gazebo world -->
  <include file="$(find gazebo_ros)/launch/empty_world.launch" />

  <!-- Static TF: base_link → base_footprint -->
  <node name="tf_footprint_base" pkg="tf" type="static_transform_publisher"
        args="0 0 0 0 0 0 base_link base_footprint 40" />

  <!-- Spawn URDF model into Gazebo -->
  <node name="spawn_model" pkg="gazebo_ros" type="spawn_model"
        args="-file $(find lobe4)/urdf/lobe4.urdf -urdf -model lobe4"
        output="screen" />

  <!-- Fake joint calibration signal -->
  <node name="fake_joint_calibration" pkg="rostopic" type="rostopic"
        args="pub /calibrated std_msgs/Bool true" />
</launch>
```

### `launch/display.launch`

Loads the URDF into the ROS parameter server and opens RViz with joint slider GUI.

```xml
<launch>
  <arg name="model" />

  <!-- Load URDF to param server -->
  <param name="robot_description" textfile="$(find lobe4)/urdf/lobe4.urdf" />

  <!-- Joint state publisher with GUI sliders -->
  <node name="joint_state_publisher_gui" pkg="joint_state_publisher_gui"
        type="joint_state_publisher_gui" />

  <!-- Robot state publisher (URDF + joints → /tf) -->
  <node name="robot_state_publisher" pkg="robot_state_publisher"
        type="robot_state_publisher" />

  <!-- RViz with saved config -->
  <node name="rviz" pkg="rviz" type="rviz"
        args="-d $(find lobe4)/urdf.rviz" />
</launch>
```

---

## 💻 ROS Commands Reference

```bash
# --- Topic Inspection ---

# List all active topics
rostopic list

# Monitor LiDAR data in real time
rostopic echo /scan

# Monitor velocity commands
rostopic echo /cmd_vel

# Check topic publish rate
rostopic hz /scan

# --- Manual Velocity Publishing ---

# Drive forward
rostopic pub /cmd_vel geometry_msgs/Twist \
  "linear: {x: 0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}"

# Stop the robot
rostopic pub /cmd_vel geometry_msgs/Twist \
  "linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}"

# Turn left
rostopic pub /cmd_vel geometry_msgs/Twist \
  "linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.3}"

# --- Node & TF Inspection ---

# Show active nodes
rosnode list

# Show node info
rosnode info /stair_climbing_node

# Print TF tree
rosrun tf view_frames && evince frames.pdf

# Echo TF transform
rosrun tf tf_echo base_link hokuyo_link

# --- URDF Inspection ---

# Check URDF for errors
check_urdf $(rospack find lobe4)/urdf/lobe4.urdf

# Print robot tree
urdf_to_graphiz $(rospack find lobe4)/urdf/lobe4.urdf
```

---

## 🐍 Python Stair Climbing Node

`obss.py` implements a reactive behaviour loop driven entirely by LiDAR scan data.

### Algorithm Logic

```
LOOP (on each /scan message):
  1. Divide scan into LEFT / FRONT / RIGHT zones (equal thirds)
  2. Extract min distance in each zone
  3. IF min_front < 0.20 m  →  OBSTACLE DETECTED
         IF min_left < min_right  →  TURN RIGHT
         ELSE                     →  TURN LEFT
  4. ELSE  →  Estimate stair height from front LiDAR return
         IF stair_height > 0.20 m  →  STOP (stair too high)
         ELSE                       →  MOVE FORWARD
```

### Parameters (easily tunable)

| Parameter | Default | Description |
|---|---|---|
| `max_stair_height` | `0.20 m` | Maximum climbable stair riser height |
| `obstacle_distance_threshold` | `0.20 m` | Emergency stop distance |
| `turning_threshold` | `0.35 m` | Distance at which avoidance turn begins |
| Linear speed (forward) | `0.2 m/s` | Forward velocity |
| Angular speed (turn) | `0.3 rad/s` | Turning rate |

---

## 🔮 Future Improvements

| Priority | Improvement | Details |
|---|---|---|
| 🔴 High | **SLAM Integration** | Add `gmapping` or `cartographer` for map building while navigating |
| 🔴 High | **AMCL Localisation** | Particle filter localisation on a pre-built map |
| 🔴 High | **Nav Stack Integration** | Full `move_base` with DWA local planner + A\* global planner |
| 🟡 Medium | **3D LiDAR / Depth Camera** | Replace 2D LiDAR with RGBD for richer stair perception |
| 🟡 Medium | **IMU Integration** | Detect tilt angle during stair climbing for dynamic speed control |
| 🟡 Medium | **ROS2 Migration** | Port to ROS2 Humble for long-term support and improved DDS comms |
| 🟡 Medium | **Physical Build** | 3D-print lobe wheels + deploy on Raspberry Pi 4 with real motors |
| 🟢 Low | **Web Teleop Interface** | `rosbridge` + web dashboard for browser-based control |
| 🟢 Low | **Improved Stair Detection** | ML-based stair classifier using camera stream |
| 🟢 Low | **Multi-Robot Coordination** | Cooperative stair climbing with two Lobe4 units |

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/my-feature`
3. **Commit** your changes: `git commit -m 'feat: add my feature'`
4. **Push** to your branch: `git push origin feature/my-feature`
5. **Open a Pull Request** with a clear description

### Commit Convention

This project follows [Conventional Commits](https://www.conventionalcommits.org/):

| Prefix | Use For |
|---|---|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation changes |
| `refactor:` | Code restructuring |
| `sim:` | Simulation / Gazebo world changes |
| `urdf:` | Robot model / URDF changes |

### Code Style

- Python: follow [PEP 8](https://peps.python.org/pep-0008/)
- ROS nodes: include `rospy.loginfo/warn/error` calls for all state changes
- URDF: validate with `check_urdf` before committing

---

## 📜 License

This project is licensed under the **BSD 3-Clause License** — see the [LICENSE](LICENSE) file for details.

BSD is recommended for ROS-ecosystem projects as it is permissive, compatible with ROS core libraries (also BSD-licensed), and allows both academic and commercial reuse.

---

## 👥 Team

| Name | Matriculation | Role |
|---|---|---|
| **Atharva Ghodekar** | 12403537 | Gazebo simulation & environment setup |
| **Prathmesh Mahesh Kapure** | 12403761 | URDF modelling & ROS integration |
| **Arpita Poonia** | 12300042 | Python control node & obstacle avoidance |
| **Aditya Kumar Chaturvedi** | 12404530 | SolidWorks CAD design & sensor integration |

> 📍 Technische Hochschule Deggendorf — Technologie Campus Cham  
> 📘 Module: Cooperative and Autonomous Systems (Group 13)

---

## 🏷️ GitHub Topics

```
ros  ros-noetic  robotics  gazebo  urdf  differential-drive  
stair-climbing  lidar  obstacle-avoidance  python  simulation  
autonomous-robot  mobile-robot  solidworks  skid-steer
```

---

<div align="center">

Made with ❤️ by Group 13 · THD Campus Cham

</div>
