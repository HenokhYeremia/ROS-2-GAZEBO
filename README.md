<div align="center">

<img src="assets/robot-lidar-hero.png" alt="Mobile robot with virtual LiDAR navigating a Gazebo obstacle course" width="100%" />

# ROS 2 Gazebo Obstacle Avoidance

### Mobile robot otonom berbasis LiDAR, ROS 2 Jazzy, dan Gazebo Harmonic

[![Typing SVG](https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=21&duration=2800&pause=900&color=20C9FF&center=true&vCenter=true&width=820&lines=Sense+the+world+with+virtual+LiDAR;Decide+with+a+reactive+ROS+2+controller;Move+safely+with+differential+drive;Tested+headless+on+an+8+GB+laptop)](https://git.io/typing-svg)

[![ROS 2](https://img.shields.io/badge/ROS_2-Jazzy-22314E?style=for-the-badge&logo=ros&logoColor=white)](https://docs.ros.org/en/jazzy/)
[![Gazebo](https://img.shields.io/badge/Gazebo-Harmonic-F58113?style=for-the-badge&logo=gazebo&logoColor=white)](https://gazebosim.org/docs/harmonic/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-2EA44F?style=for-the-badge)](LICENSE)

**Robot membaca lingkungan 360°, memilih ruang paling aman, lalu mengubah
kecepatan linear dan angular secara real-time tanpa operator.**

[Quick Start](#-quick-start) · [Cara Kerja](#-cara-kerja) · [Arsitektur](#-arsitektur-sistem) · [Pengujian](#-hasil-pengujian) · [Dokumentasi](docs/INSTALL.md)

</div>

---

<img src="assets/robot-scan-animation.svg" alt="Animated LiDAR to ROS 2 control flow" width="100%" />

## ✨ Highlights

| Kemampuan | Implementasi |
|---|---|
| 👁️ Persepsi | LiDAR virtual 360° menerbitkan `sensor_msgs/LaserScan` pada `/scan` |
| 🧠 Keputusan | Controller reaktif membandingkan sektor depan, kiri, dan kanan |
| 🛞 Gerak | Differential drive menerima `geometry_msgs/Twist` melalui `/cmd_vel` |
| 🧭 Pelacakan | Pose robot tersedia melalui `/odom` dan `/tf` |
| 🛡️ Fail-safe | Robot berhenti otomatis jika data LiDAR terputus |
| 🪶 Mode ringan | Xvfb + software rendering, tanpa jendela Gazebo |
| 📦 Portabel | Docker image siap dijalankan pada Windows 11 |
| ✅ Teruji | Unit test, validasi XML/SDF/YAML, dan runtime ROS–Gazebo |

## 🚀 Quick Start

### Opsi A — Docker di Windows (direkomendasikan)

```powershell
# Build image dan package ROS 2
./build-docker.ps1

# Jalankan simulasi headless
docker run -d --name uas-robotika uas-robotika

# Lihat keputusan robot secara real-time
docker logs -f uas-robotika
```

Periksa topik simulasi:

```powershell
docker exec uas-robotika bash -c `
  "source /opt/ros/jazzy/setup.bash; source /ws/install/setup.bash; ros2 topic list"
```

Hentikan atau jalankan kembali tanpa rebuild:

```powershell
docker stop uas-robotika
docker start uas-robotika
```

### Opsi B — Ubuntu 24.04 native

```bash
mkdir -p ~/uas_robotika_ws/src
cp -r robot_obstacle_avoidance ~/uas_robotika_ws/src/
cd ~/uas_robotika_ws
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
ros2 launch robot_obstacle_avoidance simulation.launch.py
```

Mode ringan untuk laptop dengan RAM 8 GB:

```bash
ros2 launch robot_obstacle_avoidance simulation_headless.launch.py
```

<details>
<summary><strong>🔧 Perintah diagnosis ROS 2</strong></summary>

```bash
ros2 topic list
ros2 topic hz /scan
ros2 topic echo /cmd_vel
ros2 topic echo /odom --once
ros2 node info /obstacle_avoidance
```

</details>

## 🔄 Cara Kerja

```mermaid
flowchart LR
    WORLD["🌐 Gazebo World"] --> LIDAR["📡 360° LiDAR"]
    LIDAR -->|LaserScan| BRIDGE["🌉 ros_gz_bridge"]
    BRIDGE -->|/scan| SECTORS["✂️ Sector Analysis"]
    SECTORS --> FRONT{"Front < 0.8 m?"}
    FRONT -->|Tidak| FORWARD["⬆️ FORWARD<br/>linear.x = 0.35"]
    FRONT -->|Ya| SPACE{"Sisi paling lapang?"}
    SPACE -->|Kiri| LEFT["↶ TURN_LEFT<br/>angular.z = +0.9"]
    SPACE -->|Kanan| RIGHT["↷ TURN_RIGHT<br/>angular.z = -0.9"]
    FORWARD --> CMD["/cmd_vel"]
    LEFT --> CMD
    RIGHT --> CMD
    CMD --> DRIVE["🛞 Differential Drive"]
    DRIVE --> WORLD

    classDef sensor fill:#063970,stroke:#20c9ff,color:#fff;
    classDef decision fill:#40205f,stroke:#bd7cff,color:#fff;
    classDef action fill:#74420a,stroke:#ffb347,color:#fff;
    class LIDAR,BRIDGE,SECTORS sensor;
    class FRONT,SPACE decision;
    class FORWARD,LEFT,RIGHT,CMD action;
```

<details>
<summary><strong>🎮 Buka state machine controller</strong></summary>

```mermaid
stateDiagram-v2
    [*] --> WAITING_SCAN
    WAITING_SCAN --> FORWARD: scan valid + jalur aman
    WAITING_SCAN --> STOPPED: scan timeout
    FORWARD --> TURN_LEFT: obstacle + kiri lebih lapang
    FORWARD --> TURN_RIGHT: obstacle + kanan lebih lapang
    TURN_LEFT --> FORWARD: depan aman
    TURN_RIGHT --> FORWARD: depan aman
    FORWARD --> STOPPED: sensor timeout / disabled
    TURN_LEFT --> STOPPED: sensor timeout / disabled
    TURN_RIGHT --> STOPPED: sensor timeout / disabled
    STOPPED --> FORWARD: sensor pulih + enabled
```

</details>

## 🧩 Arsitektur Sistem

```mermaid
flowchart TB
    subgraph GZ["Gazebo Harmonic"]
        PHYSICS[Physics Engine]
        MODEL[Differential Drive]
        SENSOR[GPU LiDAR]
        COURSE[Obstacle Course]
        PHYSICS --- MODEL
        COURSE --> SENSOR
    end

    subgraph TRANSPORT["ROS ↔ Gazebo Bridge"]
        CLOCK["/clock"]
        SCAN["/scan"]
        VELOCITY["/cmd_vel"]
        ODOM["/odom + /tf"]
    end

    subgraph ROS["ROS 2 Jazzy"]
        NODE[obstacle_avoidance]
        PARAMS[YAML Parameters]
        WATCHDOG[Sensor Watchdog]
        PARAMS --> NODE
        WATCHDOG --> NODE
    end

    SENSOR --> SCAN --> NODE
    NODE --> VELOCITY --> MODEL
    MODEL --> ODOM
    PHYSICS --> CLOCK
```

### Topic map

| Topic | Arah | Tipe pesan | Fungsi |
|---|---:|---|---|
| `/scan` | Gazebo → ROS | `sensor_msgs/msg/LaserScan` | Data jarak 360° |
| `/cmd_vel` | ROS → Gazebo | `geometry_msgs/msg/Twist` | Kecepatan robot |
| `/odom` | Gazebo → ROS | `nav_msgs/msg/Odometry` | Posisi dan orientasi |
| `/tf` | Gazebo → ROS | `tf2_msgs/msg/TFMessage` | Transformasi frame |
| `/clock` | Gazebo → ROS | `rosgraph_msgs/msg/Clock` | Waktu simulasi |

## 📊 Hasil Pengujian

Pengujian runtime dilakukan menggunakan Docker Desktop pada laptop Windows 11,
Ryzen 7 5700U, dan RAM 8 GB.

| Pemeriksaan | Hasil |
|---|---|
| Container Gazebo + ROS 2 | ✅ Berjalan |
| Topic `/scan` | ✅ Aktif sekitar 5–7 Hz pada software rendering |
| Gerak maju | ✅ `linear.x = 0.35` |
| Respons halangan | ✅ `linear.x = 0`, `angular.z = 0.9` |
| Topic `/odom` | ✅ Menerbitkan perubahan posisi |
| Unit test controller | ✅ 4/4 lulus |
| Penggunaan RAM container | ✅ Sekitar 399 MiB saat pengujian |

<details>
<summary><strong>🧪 Lihat output controller</strong></summary>

```text
[obstacle_avoidance]: FORWARD: depan=2.15 m, kiri=3.90 m, kanan=3.90 m

linear:
  x: 0.0
angular:
  z: 0.9
```

Robot menghentikan gerak linear dan mulai berbelok ketika jalur depan tidak
aman.

</details>

## ⚙️ Konfigurasi

Parameter utama berada di
[`config/obstacle_avoidance.yaml`](robot_obstacle_avoidance/config/obstacle_avoidance.yaml).

```yaml
obstacle_distance: 0.8
forward_speed: 0.35
turn_speed: 0.9
front_half_angle_deg: 25.0
side_angle_deg: 75.0
scan_timeout: 1.0
```

Ubah parameter saat node aktif:

```bash
ros2 param set /obstacle_avoidance enabled false
ros2 param set /obstacle_avoidance enabled true
ros2 param set /obstacle_avoidance obstacle_distance 1.0
```

## 📁 Struktur Proyek

```text
ros2-gazebo-obstacle-avoidance/
├── assets/                         # Hero dan animasi README
├── docker/                         # Entrypoint Xvfb headless
├── docs/                           # Instalasi dan prosedur pengujian
├── robot_obstacle_avoidance/
│   ├── config/                     # Parameter dan bridge topics
│   ├── launch/                     # GUI dan headless launch
│   ├── robot_obstacle_avoidance/   # Controller Python
│   ├── test/                       # Unit tests
│   └── worlds/                     # Robot dan obstacle course
├── build-docker.ps1
├── Dockerfile
└── README.md
```

## 🧪 Skenario Eksperimen

<details open>
<summary><strong>01 — Tanpa rintangan</strong></summary>

Validasi gerak lurus, kestabilan kecepatan, dan odometri dasar.

</details>

<details>
<summary><strong>02 — Sedikit rintangan</strong></summary>

Aktifkan `obstacle_1` dan `obstacle_2` untuk mengamati respons belok dasar.

</details>

<details>
<summary><strong>03 — Banyak rintangan</strong></summary>

Gunakan world asli untuk menguji keputusan berulang pada lingkungan kompleks.

</details>

<details>
<summary><strong>04 — Jalur sempit</strong></summary>

Atur dua obstacle berjarak sekitar satu meter untuk menguji batas navigasi.

</details>

Prosedur lengkap tersedia di [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md).

## 🏷️ Nama Repository yang Direkomendasikan

### `ros2-gazebo-obstacle-avoidance` ⭐

Nama ini paling kuat untuk GitHub karena singkat, deskriptif, dan mengandung
kata kunci utama: **ROS 2**, **Gazebo**, dan **obstacle avoidance**.

Alternatif nama:

- `lidar-navbot-ros2` — singkat dan terasa seperti nama produk.
- `reactive-rover-gazebo` — menonjolkan algoritma reaktif.
- `navbot-jazzy-harmonic` — menonjolkan versi stack.
- `autonomous-obstacle-avoider` — umum dan mudah dipahami.

Deskripsi GitHub yang disarankan:

> LiDAR-based differential-drive mobile robot with reactive obstacle avoidance, built using ROS 2 Jazzy and Gazebo Harmonic. Docker-ready and tested on an 8 GB laptop.

Topik GitHub:

`ros2` `gazebo-harmonic` `robotics` `lidar` `obstacle-avoidance`
`differential-drive` `autonomous-robot` `python` `docker`

## 📚 Dokumentasi

- [Instalasi ROS 2 dan Gazebo](docs/INSTALL.md)
- [Prosedur pengujian Bab IV](docs/PENGUJIAN.md)
- [ROS 2 Jazzy Documentation](https://docs.ros.org/en/jazzy/)
- [Gazebo Harmonic Documentation](https://gazebosim.org/docs/harmonic/)

## 👤 Author

**Henoh Yeremia Olbrain Perangin Angin**  
NBI `1462300075` · Universitas 17 Agustus 1945 Surabaya

---

<div align="center">

Built for robotics simulation, learning, and experimentation.

**If this project helps you, consider giving it a ⭐**

</div>
