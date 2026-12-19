import math
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import NavSatFix, Imu
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Path


class ASVVisualizer(Node):

    def __init__(self):
        super().__init__('asv_visualizer')

        self.lat0 = None
        self.lon0 = None
        self.alt0 = None

        self.orientation = None

        self.pose_pub = self.create_publisher(
            PoseStamped, '/asv/pose', 10
        )

        self.path_pub = self.create_publisher(
            Path, '/asv/path', 10
        )

        self.create_subscription(
            NavSatFix,
            '/gps/fix',
            self.gps_callback,
            10
        )

        self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.path = Path()
        self.path.header.frame_id = 'map'

        self.get_logger().info('ASV Visualizer iniciado')

    def imu_callback(self, msg):
        self.orientation = msg.orientation

    def gps_callback(self, msg):

        if not (
            math.isfinite(msg.latitude)
            and math.isfinite(msg.longitude)
            and math.isfinite(msg.altitude)
        ):
            return

        if self.lat0 is None:
            self.lat0 = msg.latitude
            self.lon0 = msg.longitude
            self.alt0 = msg.altitude

        # Conversion aproximada GPS -> ENU
        R = 6378137.0

        lat = math.radians(msg.latitude)
        lon = math.radians(msg.longitude)

        lat0 = math.radians(self.lat0)
        lon0 = math.radians(self.lon0)

        x = R * (lon - lon0) * math.cos(lat0)
        y = R * (lat - lat0)
        z = msg.altitude - self.alt0

        pose = PoseStamped()

        pose.header.stamp = msg.header.stamp
        pose.header.frame_id = 'map'

        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z

        if self.orientation is not None:
            pose.pose.orientation = self.orientation
        else:
            pose.pose.orientation.w = 1.0

        self.pose_pub.publish(pose)

        self.path.header.stamp = pose.header.stamp
        self.path.poses.append(pose)

        self.path_pub.publish(self.path)


def main():
    rclpy.init()

    node = ASVVisualizer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
