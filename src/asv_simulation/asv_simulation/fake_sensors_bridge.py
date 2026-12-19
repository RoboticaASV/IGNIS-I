import socket
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import NavSatFix, NavSatStatus, Imu


class FakeSensorsBridge(Node):

    def __init__(self):
        super().__init__('fake_sensors_bridge')

        # Publicador GPS
        self.gps_pub = self.create_publisher(
            NavSatFix, '/gps/fix', 10
        )

        # Publicador IMU
        self.imu_pub = self.create_publisher(
            Imu, '/imu/data', 10
        )

        self.get_logger().info('Conectando con MATLAB...')

        self.sock = socket.create_connection(
            ('host.docker.internal', 5000),
            timeout=5
        )

        self.sock.settimeout(1.0)

        self.get_logger().info('Conectado con MATLAB')

    def publish_gps(self, values):

        if len(values) != 3:
            raise ValueError('GPS necesita 3 valores')

        lat, lon, alt = map(float, values)

        msg = NavSatFix()

        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'gps_link'

        msg.status.status = NavSatStatus.STATUS_FIX
        msg.status.service = NavSatStatus.SERVICE_GPS

        msg.latitude = lat
        msg.longitude = lon
        msg.altitude = alt

        self.gps_pub.publish(msg)

    def publish_imu(self, values):

        if len(values) != 10:
            raise ValueError('IMU necesita 10 valores')

        v = list(map(float, values))

        msg = Imu()

        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'imu_link'

        # Orientacion
        msg.orientation.x = v[0]
        msg.orientation.y = v[1]
        msg.orientation.z = v[2]
        msg.orientation.w = v[3]

        # Velocidad angular
        msg.angular_velocity.x = v[4]
        msg.angular_velocity.y = v[5]
        msg.angular_velocity.z = v[6]

        # Aceleracion
        msg.linear_acceleration.x = v[7]
        msg.linear_acceleration.y = v[8]
        msg.linear_acceleration.z = v[9]

        # Covarianzas provisionales para la simulacion
        msg.orientation_covariance = [
            0.01, 0.0, 0.0,
            0.0, 0.01, 0.0,
            0.0, 0.0, 0.01
        ]

        msg.angular_velocity_covariance = [
            0.0, 0.0, 0.0,
            0.0, 0.0, 0.0,
            0.0, 0.0, 0.0001
        ]

        msg.linear_acceleration_covariance = [
            0.01, 0.0, 0.0,
            0.0, 0.01, 0.0,
            0.0, 0.0, 0.01
        ]

        self.imu_pub.publish(msg)

    def run(self):

        buffer = ''

        while rclpy.ok():

            try:
                data = self.sock.recv(4096)

                if not data:
                    self.get_logger().warning(
                        'MATLAB ha cerrado la conexion'
                    )
                    break

                buffer += data.decode('utf-8')

                while '\n' in buffer:

                    line, buffer = buffer.split('\n', 1)

                    parts = line.strip().split(',')

                    if not parts or not parts[0]:
                        continue

                    sensor = parts[0]
                    values = parts[1:]

                    try:

                        if sensor == 'GPS':
                            self.publish_gps(values)

                        elif sensor == 'IMU':
                            self.publish_imu(values)

                        else:
                            self.get_logger().warning(
                                f'Sensor desconocido: {sensor}'
                            )

                    except ValueError as e:
                        self.get_logger().warning(
                            f'Mensaje invalido: {e}'
                        )

            except socket.timeout:
                continue

    def close(self):
        self.sock.close()


def main():

    rclpy.init()
    node = None

    try:
        node = FakeSensorsBridge()
        node.run()

    except KeyboardInterrupt:
        pass

    except Exception as e:
        print(f'Error: {e}')

    finally:

        if node is not None:
            node.close()
            node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
