#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import time

class VisionNavigator(Node):
    def __init__(self):
        super().__init__('vision_navigator')

        # Initialize CV Bridge
        self.bridge = CvBridge()

        # Subscribers
        self.subscription = self.create_subscription(
            Image,
            '/agribot/front_camera/image_raw',
            self.image_callback,
            10)

        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.debug_pub = self.create_publisher(Image, '/agribot/vision_nav/debug', 10)

        # Control Parameters
        self.linear_speed = 0.25  # Increased speed
        self.angular_k = 0.004

        # State Variables
        self.last_green_time = time.time()
        self.no_crop_duration = 0
        self.mission_complete = False

        self.get_logger().info('Vision Navigator Node Started. Updated with Obstacle Avoidance and Auto-Stop.')

    def image_callback(self, msg):
        if self.mission_complete:
            return

        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            height, width, _ = cv_image.shape

            # Analyze bottom half for navigation
            crop_img = cv_image[int(height/2):height, 0:width]
            hsv = cv2.cvtColor(crop_img, cv2.COLOR_BGR2HSV)

            # --- COLOR RANGES ---
            # Green (Crops)
            lower_green = np.array([35, 40, 40])
            upper_green = np.array([85, 255, 255])
            mask_crops = cv2.inRange(hsv, lower_green, upper_green)

            # Brown (Path)
            lower_brown = np.array([0, 0, 0])
            upper_brown = np.array([30, 255, 200])
            mask_path = cv2.inRange(hsv, lower_brown, upper_brown)

            # Combined Safe Mask: (Path AND NOT Green)
            # Dilate crops slightly to create a safety buffer
            kernel = np.ones((5,5), np.uint8)
            mask_crops_dilated = cv2.dilate(mask_crops, kernel, iterations=2)

            mask_safe = cv2.bitwise_and(mask_path, cv2.bitwise_not(mask_crops_dilated))

            # --- NAVIGATION LOGIC ---
            twist = Twist()
            status = "IDLE"

            # 1. OBSTACLE AVOIDANCE (Immediate Collision Check)
            # Check a "Safety Box" directly in front of the robot (bottom center of image)
            safe_box_h = crop_img.shape[0]
            safe_box_w = crop_img.shape[1]
            center_start = int(safe_box_w * 0.3)
            center_end = int(safe_box_w * 0.7)

            center_zone_green = mask_crops[:, center_start:center_end]
            green_pixels_center = cv2.countNonZero(center_zone_green)

            # If > 10% of the center view is Green, we are about to hit a crop
            if green_pixels_center > (center_zone_green.size * 0.1):
                status = "COLLISION AVOIDANCE"
                # Back up and Turn
                twist.linear.x = -0.1
                twist.angular.z = -0.5 # Turn right to escape
                self.last_green_time = time.time()  # We still see crops

            else:
                # 2. PATH FOLLOWING
                M = cv2.moments(mask_safe)
                if M['m00'] > 0:
                    cx = int(M['m10'] / M['m00'])
                    cy = int(M['m01'] / M['m00'])
                    cv2.circle(crop_img, (cx, cy), 10, (0, 0, 255), -1)

                    error_x = (width / 2) - cx
                    twist.linear.x = self.linear_speed
                    twist.angular.z = self.angular_k * error_x
                    status = "FOLLOWING ROW"
                    self.last_green_time = time.time() # We are in the row

                else:
                    # 3. END OF ROW DETECTION
                    # If we don't see a clear path, check if we stopped seeing crops entirely?
                    total_green = cv2.countNonZero(mask_crops)

                    if total_green < 1000: # Very little green visible
                        self.no_crop_duration = time.time() - self.last_green_time

                        if self.no_crop_duration > 5.0: # 5 seconds of no crops
                            status = "MISSION COMPLETE - STOPPING"
                            twist.linear.x = 0.0
                            twist.angular.z = 0.0
                            self.mission_complete = True
                            self.get_logger().info("End of row detected. Stopping robot.")
                        else:
                            status = "SEARCHING (NO CROPS)"
                            twist.linear.x = 0.2
                            twist.angular.z = 0.4 # Rotate to find path
                    else:
                         # We see crops but no clear path? Just crawl forward
                        status = "SEARCHING (CROPS VISIBLE)"
                        twist.linear.x = 0.1
                        twist.angular.z = 0.2
                        self.last_green_time = time.time()

            # Publish
            self.cmd_vel_pub.publish(twist)

            # Debug
            cv2.rectangle(crop_img, (center_start, 0), (center_end, safe_box_h), (255, 0, 0), 2)
            cv2.putText(crop_img, f"Status: {status}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            debug_msg = self.bridge.cv2_to_imgmsg(crop_img, encoding='bgr8')
            self.debug_pub.publish(debug_msg)

        except Exception as e:
            self.get_logger().error(f'Error: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = VisionNavigator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        stop = Twist()
        node.cmd_vel_pub.publish(stop)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
