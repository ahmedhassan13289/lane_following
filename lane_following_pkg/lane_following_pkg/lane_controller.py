import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from geometry_msgs.msg import Twist


class LaneController(Node):
    def __init__(self):
        super().__init__('lane_controller')

        self.sub = self.create_subscription(
            Float32,
            '/lane/error',
            self.control_callback,
            10
        )

        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # ===== PID PARAMS =====
        self.Kp = 0.008
        self.Kd = 0.003

        self.prev_error = 0.0

        # ===== SPEED =====
        self.max_speed = 2.5
        self.min_speed = 1.0

        # ===== LIMITS =====
        self.max_steering = 0.6
        self.max_error_clip = 100.0

    def control_callback(self, msg):
        error = msg.data

        # Clip error (prevents spikes)
        error = max(-self.max_error_clip, min(self.max_error_clip, error))

        derivative = error - self.prev_error
        self.prev_error = error

        # ===== PD CONTROL =====
        steering = -(self.Kp * error + self.Kd * derivative)

        # Clamp steering
        steering = max(-self.max_steering, min(self.max_steering, steering))

        # ===== SPEED CONTROL =====
        turn_ratio = min(1.0, abs(error) / 100.0)
        speed = self.max_speed - turn_ratio * (self.max_speed - self.min_speed)

        # ===== PUBLISH =====
        cmd = Twist()
        cmd.linear.x = float(speed)
        cmd.angular.z = float(steering)

        self.pub.publish(cmd)

        self.get_logger().info(
            f'err={error:.1f} steer={steering:.3f} speed={speed:.2f}',
            throttle_duration_sec=0.5
        )


def main(args=None):
    rclpy.init(args=args)
    node = LaneController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
