$ErrorActionPreference = 'Stop'

$files = rg --files robot_obstacle_avoidance `
    -g '!**/__pycache__/**' `
    -g '!**/.pytest_cache/**'

tar.exe -cf robot_obstacle_avoidance.tar $files
if ($LASTEXITCODE -ne 0) {
    throw 'Gagal membuat arsip package ROS.'
}

docker build -t uas-robotika .
if ($LASTEXITCODE -ne 0) {
    throw 'Docker build gagal.'
}

