import socket
import time
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import NavSatFix, NavSatStatus


class FakeGPSBridge(Node):

    def __init__(self):
        super().__init__('fake_gps_bridge')

        self.publisher = self.create_publisher(
            NavSatFix,
            '/gps/fix',
            10
        )

        self.get_logger().info('Conectando con MATLAB...')

        self.sock = socket.create_connection(
            ('host.docker.internal', 5000),
            timeout=5
        )

        self.sock.settimeout(1.0)

        self.get_logger().info('Conectado con MATLAB')

    def run(self):
        buffer = ''

        while rclpy.ok():
            try:
                data = self.sock.recv(1024)

                if not data:
                    self.get_logger().warning(
                        'MATLAB ha cerrado la conexion'
                    )
                    break

                buffer += data.decode('utf-8')

                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)

                    try:
                        lat, lon, alt = map(
                            float,
                            line.strip().split(',')
                        )

                        msg = NavSatFix()

                        msg.header.stamp = (
                            self.get_clock().now().to_msg()
                        )

                        msg.header.frame_id = 'gps_link'

                        msg.status.status = (
                            NavSatStatus.STATUS_FIX
                        )

                        msg.status.service = (
                            NavSatStatus.SERVICE_GPS
                        )

                        msg.latitude = lat
                        msg.longitude = lon
                        msg.altitude = alt

                        self.publisher.publish(msg)

                        self.get_logger().info(
                            f'GPS: {lat:.8f}, {lon:.8f}, {alt:.2f}'
                        )

                    except ValueError:
                        self.get_logger().warning(
                            'Mensaje GPS invalido'
                        )

            except socket.timeout:
                continue

    def close(self):
        self.sock.close()


def main():
    rclpy.init()

    node = None

    try:
        node = FakeGPSBridge()
        node.run()

    except KeyboardInterrupt:
        pass

    except Exception as e:
        print(f'Error: {e}')

    finally:
        if node is not None:
            if hasattr(node, 'sock'):
                node.close()
            node.destroy_node()

        rclpy.shutdown()


if __name__ == '__main__':
    main()
