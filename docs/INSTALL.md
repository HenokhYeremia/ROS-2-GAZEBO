# Instalasi ROS 2 Jazzy dan Gazebo Harmonic

Proyek ini dijalankan pada **Ubuntu 24.04**, bukan langsung pada PowerShell
Windows. Gunakan instalasi Ubuntu native atau WSL2 dengan dukungan GUI.

## 1. Instal ROS 2 Jazzy

Ikuti petunjuk resmi paket Debian ROS 2 Jazzy:

<https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html>

Setelah repositori ROS ditambahkan:

```bash
sudo apt update
sudo apt install ros-jazzy-desktop ros-dev-tools
```

## 2. Instal integrasi Gazebo

```bash
sudo apt install \
  ros-jazzy-ros-gz \
  ros-jazzy-ros-gz-sim \
  ros-jazzy-ros-gz-bridge \
  ros-jazzy-robot-state-publisher
```

Pasangan resmi ROS–Gazebo dapat diperiksa di:

<https://gazebosim.org/docs/harmonic/ros_installation/>

## 3. Build package

Salin folder `robot_obstacle_avoidance` ke dalam `src` workspace, lalu:

```bash
cd ~/uas_robotika_ws
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## 4. Jalankan

```bash
ros2 launch robot_obstacle_avoidance simulation.launch.py
```

Untuk laptop dengan RAM 8 GB, gunakan mode tanpa GUI sebagai pilihan utama:

```bash
ros2 launch robot_obstacle_avoidance simulation_headless.launch.py
```

Jika GUI Gazebo bermasalah di WSL2, pastikan WSLg aktif dan jalankan `gz sim`
untuk menguji GUI secara terpisah.
