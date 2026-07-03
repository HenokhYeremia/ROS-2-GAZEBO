"""Reactive LiDAR-based obstacle avoidance node."""

import math
from typing import List

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

from .controller import decide_motion, finite_min


class ObstacleAvoidance(Node):
    """Publish differential-drive commands from LaserScan sectors."""

    def __init__(self) -> None:
        super().__init__('obstacle_avoidance')

        self.declare_parameter('enabled', True)
        self.declare_parameter('obstacle_distance', 0.8)
        self.declare_parameter('forward_speed', 0.35)
        self.declare_parameter('turn_speed', 0.9)
        self.declare_parameter('front_half_angle_deg', 25.0)
        self.declare_parameter('side_angle_deg', 75.0)
        self.declare_parameter('scan_timeout', 1.0)

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data,
        )
        self.watchdog = self.create_timer(0.2, self.check_scan_timeout)
        self.last_scan_time = None
        self.last_state = ''
        self.get_logger().info('Obstacle avoidance siap; menunggu data /scan')

    def ranges_in_sector(
        self,
        scan: LaserScan,
        center_angle: float,
        half_width: float,
    ) -> List[float]:
        """Select scan ranges around a center angle with wraparound."""
        selected = []
        for index, distance in enumerate(scan.ranges):
            angle = scan.angle_min + index * scan.angle_increment
            difference = math.atan2(
                math.sin(angle - center_angle),
                math.cos(angle - center_angle),
            )
            if abs(difference) <= half_width:
                selected.append(distance)
        return selected

    def scan_callback(self, scan: LaserScan) -> None:
        """Calculate clearances and publish a velocity for each new scan."""
        self.last_scan_time = self.get_clock().now()
        if not self.get_parameter('enabled').value:
            self.publish_stop()
            return

        front_half = math.radians(
            float(self.get_parameter('front_half_angle_deg').value)
        )
        side_angle = math.radians(
            float(self.get_parameter('side_angle_deg').value)
        )
        fallback = float(scan.range_max)

        front = finite_min(
            self.ranges_in_sector(scan, 0.0, front_half), fallback
        )
        left = finite_min(
            self.ranges_in_sector(scan, side_angle, front_half), fallback
        )
        right = finite_min(
            self.ranges_in_sector(scan, -side_angle, front_half), fallback
        )

        command = decide_motion(
            front=front,
            left=left,
            right=right,
            obstacle_distance=float(
                self.get_parameter('obstacle_distance').value
            ),
            forward_speed=float(self.get_parameter('forward_speed').value),
            turn_speed=float(self.get_parameter('turn_speed').value),
        )

        message = Twist()
        message.linear.x = command.linear
        message.angular.z = command.angular
        self.publisher.publish(message)

        if command.state != self.last_state:
            self.get_logger().info(
                f'{command.state}: depan={front:.2f} m, '
                f'kiri={left:.2f} m, kanan={right:.2f} m'
            )
            self.last_state = command.state

    def check_scan_timeout(self) -> None:
        """Stop the robot if scan messages are missing or stale."""
        if self.last_scan_time is None:
            return
        elapsed = (
            self.get_clock().now() - self.last_scan_time
        ).nanoseconds / 1e9
        timeout = float(self.get_parameter('scan_timeout').value)
        if elapsed > timeout:
            self.publish_stop()
            if self.last_state != 'SENSOR_TIMEOUT':
                self.get_logger().warning(
                    'Data /scan terhenti; robot dihentikan'
                )
                self.last_state = 'SENSOR_TIMEOUT'

    def publish_stop(self) -> None:
        """Publish a zero velocity command."""
        self.publisher.publish(Twist())


def main(args=None) -> None:
    """Run the ROS 2 node."""
    rclpy.init(args=args)
    node = ObstacleAvoidance()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publish_stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
