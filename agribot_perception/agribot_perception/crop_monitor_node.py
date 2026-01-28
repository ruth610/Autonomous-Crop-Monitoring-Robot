#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np

class CropHealthMonitor(Node):
    def __init__(self):
        super().__init__('crop_health_monitor')

        # Initialize CV Bridge
        self.bridge = CvBridge()

        # Subscribers
        self.subscription = self.create_subscription(
            Image,
            '/agribot/front_camera/image_raw',
            self.image_callback,
            10)

        # Publishers
        self.health_pub = self.create_publisher(String, '/agribot/crop_health', 10)
        self.debug_pub = self.create_publisher(Image, '/agribot/crop_monitor/debug', 10)

        self.get_logger().info('Crop Health Monitor Node has started.')

    def image_callback(self, msg):
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # 1. Analyze for Healthy Crop (Green)
            # Convert to HSV color space
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # Define range for green color (Healthy Plants)
            # Hue: 40-80 (Green range in OpenCV HSV)
            lower_green = np.array([35, 40, 40])
            upper_green = np.array([85, 255, 255])

            # Threshold the HSV image to get only green colors
            mask_green = cv2.inRange(hsv, lower_green, upper_green)

            # Define range for brown/yellow color (Stressed/Dry Plants)
            # Hue: 10-30
            lower_brown = np.array([10, 50, 50])
            upper_brown = np.array([30, 255, 255])

            mask_brown = cv2.inRange(hsv, lower_brown, upper_brown)

            # Calculate pixel counts
            green_pixels = cv2.countNonZero(mask_green)
            brown_pixels = cv2.countNonZero(mask_brown)
            total_pixels = cv_image.shape[0] * cv_image.shape[1]

            # Determine Status
            status_msg = String()
            status_text = "UNKNOWN"
            color = (255, 255, 255) # White

            # Simple logic: If we see enough green, it's healthy. If we see brown, it's stressed.
            # Thresholds are arbitrary and should be tuned based on environment
            if brown_pixels > (total_pixels * 0.05): # > 5% brown
                status_text = "WARNING: CROP STRESS DETECTED (DRYNESS)"
                color = (0, 0, 255) # Red
            elif green_pixels > (total_pixels * 0.1): # > 10% green and not brown
                status_text = "HEALTHY: GOOD VEGETATION"
                color = (0, 255, 0) # Green
            else:
                status_text = "... SEARCHING FOR CROPS ..."
                color = (0, 255, 255) # Yellow

            status_msg.data = status_text
            self.health_pub.publish(status_msg)

            # Create Debug Image with Overlay
            debug_img = cv_image.copy()

            # Draw contours for green (Green) and brown (Red)
            contours_g, _ = cv2.findContours(mask_green, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(debug_img, contours_g, -1, (0, 255, 0), 1)

            contours_b, _ = cv2.findContours(mask_brown, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(debug_img, contours_b, -1, (0, 0, 255), 1)

            # Add Text
            cv2.putText(debug_img, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)
            cv2.putText(debug_img, f"Green Pixels: {green_pixels}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(debug_img, f"Brown Pixels: {brown_pixels}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

            # Publish Debug Image
            debug_ros_msg = self.bridge.cv2_to_imgmsg(debug_img, encoding='bgr8')
            self.debug_pub.publish(debug_ros_msg)

            self.get_logger().info(f'Status: {status_text} | Green: {green_pixels} | Brown: {brown_pixels}')

        except Exception as e:
            self.get_logger().error(f'Error processing image: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = CropHealthMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
