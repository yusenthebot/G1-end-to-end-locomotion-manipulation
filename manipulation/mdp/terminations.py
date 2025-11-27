# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Termination functions for navigation and manipulation tasks."""

from __future__ import annotations

import torch
from typing import TYPE_CHECKING

from isaaclab.assets import Articulation
from isaaclab.managers import SceneEntityCfg

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedRLEnv


def manipulation_success(
    env: ManagerBasedRLEnv,
    distance_threshold: float = 0.05,
    hold_time: float = 1.0,
    ee_body_name: str = "right_rubber_hand",
) -> torch.Tensor:
    """Termination when manipulation is successful (EE reaches and holds target).

    Args:
        env: The environment.
        distance_threshold: Distance threshold for success [m].
        hold_time: Time to hold position for success [s].
        ee_body_name: Name of the end effector body.

    Returns:
        Boolean tensor indicating termination [num_envs].
    """
    # Get target position
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get EE position
    robot: Articulation = env.scene["robot"]
    ee_body_idx = robot.find_bodies(ee_body_name)[0][0]
    ee_pos_world = robot.data.body_pos_w[:, ee_body_idx, :]

    # Compute distance
    distance = torch.norm(target_world - ee_pos_world, dim=1)

    # Check if at target
    at_target = distance < distance_threshold

    # Track hold time
    if not hasattr(env, "manip_success_timer"):
        env.manip_success_timer = torch.zeros(env.num_envs, device=env.device)

    # CRITICAL FIX: Reset timer for envs that just reset
    if hasattr(env, "episode_length_buf"):
        just_reset = env.episode_length_buf == 0
        env.manip_success_timer = torch.where(just_reset, torch.zeros_like(env.manip_success_timer), env.manip_success_timer)

    # Update timer
    env.manip_success_timer = torch.where(
        at_target,
        env.manip_success_timer + env.step_dt,
        torch.zeros_like(env.manip_success_timer)
    )

    # Success if held for required time
    success = env.manip_success_timer >= hold_time

    return success


def manipulation_timeout(
    env: ManagerBasedRLEnv,
    timeout: float = 15.0,
) -> torch.Tensor:
    """Termination when manipulation phase times out.

    Only starts counting after navigation is complete.

    Args:
        env: The environment.
        timeout: Timeout duration [s].

    Returns:
        Boolean tensor indicating termination [num_envs].
    """
    # Check if navigation is complete
    is_nav_complete = env.command_manager.get_term("nav_target").is_navigation_complete

    # Track manipulation time
    if not hasattr(env, "manip_time"):
        env.manip_time = torch.zeros(env.num_envs, device=env.device)

    # CRITICAL FIX: Reset timer for envs that just reset
    # This prevents carrying over time from previous episodes
    if hasattr(env, "episode_length_buf"):
        just_reset = env.episode_length_buf == 0
        env.manip_time = torch.where(just_reset, torch.zeros_like(env.manip_time), env.manip_time)

    # Update timer only when navigation is complete
    env.manip_time = torch.where(
        is_nav_complete,
        env.manip_time + env.step_dt,
        env.manip_time
    )

    # Timeout
    timed_out = env.manip_time >= timeout

    return timed_out


def target_out_of_reach(
    env: ManagerBasedRLEnv,
    max_distance: float = 1.2,
    ee_body_name: str = "right_rubber_hand",
) -> torch.Tensor:
    """Termination when target is too far from end effector (unreachable).

    Args:
        env: The environment.
        max_distance: Maximum reachable distance [m].
        ee_body_name: Name of the end effector body.

    Returns:
        Boolean tensor indicating termination [num_envs].
    """
    # Get target position
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get EE position
    robot: Articulation = env.scene["robot"]
    ee_body_idx = robot.find_bodies(ee_body_name)[0][0]
    ee_pos_world = robot.data.body_pos_w[:, ee_body_idx, :]

    # Compute distance
    distance = torch.norm(target_world - ee_pos_world, dim=1)

    # Check if too far
    out_of_reach = distance > max_distance

    # Only terminate during manipulation phase (after navigation complete)
    is_nav_complete = env.command_manager.get_term("nav_target").is_navigation_complete
    out_of_reach = out_of_reach & is_nav_complete

    return out_of_reach
