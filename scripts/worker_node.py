#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import String
import time

class WorkerPhysicsNode(Node):
    def __init__(self):
        super().__init__('worker_physics_node')
        self.cmd_vel_pub = self.create_publisher(Twist, '/worker/cmd_vel', 10)
        self.odom_sub = self.create_subscription(Odometry, '/worker/odom', self.odom_callback, 10)
        self.coord_sub = self.create_subscription(String, '/fleet/telemetry_handoff', self.target_callback, 10)
        
        self.current_x = 1.5
        self.target_x = None
        self.mission_active = False

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x

    def target_callback(self, msg):
        if not self.mission_active:
            self.target_x = float(msg.data)
            self.mission_active = True
            self.get_logger().warn(f'IoT Target Intercepted! Navigating to X: {self.target_x}')
            self.timer = self.create_timer(0.1, self.fly_to_target)

    def fly_to_target(self):
        move_msg = Twist()
        if self.current_x < self.target_x:
            move_msg.linear.x = 0.4  # Drive motors forward physically
            self.cmd_vel_pub.publish(move_msg)
            self.get_logger().info(f'Worker Navigating via Physics Engine... Odom X: {self.current_x:.2f}')
        else:
            move_msg.linear.x = 0.0
            self.cmd_vel_pub.publish(move_msg)
            self.timer.cancel()
            self.get_logger().warn('!!! AT TARGET LOCATION !!! Initiating water blast...')
            time.sleep(3)
            self.get_logger().info('Maintenance successful. Returning.')

def main(args=None):
    rclpy.init(args=args)
    node = WorkerPhysicsNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()