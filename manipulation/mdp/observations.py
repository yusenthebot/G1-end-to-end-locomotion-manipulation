# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Observation functions for navigation and manipulation tasks."""

from __future__ import annotations

import torch
from typing import TYPE_CHECKING

import isaaclab.utils.math as math_utils
from isaaclab.assets import Articulation
from isaaclab.managers import SceneEntityCfg

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedEnv


def target_ee_position_in_base_frame(
    env: ManagerBasedEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Target end effector position in robot base frame.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration.

    Returns:
        Target position in base frame [num_envs, 3].
    """
    # Get target from command manager
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get base pose
    asset: Articulation = env.scene[asset_cfg.name]
    base_pos_w = asset.data.root_pos_w
    base_quat_w = asset.data.root_quat_w

    # Transform to base frame
    target_rel = target_world - base_pos_w
    target_base = math_utils.quat_rotate_inverse(base_quat_w, target_rel)

    return target_base


def target_ee_orientation_in_base_frame(
    env: ManagerBasedEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Target end effector orientation (as quaternion) in robot base frame.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration.

    Returns:
        Target orientation as quaternion in base frame [num_envs, 4] (w, x, y, z).
    """
    # Get target orientation from command
    target_quat_world = env.command_manager.get_term("nav_target").ee_target_world[:, 3:]

    # Get base orientation
    asset: Articulation = env.scene[asset_cfg.name]
    base_quat_w = asset.data.root_quat_w

    # Transform to base frame: q_base = q_world_base^{-1} * q_target_world
    target_quat_base = math_utils.quat_mul(
        math_utils.quat_inv(base_quat_w),
        target_quat_world
    )

    return target_quat_base


def distance_to_ee_target(
    env: ManagerBasedEnv,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Euclidean distance from end effector to target position.

    Args:
        env: The environment.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        Distance to target [num_envs, 1].
    """
    # Get target position
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get EE position
    asset: Articulation = env.scene[asset_cfg.name]
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_pos_world = asset.data.body_pos_w[:, ee_body_idx, :]

    # Compute distance
    distance = torch.norm(target_world - ee_pos_world, dim=1, keepdim=True)

    return distance


def ee_position_in_base_frame(
    env: ManagerBasedEnv,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Current end effector position in robot base frame.

    Args:
        env: The environment.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        EE position in base frame [num_envs, 3].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get EE position in world frame
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_pos_w = asset.data.body_pos_w[:, ee_body_idx, :]

    # Get base pose
    base_pos_w = asset.data.root_pos_w
    base_quat_w = asset.data.root_quat_w

    # Transform to base frame
    ee_rel = ee_pos_w - base_pos_w
    ee_base = math_utils.quat_rotate_inverse(base_quat_w, ee_rel)

    return ee_base


def ee_orientation_in_base_frame(
    env: ManagerBasedEnv,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Current end effector orientation (as quaternion) in robot base frame.

    Args:
        env: The environment.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        EE orientation as quaternion in base frame [num_envs, 4] (w, x, y, z).
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get EE orientation in world frame
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_quat_w = asset.data.body_quat_w[:, ee_body_idx, :]

    # Get base orientation
    base_quat_w = asset.data.root_quat_w

    # Transform to base frame
    ee_quat_base = math_utils.quat_mul(
        math_utils.quat_inv(base_quat_w),
        ee_quat_w
    )

    return ee_quat_base


def ee_linear_velocity(
    env: ManagerBasedEnv,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Current end effector linear velocity in base frame.

    Args:
        env: The environment.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        EE linear velocity in base frame [num_envs, 3].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get EE velocity in world frame
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_lin_vel_w = asset.data.body_lin_vel_w[:, ee_body_idx, :]

    # Get base orientation
    base_quat_w = asset.data.root_quat_w

    # Transform to base frame
    ee_lin_vel_b = math_utils.quat_rotate_inverse(base_quat_w, ee_lin_vel_w)

    return ee_lin_vel_b


def ee_angular_velocity(
    env: ManagerBasedEnv,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Current end effector angular velocity in base frame.

    Args:
        env: The environment.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        EE angular velocity in base frame [num_envs, 3].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get EE angular velocity in world frame
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_ang_vel_w = asset.data.body_ang_vel_w[:, ee_body_idx, :]

    # Get base orientation
    base_quat_w = asset.data.root_quat_w

    # Transform to base frame
    ee_ang_vel_b = math_utils.quat_rotate_inverse(base_quat_w, ee_ang_vel_w)

    return ee_ang_vel_b


def is_navigation_complete(env: ManagerBasedEnv) -> torch.Tensor:
    """Binary flag indicating if navigation phase is complete.

    Args:
        env: The environment.

    Returns:
        Binary flags [num_envs, 1].
    """
    is_complete = env.command_manager.get_term("nav_target").is_navigation_complete
    return is_complete.unsqueeze(1).float()


def arm_joint_positions(
    env: ManagerBasedEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Arm joint positions relative to default positions.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration with arm joint names.

    Returns:
        Arm joint positions relative to default [num_envs, num_arm_joints].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get arm joints
    joint_pos = asset.data.joint_pos[:, asset_cfg.joint_ids]
    joint_pos_default = asset.data.default_joint_pos[:, asset_cfg.joint_ids]

    return joint_pos - joint_pos_default


def arm_joint_velocities(
    env: ManagerBasedEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Arm joint velocities.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration with arm joint names.

    Returns:
        Arm joint velocities [num_envs, num_arm_joints].
    """
    asset: Articulation = env.scene[asset_cfg.name]
    return asset.data.joint_vel[:, asset_cfg.joint_ids]
