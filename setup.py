# Copyright (c) 2026 Naomi Miura
# SPDX-License-Identifier: Apache-2.0

from glob import glob
from setuptools import find_packages, setup

package_name = "odom_distance_tracker"

setup(
    name=package_name,
    version="1.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md", "LICENSE"]),
        ("share/" + package_name + "/test", glob("test/*.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Naomi Miura",
    maintainer_email="342794798+naonao-7x3@users.noreply.github.com",
    description="Accumulate planar robot travel distance from ROS 2 odometry.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "distance_accumulator = odom_distance_tracker.distance_accumulator_node:main",
        ],
    },
)
