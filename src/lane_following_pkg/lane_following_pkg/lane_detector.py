import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge
import cv2
import numpy as np


class LaneDetector(Node):
    def __init__(self):

        super().__init__('lane_detector')

        self.bridge = CvBridge()

        self.image_sub = self.create_subscription(
            Image,
            '/prius/front_camera/image_raw',
            self.image_callback,
            10
        )

        self.error_pub = self.create_publisher(Float32, '/lane/error', 10)

        # Tunables
        self.roi_fraction = 0.5
        self.last_error = 0.0

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().warn(f'cv_bridge failed: {e}')
            return

        height, width = frame.shape[:2]

        # ===== ROI =====
        roi_top = int(height * (1.0 - self.roi_fraction))
        roi = frame[roi_top:, :]

        # ===== YELLOW MASK =====
        b, g, r = cv2.split(roi)
        yellowness = ((r.astype(np.int32) + g.astype(np.int32)) // 2) - b
        yellow_mask = np.where(yellowness > 15, 255, 0).astype(np.uint8)

        # ===== WHITE MASK =====
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, white_mask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

        # ===== COMBINE =====
        mask = cv2.bitwise_or(yellow_mask, white_mask)

        # Clean noise
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        # ===== SPLIT LEFT / RIGHT =====
        mid = width // 2
        left_mask = mask[:, :mid]
        right_mask = mask[:, mid:]

        def get_centroid(m):
            M = cv2.moments(m)
            if M['m00'] > 100:
                return M['m10'] / M['m00']
            return None

        left_x = get_centroid(left_mask)
        right_x = get_centroid(right_mask)

        # ===== COMPUTE LANE CENTER =====
        if left_x is not None and right_x is not None:
            lane_center = (left_x + (right_x + mid)) / 2.0

        elif left_x is not None:
            lane_center = left_x + 180  # estimated lane width

        elif right_x is not None:
            lane_center = (right_x + mid) - 180

        else:
            lane_center = width / 2.0  # fallback

        image_center = width / 2.0
        error = lane_center - image_center

        # Smooth a bit
        error = 0.7 * self.last_error + 0.3 * error
        self.last_error = error

        self.error_pub.publish(Float32(data=float(error)))


def main(args=None):
    rclpy.init(args=args)
    node = LaneDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
