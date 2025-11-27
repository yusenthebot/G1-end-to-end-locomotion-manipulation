# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Installation script for the 'manipulation' python package."""

from setuptools import setup, find_packages

# Minimum dependencies required prior to installation
INSTALL_REQUIRES = [
    "numpy",
    "torch>=2.0.0",
]

# Installation operation
setup(
    name="manipulation",
    version="0.1.0",
    author="Isaac Lab User",
    description="Navigation and manipulation tasks for humanoid robots in Isaac Lab",
    keywords=["robotics", "rl", "navigation", "manipulation"],
    license="Apache-2.0",
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.10",
    install_requires=INSTALL_REQUIRES,
    classifiers=[
        "Natural Language :: English",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    zip_safe=False,
)
