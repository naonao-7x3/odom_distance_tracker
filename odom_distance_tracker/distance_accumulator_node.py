# Copyright (c) 2026 Naomi Miura
# SPDX-License-Identifier: Apache-2.0

"""ROS 2 node that publishes accumulated planar odometry distance."""

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Float64
from std_srvs.srv import Trigger

from odom_distance_tracker.distance_accumulator import DistanceAccumulator


class DistanceAccumulatorNode(Node):
    """Subscribe to odometry, publish travelled distance, and offer reset."""

    def __init__(self) -> None:
        super().__init__("distance_accumulator")
        self._accumulator = DistanceAccumulator()

        self._distance_publisher = self.create_publisher(
            Float64, "travelled_distance", 10
        )
        self._odometry_subscription = self.create_subscription(
            Odometry, "odom", self._odometry_callback, 10
        )
        self._reset_service = self.create_service(
            Trigger, "reset_distance", self._reset_callback
        )

        self.get_logger().info(
            "Distance accumulator started: listening to /odom, "
            "publishing /travelled_distance"
        )

    def _odometry_callback(self, message: Odometry) -> None:
        position = message.pose.pose.position
        try:
            total_distance = self._accumulator.update(position.x, position.y)
        except ValueError as error:
            self.get_logger().warning(f"Ignoring invalid odometry position: {error}")
            return

        distance_message = Float64()
        distance_message.data = total_distance
        self._distance_publisher.publish(distance_message)

    def _reset_callback(
        self, request: Trigger.Request, response: Trigger.Response
    ) -> Trigger.Response:
        del request
        self._accumulator.reset()
        response.success = True
        response.message = (
            "Travelled distance reset to 0.0 m. "
            "The next odometry message will set the new baseline."
        )
        self.get_logger().info("Travelled distance reset")
        return response


def main(args=None) -> None:
    """Run the distance accumulator node."""
    rclpy.init(args=args)
    node = DistanceAccumulatorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
