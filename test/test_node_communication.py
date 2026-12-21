# Copyright (c) 2026 Naomi Miura
# SPDX-License-Identifier: Apache-2.0

"""ROS graph test for odometry subscription, distance publishing, and reset."""

import time

import pytest
import rclpy
from nav_msgs.msg import Odometry
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import Float64
from std_srvs.srv import Trigger

from odom_distance_tracker.distance_accumulator_node import DistanceAccumulatorNode


@pytest.fixture
def ros_graph():
    rclpy.init()
    accumulator_node = DistanceAccumulatorNode()
    probe_node = Node("distance_tracker_test_probe")
    received_distances = []

    publisher = probe_node.create_publisher(Odometry, "/odom", 10)
    probe_node.create_subscription(
        Float64, "/travelled_distance", received_distances.append, 10
    )
    reset_client = probe_node.create_client(Trigger, "/reset_distance")

    executor = SingleThreadedExecutor()
    executor.add_node(accumulator_node)
    executor.add_node(probe_node)

    yield executor, publisher, reset_client, received_distances

    executor.shutdown()
    accumulator_node.destroy_node()
    probe_node.destroy_node()
    rclpy.shutdown()


def spin_until(executor, condition, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        executor.spin_once(timeout_sec=0.05)
        if condition():
            return True
    return condition()


def publish_position(publisher, x, y):
    message = Odometry()
    message.pose.pose.position.x = float(x)
    message.pose.pose.position.y = float(y)
    publisher.publish(message)


def test_odometry_publishes_distance_and_reset_service_clears_total(ros_graph):
    executor, publisher, reset_client, received = ros_graph

    assert spin_until(executor, lambda: publisher.get_subscription_count() > 0)
    assert spin_until(executor, lambda: reset_client.service_is_ready())

    publish_position(publisher, 0.0, 0.0)
    assert spin_until(executor, lambda: len(received) >= 1)
    assert received[-1].data == pytest.approx(0.0)

    publish_position(publisher, 3.0, 4.0)
    assert spin_until(executor, lambda: len(received) >= 2)
    assert received[-1].data == pytest.approx(5.0)

    reset_future = reset_client.call_async(Trigger.Request())
    assert spin_until(executor, reset_future.done)
    reset_response = reset_future.result()
    assert reset_response is not None
    assert reset_response.success is True

    publish_position(publisher, 100.0, 100.0)
    assert spin_until(executor, lambda: len(received) >= 3)
    assert received[-1].data == pytest.approx(0.0)

    publish_position(publisher, 101.0, 100.0)
    assert spin_until(executor, lambda: len(received) >= 4)
    assert received[-1].data == pytest.approx(1.0)
