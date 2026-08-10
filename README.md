# 🚗 AI for Robotics – Assignment 2
## Gazebo–ROS 2 Bridging & Lane-Following Race

---

## 👥 Team Members

- Ahmed Hassan Ahmed Ali – 2203148
- Saleh Hamdy – 22012093
- Mazen Elsayed – 23012196

---

## 🎥 Demo Video

👉 [Watch Full Lap Video](https://drive.google.com/drive/u/0/folders/1J3rL0rhi7BNHNUR-XoYUyNnzg2T2D7C9)

The video demonstrates:
- Launching Gazebo (Gz Sim)
- Running the ROS–Gazebo bridge
- Starting perception and control nodes
- The vehicle completing one full lap autonomously while staying within the lane

---

## 📦 ROS 2 Bag File

👉 [Download cmd_vel Bag](https://drive.google.com/drive/u/0/folders/1J3rL0rhi7BNHNUR-XoYUyNnzg2T2D7C9)

This bag file contains all `/cmd_vel` commands recorded during the same run shown in the video.

---

## ⏱️ Lap Time

**Final Lap Time:** `12.4 minutes`

---

## 🧠 System Overview

This project implements an autonomous lane-following pipeline using ROS 2 and Gazebo simulation.

### 🔄 Pipeline

```
Front Camera → Lane Detection → Error Calculation → Controller → /cmd_vel → Vehicle
```

---

## 👁️ Perception (Lane Detection)

The perception node subscribes to the front camera topic:

```
/prius/front_camera/image_raw
```

### Steps

1. Convert image to grayscale
2. Apply thresholding to isolate lane markings
3. Detect lane region (center of lane)
4. Compute deviation error:

```
error = lane_center - image_center
```

### Output

- Publishes lane deviation error (used by controller)

---

## 🎮 Control (Lane Following)

The controller node subscribes to the lane error and publishes velocity commands:

```
/cmd_vel
```

### Control Logic

We use a proportional controller:

```
angular_z = Kp * error
linear_x = constant speed
```

- If `error > 0` → turn left
- If `error < 0` → turn right
- If `error ≈ 0` → go straight

### Goals

- Keep vehicle centered in lane
- Maintain stable and fast motion
- Avoid oscillations

---

## 🔗 ROS–Gazebo Bridge

We use `ros_gz_bridge` with the provided configuration file:

```
config/gz_sim_bridge_car.yaml
```

### Bridged Topics

- `/clock`
- `/cmd_vel`
- `/odom`
- `/tf`
- Camera topics (front, left, right, back)

---

## ▶️ How to Run

### 1️⃣ Launch Gazebo

```bash
ros2 launch ros_gz_sim gz_sim.launch.py
```

### 2️⃣ Start Bridge

```bash
ros2 run ros_gz_bridge parameter_bridge --ros-args \
  -p config_file:=config/gz_sim_bridge_car.yaml
```

### 3️⃣ Run Lane Following System

```bash
ros2 launch lane_following_pkg lane_following.launch.py
```

---

## 🎥 Recording the Bag

To record the velocity commands:

```bash
ros2 bag record -o cmd_vel_bag /cmd_vel
```

- Start recording before the vehicle begins moving
- Stop after completing the full lap

---

## 📁 Repository Structure

```
lane_following_pkg/
├── lane_following_pkg/
│   ├── lane_detector.py
│   ├── lane_controller.py
│   └── __init__.py
├── launch/
│   └── lane_following.launch.py
├── config/
│   └── gz_sim_bridge_car.yaml
├── package.xml
├── setup.py
└── setup.cfg
```

---

## ⚙️ Requirements

- ROS 2 Jazzy (or newer)
- Gazebo (Gz Sim)
- `ros_gz_bridge`
- Python 3