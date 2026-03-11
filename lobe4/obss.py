#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class StairClimbing:
    def __init__(self):
        rospy.init_node('stair_climbing_node', anonymous=True)

        # Publisher to the robot's velocity command topic
        self.cmd_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)

        # Subscriber to the LIDAR scan topic
        self.scan_sub = rospy.Subscriber('/scan', LaserScan, self.scan_callback)

        # Velocity command message
        self.twist = Twist()

        # Parameters
        self.max_stair_height = 0.2  # Maximum height of the stair the robot can climb
        self.obstacle_distance_threshold = 0.20 # Minimum distance to detect obstacles
        self.turning_threshold = 0.35  # Minimum distance to start turning to avoid obstacle

        rospy.loginfo("Stair climbing node started")

    def scan_callback(self, data):
        # Split the scan into three regions: left, front, and right
        left_ranges = data.ranges[:len(data.ranges) // 3]
        front_ranges = data.ranges[len(data.ranges) // 3: 2 * len(data.ranges) // 3]
        right_ranges = data.ranges[2 * len(data.ranges) // 3:]

        min_left = min(left_ranges)
        min_front = min(front_ranges)
        min_right = min(right_ranges)

        # Obstacle detection logic
        if min_front < self.obstacle_distance_threshold:
            rospy.logwarn(f"Obstacle detected at {min_front:.2f} meters, avoiding obstacle")
            self.avoid_obstacle(min_left, min_right)
            return

        # Process LIDAR data to estimate stair height
        closest_distance = min(front_ranges)
        stair_height = self.estimate_stair_height(closest_distance)

        # Stair climbing logic
        if stair_height > self.max_stair_height:
            rospy.logwarn(f"Stair height {stair_height:.2f} meters is too high, stopping the robot")
            self.stop_robot()
        else:
            rospy.loginfo(f"Stair height {stair_height:.2f} meters is within limits, moving forward")
            self.move_forward()

    def estimate_stair_height(self, closest_distance):
       
        lidar_mount_height = 0.2
        ground_distance = lidar_mount_height * 2  # Assumed distance when looking straight ahead
        stair_height = lidar_mount_height - closest_distance  # Rough estimate

        return stair_height

    def move_forward(self):
        self.twist.linear.x = -0.2
        self.twist.angular.z = 0.0
        self.cmd_pub.publish(self.twist)

    def stop_robot(self):
        self.twist.linear.x = 0.0
        self.twist.angular.z = 0.0
        self.cmd_pub.publish(self.twist)

    def avoid_obstacle(self, min_left, min_right):
        if min_left < min_right:
            self.turn_right()
        else:
            self.turn_left()

    def turn_left(self):
        self.twist.linear.x = 0.0
        self.twist.angular.z = 0.3
        self.cmd_pub.publish(self.twist)

    def turn_right(self):
        self.twist.linear.x = 0.0
        self.twist.angular.z = -0.3
        self.cmd_pub.publish(self.twist)

    def run(self):
        rospy.spin()

    def shutdown(self):
        rospy.loginfo("Shutting down the node, stopping the robot")
        self.stop_robot()
        rospy.sleep(1)

if __name__ == '__main__':
    try:
        stair_climbing = StairClimbing()
        rospy.on_shutdown(stair_climbing.shutdown)
        stair_climbing.run()
    except rospy.ROSInterruptException:
        pass
