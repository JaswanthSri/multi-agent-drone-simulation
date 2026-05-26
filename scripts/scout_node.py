#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import String

class ScoutPhysicsNode(Node):
    def __init__(self):
        super().__init__('scout_physics_node')
        self.cmd_vel_pub = self.create_publisher(Twist, '/scout/cmd_vel', 10)
        self.odom_sub = self.create_subscription(Odometry, '/scout/odom', self.odom_callback, 10)
        self.telemetry_pub = self.create_publisher(String, '/fleet/telemetry_handoff', 10)
        
        self.timer = self.create_timer(0.1, self.control_loop)
        self.current_x = 0.0
        self.fault_detected = False

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x

    def control_loop(self):
        move_msg = Twist()
        if self.current_x < 3.0:
            move_msg.linear.x = 0.4  # Command physical velocity forward (meters/sec)
            self.cmd_vel_pub.publish(move_msg)
            self.get_logger().info(f'Scout Physics Patrol... Live Odom X: {self.current_x:.2f}')
        else:
            move_msg.linear.x = 0.0  # Stop physical motors
            self.cmd_vel_pub.publish(move_msg)
            if not self.fault_detected:
                self.get_logger().warn('!!! AI FAULT DETECTED VIA CAMERA TELEMETRY !!!')
                msg = String()
                msg.data = "3.0"
                self.telemetry_pub.publish(msg)
                self.fault_detected = True

def main(args=None):
    rclpy.init(args=args)
    node = ScoutPhysicsNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()