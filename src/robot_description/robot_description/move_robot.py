import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy


from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

from sensor_msgs.msg import LaserScan
import sys


class MoveRobot(Node):

    def __init__(self, linear_vel, angular_vel):
        super().__init__('move_robot_node')
        
        # Sauvegarder les vitesses
        self.linear_vel = linear_vel
        self.angular_vel = angular_vel
        
        # QoS pour odom
        qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE
            )
        # Publisher cmd_vel
        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
            )
        # Subscriber odom
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            qos
            )
        
        self.laser_sub = self.create_subscription(
            LaserScan,
            '/laser/scan',
            self.laser_callback,
            10
            )


        # Timer pour envoyer cmd_vel en continu
        self.timer = self.create_timer(0.1, self.publish_velocity)

    def publish_velocity(self):
        msg = Twist()
        msg.linear.x = self.linear_vel
        msg.angular.z = self.angular_vel
        self.cmd_pub.publish(msg)
    
    def odom_callback(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        self.get_logger().info(f"Position -> x: {x:.2f}, y: {y:.2f}")

    def laser_callback(self, msg):
    # supprimer les valeurs infinies
        valid_ranges = [r for r in msg.ranges if r != float('inf')]

        if len(valid_ranges) > 0:
            min_distance = min(valid_ranges)
            self.get_logger().info(f"Distance min obstacle: {min_distance:.2f} m")

def main():
    rclpy.init()

# Vérification des arguments
    if len(sys.argv) < 3:
        print("Usage: ros2 run <pkg> move_robot <linear> <angular>")
        return

    linear = float(sys.argv[1])
    angular = float(sys.argv[2])

    node = MoveRobot(linear, angular)

    rclpy.spin(node)
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
