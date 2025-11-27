# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Custom command generators for navigation and manipulation."""

from __future__ import annotations

import math
import torch
from collections.abc import Sequence
from dataclasses import MISSING
from typing import TYPE_CHECKING

import isaaclab.utils.math as math_utils
from isaaclab.assets import Articulation
from isaaclab.managers import CommandTerm, CommandTermCfg
from isaaclab.markers import VisualizationMarkers
from isaaclab.markers.config import BLUE_ARROW_X_MARKER_CFG, GREEN_ARROW_X_MARKER_CFG
from isaaclab.utils import configclass
from isaaclab.utils.math import quat_from_euler_xyz, quat_rotate_inverse

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedEnv


class NavigationTargetCommand(CommandTerm):
    """Command generator for navigation to target pose for manipulation.

    This command generator generates target end effector poses and computes
    the corresponding base navigation targets.
    """

    cfg: NavigationTargetCommandCfg
    """Configuration for the command generator."""

    def __init__(self, cfg: NavigationTargetCommandCfg, env: ManagerBasedEnv):
        """Initialize the command generator.

        Args:
            cfg: Configuration for the command generator.
            env: The environment object.
        """
        super().__init__(cfg, env)

        # Get robot asset
        self.robot: Articulation = env.scene[cfg.asset_name]

        # Target storage
        # End effector target in world frame [x, y, z, qw, qx, qy, qz]
        self.ee_target_world = torch.zeros(self.num_envs, 7, device=self.device)
        # Base navigation target [x, y, heading]
        self.base_target = torch.zeros(self.num_envs, 3, device=self.device)
        # Current velocity commands [lin_vel_x, lin_vel_y, ang_vel_z, heading]
        self.vel_command = torch.zeros(self.num_envs, 4, device=self.device)

        # Navigation state
        self.is_navigation_complete = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)

        # Create visualization markers
        if self.cfg.debug_vis:
            self._create_debug_markers()

    def __str__(self) -> str:
        msg = "NavigationTargetCommand:\n"
        msg += f"\tCommand dimension: {tuple(self.command.shape[1:])}\n"
        msg += f"\tResampling time range: {self.cfg.resampling_time_range}\n"
        return msg

    """
    Properties
    """

    @property
    def command(self) -> torch.Tensor:
        """The command tensor. Shape is (num_envs, 4)

        Returns [lin_vel_x, lin_vel_y, ang_vel_z, heading]
        """
        return self.vel_command

    """
    Implementation specific functions.
    """

    def _resample_command(self, env_ids: Sequence[int]):
        """Resample command for specified environments.

        Args:
            env_ids: Environment IDs to resample.
        """
        # Sample random target poses around the robot
        self._sample_ee_targets(env_ids)
        # Compute base navigation targets
        self._compute_base_targets(env_ids)
        # Reset navigation state
        self.is_navigation_complete[env_ids] = False

    def _update_metrics(self):
        """Update metrics for logging."""
        # Compute distance to navigation target
        base_pos_w = self.robot.data.root_pos_w[:, :2]
        target_pos = self.base_target[:, :2]
        distance_to_target = torch.norm(target_pos - base_pos_w, dim=1)

        # Store metrics as tensors (not scalars)
        self.metrics["distance_to_nav_target"] = distance_to_target
        self.metrics["navigation_completion_rate"] = self.is_navigation_complete.float()

    def _update_command(self):
        """Update velocity commands based on current state."""
        # Get current base pose
        base_pos_w = self.robot.data.root_pos_w[:, :2]  # [num_envs, 2]
        base_quat_w = self.robot.data.root_quat_w  # [num_envs, 4]
        base_heading = math_utils.euler_xyz_from_quat(base_quat_w)[2]  # yaw angle

        # Compute position error in world frame
        target_pos = self.base_target[:, :2]  # [num_envs, 2]
        pos_error_w = target_pos - base_pos_w  # [num_envs, 2]
        distance = torch.norm(pos_error_w, dim=1)  # [num_envs]

        # Transform position error to robot frame
        pos_error_b = torch.stack([
            torch.cos(-base_heading) * pos_error_w[:, 0] - torch.sin(-base_heading) * pos_error_w[:, 1],
            torch.sin(-base_heading) * pos_error_w[:, 0] + torch.cos(-base_heading) * pos_error_w[:, 1]
        ], dim=1)

        # Compute heading error
        target_heading = self.base_target[:, 2]  # [num_envs]
        heading_error = torch.atan2(
            torch.sin(target_heading - base_heading),
            torch.cos(target_heading - base_heading)
        )

        # Proportional controller
        lin_vel_x = torch.clamp(
            self.cfg.kp_linear * pos_error_b[:, 0],
            -self.cfg.max_linear_vel, self.cfg.max_linear_vel
        )
        lin_vel_y = torch.clamp(
            self.cfg.kp_linear * pos_error_b[:, 1],
            -self.cfg.max_linear_vel, self.cfg.max_linear_vel
        )
        ang_vel_z = torch.clamp(
            self.cfg.kp_angular * heading_error,
            -self.cfg.max_angular_vel, self.cfg.max_angular_vel
        )

        # Slow down when approaching target
        distance_scale = torch.clamp(distance / self.cfg.slowdown_distance, 0.0, 1.0)
        lin_vel_x *= distance_scale
        lin_vel_y *= distance_scale

        # Check if navigation is complete
        self.is_navigation_complete = (
            (distance < self.cfg.position_tolerance) &
            (torch.abs(heading_error) < self.cfg.heading_tolerance)
        )

        # If navigation complete, set velocities to zero
        lin_vel_x = torch.where(self.is_navigation_complete, torch.zeros_like(lin_vel_x), lin_vel_x)
        lin_vel_y = torch.where(self.is_navigation_complete, torch.zeros_like(lin_vel_y), lin_vel_y)
        ang_vel_z = torch.where(self.is_navigation_complete, torch.zeros_like(ang_vel_z), ang_vel_z)

        # Update velocity command
        self.vel_command[:, 0] = lin_vel_x
        self.vel_command[:, 1] = lin_vel_y
        self.vel_command[:, 2] = ang_vel_z
        self.vel_command[:, 3] = target_heading

    def _set_debug_vis_impl(self, debug_vis: bool):
        """Set debug visualization.

        Args:
            debug_vis: Whether to enable debug visualization.
        """
        if debug_vis:
            if not hasattr(self, "base_target_visualizer"):
                self._create_debug_markers()
            # Set visibility
            self.base_target_visualizer.set_visibility(True)
            self.ee_target_visualizer.set_visibility(True)
        else:
            if hasattr(self, "base_target_visualizer"):
                self.base_target_visualizer.set_visibility(False)
                self.ee_target_visualizer.set_visibility(False)

    def _debug_vis_callback(self, event):
        """Callback for debug visualization."""
        # Update base target markers
        base_target_pos = torch.cat([
            self.base_target[:, :2],
            torch.zeros(self.num_envs, 1, device=self.device) + 0.5
        ], dim=1)
        base_target_quat = quat_from_euler_xyz(
            torch.zeros(self.num_envs, device=self.device),
            torch.zeros(self.num_envs, device=self.device),
            self.base_target[:, 2]
        )
        self.base_target_visualizer.visualize(base_target_pos, base_target_quat)

        # Update EE target markers
        self.ee_target_visualizer.visualize(
            self.ee_target_world[:, :3],
            self.ee_target_world[:, 3:]
        )

    """
    Internal helpers.
    """

    def _sample_ee_targets(self, env_ids: Sequence[int]):
        """Sample random end effector target poses.

        Args:
            env_ids: Environment IDs to sample targets for.
        """
        num_targets = len(env_ids)

        # Get current base position
        base_pos_w = self.robot.data.root_pos_w[env_ids, :2]  # [N, 2]

        # Sample in cylindrical coordinates relative to current position
        radius = (
            torch.rand(num_targets, device=self.device)
            * (self.cfg.target_radius_range[1] - self.cfg.target_radius_range[0])
            + self.cfg.target_radius_range[0]
        )
        angle = torch.rand(num_targets, device=self.device) * 2 * math.pi
        height = (
            torch.rand(num_targets, device=self.device)
            * (self.cfg.target_height_range[1] - self.cfg.target_height_range[0])
            + self.cfg.target_height_range[0]
        )

        # Convert to Cartesian coordinates
        x = base_pos_w[:, 0] + radius * torch.cos(angle)
        y = base_pos_w[:, 1] + radius * torch.sin(angle)
        z = height

        # Random orientation (simplified: only yaw rotation)
        yaw = torch.rand(num_targets, device=self.device) * 2 * math.pi
        quat = quat_from_euler_xyz(
            torch.zeros(num_targets, device=self.device),
            torch.zeros(num_targets, device=self.device),
            yaw
        )

        # Store target [x, y, z, qw, qx, qy, qz]
        self.ee_target_world[env_ids, 0] = x
        self.ee_target_world[env_ids, 1] = y
        self.ee_target_world[env_ids, 2] = z
        self.ee_target_world[env_ids, 3:] = quat

    def _compute_base_targets(self, env_ids: Sequence[int]):
        """Compute base navigation targets from EE targets.

        Args:
            env_ids: Environment IDs to compute targets for.
        """
        # Extract EE target position
        ee_target_pos = self.ee_target_world[env_ids, :3]  # [N, 3]

        # Compute approach direction (face toward target)
        # For simplicity, we offset the base position backward from target
        # Base should be at: target_xy - offset * [cos(heading), sin(heading)]

        # Compute heading to face target (from base current position)
        base_pos_w = self.robot.data.root_pos_w[env_ids, :2]
        direction_to_target = ee_target_pos[:, :2] - base_pos_w
        target_heading = torch.atan2(direction_to_target[:, 1], direction_to_target[:, 0])

        # Offset base target by arm reach distance (backward from EE target)
        offset_distance = self.cfg.arm_reach_offset
        base_target_x = ee_target_pos[:, 0] - offset_distance * torch.cos(target_heading)
        base_target_y = ee_target_pos[:, 1] - offset_distance * torch.sin(target_heading)

        # Store base target [x, y, heading]
        self.base_target[env_ids, 0] = base_target_x
        self.base_target[env_ids, 1] = base_target_y
        self.base_target[env_ids, 2] = target_heading

    def _create_debug_markers(self):
        """Create debug visualization markers."""
        # Base target marker (green arrow)
        base_marker_cfg = GREEN_ARROW_X_MARKER_CFG.copy()
        base_marker_cfg.markers["arrow"].scale = (0.5, 0.5, 0.5)
        self.base_target_visualizer = VisualizationMarkers(base_marker_cfg.replace(prim_path="/Visuals/Command/base_target"))

        # EE target marker (blue arrow)
        ee_marker_cfg = BLUE_ARROW_X_MARKER_CFG.copy()
        ee_marker_cfg.markers["arrow"].scale = (0.3, 0.3, 0.3)
        self.ee_target_visualizer = VisualizationMarkers(ee_marker_cfg.replace(prim_path="/Visuals/Command/ee_target"))


@configclass
class NavigationTargetCommandCfg(CommandTermCfg):
    """Configuration for navigation target command generator."""

    class_type: type = NavigationTargetCommand

    asset_name: str = MISSING
    """Name of the robot asset in the scene."""

    # Target sampling ranges
    target_radius_range: tuple[float, float] = (5.0, 10.0)
    """Range of distances to sample targets from current position [m]."""

    target_height_range: tuple[float, float] = (0.8, 1.3)
    """Range of heights to sample target EE position [m]."""

    arm_reach_offset: float = 0.45
    """Expected arm reach distance for navigation planning [m]."""

    # Navigation controller parameters
    kp_linear: float = 1.0
    """Proportional gain for linear velocity control."""

    kp_angular: float = 2.0
    """Proportional gain for angular velocity control."""

    max_linear_vel: float = 0.8
    """Maximum linear velocity command [m/s]."""

    max_angular_vel: float = 1.0
    """Maximum angular velocity command [rad/s]."""

    # Success thresholds
    position_tolerance: float = 0.15
    """Position tolerance for navigation success [m]."""

    heading_tolerance: float = 0.175
    """Heading tolerance for navigation success [rad] (~10 degrees)."""

    slowdown_distance: float = 0.5
    """Distance at which to start slowing down [m]."""

    # Resampling
    resampling_time_range: tuple[float, float] = (20.0, 20.0)
    """Time range for resampling commands [s]."""

    debug_vis: bool = True
    """Whether to visualize the command targets."""
