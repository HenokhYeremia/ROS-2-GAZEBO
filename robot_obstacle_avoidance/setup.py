from glob import glob
from setuptools import find_packages, setup

package_name = 'robot_obstacle_avoidance'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name],
        ),
        ('share/' + package_name, ['package.xml', 'LICENSE']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/worlds', glob('worlds/*.sdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Henoh Yeremia Olbrain Perangin Angin',
    maintainer_email='henoh@example.com',
    description=(
        'Simulasi mobile robot penghindar halangan berbasis ROS 2 dan Gazebo.'
    ),
    license='MIT',
    entry_points={
        'console_scripts': [
            (
                'obstacle_avoidance = '
                'robot_obstacle_avoidance.obstacle_avoidance:main'
            ),
        ],
    },
)
