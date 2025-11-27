# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Navigation and manipulation tasks for Isaac Lab."""

import os

# Conveniences to other module directories via relative paths
MANIPULATION_EXT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
"""Path to the extension source directory."""

# Configure the module-level variables
__version__ = "0.1.0"

##
# Configuration for different environments
##

from .config.g1 import *  # noqa: F401, F403
