# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Reward functions for navigation and manipulation tasks."""

from __future__ import annotations

import torch
from typing import TYPE_CHECKING

import isaaclab.utils.math as math_utils
from isaaclab.assets import Articulation
from isaaclab.managers import SceneEntityCfg
from isaaclab.sensors import ContactSensor

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedRLEnv


def reach_target_position_exp(
    env: ManagerBasedRLEnv,
    std: float = 0.1,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
    gate_distance: float = None,
) -> torch.Tensor:
    """Exponential reward for reaching target position with end effector.

    Args:
        env: The environment.
        std: Standard deviation for exponential kernel.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.
        gate_distance: Optional distance threshold - only give reward when base is within
                      this distance of navigation target. Prevents early arm extension.

    Returns:
        Reward tensor [num_envs].
    """
    # Get target position
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get EE position
    asset: Articulation = env.scene[asset_cfg.name]
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_pos_world = asset.data.body_pos_w[:, ee_body_idx, :]

    # Compute distance
    distance = torch.norm(target_world - ee_pos_world, dim=1)

    # Exponential reward
    reward = torch.exp(-distance / std)

    # Optional distance gating: only reward when base is close to nav target
    if gate_distance is not None:
        nav_target = env.command_manager.get_term("nav_target")
        base_pos = asset.data.root_pos_w[:, :2]
        nav_target_pos = nav_target.base_target[:, :2]
        base_distance = torch.norm(nav_target_pos - base_pos, dim=1)

        # Soft gate: ramp from 0 to 1 as base approaches
        gate = torch.clamp((gate_distance - base_distance) / 0.5, 0.0, 1.0)
        reward = reward * gate

    return reward


def reach_target_orientation_exp(
    env: ManagerBasedRLEnv,
    std: float = 0.2,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Exponential reward for reaching target orientation with end effector.

    Args:
        env: The environment.
        std: Standard deviation for exponential kernel.
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        Reward tensor [num_envs].
    """
    # Get target orientation
    target_quat = env.command_manager.get_term("nav_target").ee_target_world[:, 3:]

    # Get EE orientation
    asset: Articulation = env.scene[asset_cfg.name]
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_quat_world = asset.data.body_quat_w[:, ee_body_idx, :]

    # Compute orientation error (angle between quaternions)
    quat_diff = math_utils.quat_mul(target_quat, math_utils.quat_inv(ee_quat_world))
    angle_error = 2.0 * torch.acos(torch.clamp(torch.abs(quat_diff[:, 0]), 0.0, 1.0))

    # Exponential reward
    reward = torch.exp(-angle_error / std)

    return reward


def contact_success_bonus(
    env: ManagerBasedRLEnv,
    distance_threshold: float = 0.05,
    force_threshold: float = 0.5,
    ee_body_name: str = "right_rubber_hand",
    sensor_cfg: SceneEntityCfg = SceneEntityCfg("contact_forces"),
) -> torch.Tensor:
    """Bonus reward for successful contact at target.

    Args:
        env: The environment.
        distance_threshold: Maximum distance to target for success [m].
        force_threshold: Minimum contact force for detection [N].
        ee_body_name: Name of the end effector body.
        sensor_cfg: The contact sensor configuration.

    Returns:
        Reward tensor [num_envs].
    """
    # Get target position
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get EE position
    robot: Articulation = env.scene["robot"]
    ee_body_idx = robot.find_bodies(ee_body_name)[0][0]
    ee_pos_world = robot.data.body_pos_w[:, ee_body_idx, :]

    # Check distance
    distance = torch.norm(target_world - ee_pos_world, dim=1)
    at_target = distance < distance_threshold

    # Check contact
    sensor: ContactSensor = env.scene[sensor_cfg.name]
    ee_contact_force = sensor.data.net_forces_w[:, ee_body_idx, :]
    contact_magnitude = torch.norm(ee_contact_force, dim=1)
    has_contact = contact_magnitude > force_threshold

    # Success is both at target and in contact
    success = at_target & has_contact

    return success.float()


def base_stability_exp(
    env: ManagerBasedRLEnv,
    std: float = 0.2,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Reward for keeping base stable (low velocity) during manipulation.

    Args:
        env: The environment.
        std: Standard deviation for exponential kernel.
        asset_cfg: The robot asset configuration.

    Returns:
        Reward tensor [num_envs].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get base linear and angular velocity
    base_lin_vel = asset.data.root_lin_vel_w
    base_ang_vel = asset.data.root_ang_vel_w

    # Compute velocity magnitude
    vel_magnitude = torch.norm(base_lin_vel, dim=1) + torch.norm(base_ang_vel, dim=1)

    # Exponential reward (higher when velocity is low)
    reward = torch.exp(-vel_magnitude / std)

    return reward


def base_height_exp(
    env: ManagerBasedRLEnv,
    target_height: float = 0.73,
    std: float = 0.15,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Exponential reward for maintaining target base height.

    This reward uses exponential decay based on height deviation, which provides
    stronger penalties than L2 for preventing squatting exploits. The exponential
    form is linear in deviation (unlike L2 which is quadratic), making it more
    effective at preventing reward hacking through crouching.

    Comparison with L2:
    - L2 penalty: (height_error)² - weak for small deviations
      Example: 0.2m deviation → (0.2)² = 0.04 penalty
    - Exp penalty: exp(-|height_error|/std) - linear in deviation
      Example: 0.2m deviation → exp(-0.2/0.15) = 0.26 → 0.74 penalty

    This function is designed to prevent late-stage reward hacking where robots
    discover that squatting low provides stability benefits that outweigh weak
    L2 height penalties.

    Args:
        env: The environment.
        target_height: Target height for the base [m]. For G1: 0.73m is normal standing.
        std: Standard deviation for exponential kernel. Controls penalty steepness.
        asset_cfg: The robot asset configuration.

    Returns:
        Reward tensor [num_envs]. Range [0, 1]:
        - 1.0: Base at exact target height
        - 0.5: Base deviates by ~0.1m (1 std)
        - 0.26: Base deviates by ~0.2m (realistic squat)
        - ~0.0: Base deviates by >0.5m (deep squat)
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get base height (Z coordinate in world frame)
    base_height = asset.data.root_pos_w[:, 2]

    # Compute height error (absolute deviation from target)
    height_error = torch.abs(base_height - target_height)

    # Exponential reward (higher when closer to target height)
    # reward = exp(-error/std)
    # - error=0: reward=1.0
    # - error=std: reward=0.37
    # - error=2*std: reward=0.14
    reward = torch.exp(-height_error / std)

    return reward


def base_velocity_penalty_near_target(
    env: ManagerBasedRLEnv,
    distance_threshold: float = 0.5,
    std: float = 0.3,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Penalty for base movement when near target (encourages standing still).

    This function penalizes the robot for moving its base (linear and angular velocity)
    when it's close to the target. The penalty is only active within distance_threshold
    and uses exponential scaling to penalize higher velocities more.

    Args:
        env: The environment.
        distance_threshold: Distance threshold to activate penalty [m].
        std: Standard deviation for exponential kernel.
        asset_cfg: The robot asset configuration.

    Returns:
        Penalty tensor [num_envs] (returns positive value, use with negative weight).
    """
    # Get target position (base navigation target in world frame)
    # base_target has shape [num_envs, 3] with [x, y, heading]
    nav_target = env.command_manager.get_term("nav_target")
    target_pos_xy = nav_target.base_target[:, :2]  # [num_envs, 2]

    # Get robot base position
    asset: Articulation = env.scene[asset_cfg.name]
    base_pos_xy = asset.data.root_pos_w[:, :2]  # [num_envs, 2]

    # Compute distance to target (2D distance in XY plane)
    distance = torch.norm(target_pos_xy - base_pos_xy, dim=1)

    # Get base linear and angular velocity
    base_lin_vel = asset.data.root_lin_vel_w
    base_ang_vel = asset.data.root_ang_vel_w

    # Compute velocity magnitude
    vel_magnitude = torch.norm(base_lin_vel, dim=1) + torch.norm(base_ang_vel, dim=1)

    # Exponential penalty (higher when velocity is high)
    # Note: Use 1 - exp(-v/std) so penalty increases with velocity
    # When v=0: penalty = 0
    # When v→∞: penalty → 1
    penalty = 1.0 - torch.exp(-vel_magnitude / std)

    # Only apply penalty when near target
    near_target = distance < distance_threshold
    penalty = torch.where(near_target, penalty, torch.zeros_like(penalty))

    return penalty


def ee_velocity_penalty_near_target(
    env: ManagerBasedRLEnv,
    distance_threshold: float = 0.1,
    ee_body_name: str = "right_rubber_hand",
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Penalty for high EE velocity when near target (for smooth approach).

    Args:
        env: The environment.
        distance_threshold: Distance threshold to activate penalty [m].
        ee_body_name: Name of the end effector body.
        asset_cfg: The robot asset configuration.

    Returns:
        Penalty tensor [num_envs].
    """
    # Get target position
    target_world = env.command_manager.get_term("nav_target").ee_target_world[:, :3]

    # Get EE position and velocity
    asset: Articulation = env.scene[asset_cfg.name]
    ee_body_idx = asset.find_bodies(ee_body_name)[0][0]
    ee_pos_world = asset.data.body_pos_w[:, ee_body_idx, :]
    ee_vel_world = asset.data.body_lin_vel_w[:, ee_body_idx, :]

    # Compute distance
    distance = torch.norm(target_world - ee_pos_world, dim=1)

    # Compute velocity magnitude
    vel_magnitude = torch.norm(ee_vel_world, dim=1)

    # Apply penalty only when near target
    near_target = distance < distance_threshold
    penalty = torch.where(near_target, vel_magnitude, torch.zeros_like(vel_magnitude))

    return penalty


def arm_joint_torque_penalty(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """L2 penalty on arm joint torques.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration with arm joint names.

    Returns:
        Penalty tensor [num_envs].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get arm joint torques
    joint_torques = asset.data.applied_torque[:, asset_cfg.joint_ids]

    # L2 norm
    penalty = torch.sum(torch.square(joint_torques), dim=1)

    return penalty


def arm_joint_acceleration_penalty(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """L2 penalty on arm joint accelerations.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration with arm joint names.

    Returns:
        Penalty tensor [num_envs].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get arm joint accelerations
    joint_acc = asset.data.joint_acc[:, asset_cfg.joint_ids]

    # L2 norm
    penalty = torch.sum(torch.square(joint_acc), dim=1)

    return penalty


def arm_joint_limits_penalty(
    env: ManagerBasedRLEnv,
    margin: float = 0.1,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Penalty for approaching arm joint limits.

    Args:
        env: The environment.
        margin: Margin from limits to start penalty (as fraction of range).
        asset_cfg: The robot asset configuration with arm joint names.

    Returns:
        Penalty tensor [num_envs].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get joint positions and limits
    joint_pos = asset.data.joint_pos[:, asset_cfg.joint_ids]
    joint_limits_lower = asset.data.soft_joint_pos_limits[:, asset_cfg.joint_ids, 0]
    joint_limits_upper = asset.data.soft_joint_pos_limits[:, asset_cfg.joint_ids, 1]

    # Compute normalized position in [0, 1]
    joint_range = joint_limits_upper - joint_limits_lower
    joint_pos_normalized = (joint_pos - joint_limits_lower) / joint_range

    # Penalty when outside [margin, 1-margin]
    lower_violation = torch.clamp(margin - joint_pos_normalized, 0.0, margin)
    upper_violation = torch.clamp(joint_pos_normalized - (1.0 - margin), 0.0, margin)

    # Sum violations across joints
    penalty = torch.sum(lower_violation + upper_violation, dim=1)

    return penalty


def upright_penalty(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Penalty for deviating from upright orientation.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration.

    Returns:
        Penalty tensor [num_envs].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get projected gravity (should be [0, 0, -1] when upright)
    projected_gravity = asset.data.projected_gravity_b

    # Penalty is deviation from [0, 0, -1]
    target_gravity = torch.tensor([0.0, 0.0, -1.0], device=env.device)
    penalty = torch.sum(torch.square(projected_gravity - target_gravity), dim=1)

    return penalty


def navigation_velocity_tracking_exp(
    env: ManagerBasedRLEnv,
    std: float = 0.5,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Reward for tracking navigation velocity commands (during navigation phase).

    Args:
        env: The environment.
        std: Standard deviation for exponential kernel.
        asset_cfg: The robot asset configuration.

    Returns:
        Reward tensor [num_envs].
    """
    # Get velocity commands
    vel_command = env.command_manager.get_command("nav_target")[:, :3]  # [vx, vy, wz]

    # Get actual base velocity
    asset: Articulation = env.scene[asset_cfg.name]
    actual_lin_vel = asset.data.root_lin_vel_b[:, :2]  # [vx, vy]
    actual_ang_vel = asset.data.root_ang_vel_b[:, 2:3]  # [wz]

    # Compute errors
    lin_vel_error = torch.sum(torch.square(vel_command[:, :2] - actual_lin_vel), dim=1)
    ang_vel_error = torch.square(vel_command[:, 2] - actual_ang_vel.squeeze(1))

    # Total error
    total_error = lin_vel_error + ang_vel_error

    # Exponential reward
    reward = torch.exp(-total_error / std**2)

    # Only apply during navigation (not during manipulation)
    is_nav_complete = env.command_manager.get_term("nav_target").is_navigation_complete
    reward = torch.where(is_nav_complete, torch.zeros_like(reward), reward)

    return reward


def feet_air_time_gated(
    env: ManagerBasedRLEnv,
    command_name: str,
    sensor_cfg: SceneEntityCfg,
    threshold: float,
    gate_distance: float = 0.5,
) -> torch.Tensor:
    """Reward long steps with gating based on distance to target.

    This is a gated version of the standard feet_air_time reward.
    It disables the reward when the robot is close to the target (within gate_distance),
    preventing stepping during manipulation phase.

    Args:
        env: The environment.
        command_name: Name of the command term (should be "nav_target").
        sensor_cfg: The contact sensor configuration.
        threshold: Minimum time (in seconds) for feet to be in air.
        gate_distance: Distance threshold for gating [m]. Reward disabled when closer than this.

    Returns:
        Reward tensor [num_envs].
    """
    from isaaclab.sensors import ContactSensor

    # Get contact sensor
    contact_sensor: ContactSensor = env.scene.sensors[sensor_cfg.name]

    # Compute the time for which the feet are in the air
    # This implementation is simplified - assumes feet are in air when contact force is low
    # The actual IsaacLab implementation tracks air time more carefully
    first_contact = contact_sensor.compute_first_contact(env.step_dt)[:, sensor_cfg.body_ids]
    last_air_time = contact_sensor.data.last_air_time[:, sensor_cfg.body_ids]

    # Reward feet that have been in the air for more than the threshold
    reward = torch.sum((last_air_time - threshold).clip(min=0.0), dim=1)

    # CRITICAL: Gate based on distance to target
    # Get base position and target position
    nav_target = env.command_manager.get_term(command_name)
    target_pos_xy = nav_target.base_target[:, :2]  # [num_envs, 2]

    # Get robot base position
    robot = env.scene["robot"]
    base_pos_xy = robot.data.root_pos_w[:, :2]  # [num_envs, 2]

    # Compute distance to target
    distance = torch.norm(target_pos_xy - base_pos_xy, dim=1)

    # Disable reward when close to target (in manipulation zone)
    in_manipulation_zone = distance < gate_distance
    reward = torch.where(in_manipulation_zone, torch.zeros_like(reward), reward)

    return reward

def feet_air_time(
    env: ManagerBasedRLEnv,
    command_name: str,
    sensor_cfg: SceneEntityCfg,
    threshold: float,
) -> torch.Tensor:
    """Reward long steps taken by the feet using L2-kernel.

    This function rewards the agent for taking steps that are longer than a threshold. This helps ensure
    that the robot lifts its feet off the ground and takes steps. The reward is computed as the sum of
    the time for which the feet are in the air.

    If the commands are small (i.e. the agent is not supposed to take a step), then the reward is zero.
    """
    # extract the used quantities (to enable type-hinting)
    contact_sensor: ContactSensor = env.scene.sensors[sensor_cfg.name]
    # compute the reward
    first_contact = contact_sensor.compute_first_contact(env.step_dt)[:, sensor_cfg.body_ids]
    last_air_time = contact_sensor.data.last_air_time[:, sensor_cfg.body_ids]
    reward = torch.sum((last_air_time - threshold) * first_contact, dim=1)
    # no reward for zero command
    reward *= torch.norm(env.command_manager.get_command(command_name)[:, :2], dim=1) > 0.1
    reward *= torch.clamp(-env.scene["robot"].data.projected_gravity_b[:, 2], 0, 0.7) / 0.7
    return reward


def feet_slide(
    env: ManagerBasedRLEnv,
    sensor_cfg: SceneEntityCfg,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Penalize feet sliding.

    This function penalizes the agent for sliding its feet on the ground. The reward is computed as the
    norm of the linear velocity of the feet multiplied by a binary contact sensor. This ensures that the
    agent is penalized only when the feet are in contact with the ground.
    """
    # Penalize feet sliding
    contact_sensor: ContactSensor = env.scene.sensors[sensor_cfg.name]
    contacts = contact_sensor.data.net_forces_w_history[:, :, sensor_cfg.body_ids, :].norm(dim=-1).max(dim=1)[0] > 1.0
    asset: Articulation = env.scene[asset_cfg.name]

    cur_footvel_translated = asset.data.body_lin_vel_w[:, asset_cfg.body_ids, :] - asset.data.root_lin_vel_w[:, :].unsqueeze(1)
    footvel_in_body_frame = torch.zeros(env.num_envs, len(asset_cfg.body_ids), 3, device=env.device)
    for i in range(len(asset_cfg.body_ids)):
        footvel_in_body_frame[:, i, :] = math_utils.quat_apply_inverse(
            asset.data.root_quat_w, cur_footvel_translated[:, i, :]
        )
    foot_lateral_vel = torch.sqrt(torch.sum(torch.square(footvel_in_body_frame[:, :, :2]), dim=2)).view(
        env.num_envs, -1
    )
    reward = torch.sum(foot_lateral_vel * contacts, dim=1)
    reward *= torch.clamp(-env.scene["robot"].data.projected_gravity_b[:, 2], 0, 0.7) / 0.7
    return reward


def upward(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Reward for keeping the robot torso upright (z-axis of body aligned with world z-axis).

    This reward encourages the robot to maintain an upright posture. When the robot is
    perfectly upright, projected_gravity_b[:, 2] = -1, giving reward = 4.
    When tilted, the reward decreases.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration.

    Returns:
        Reward tensor [num_envs]. Higher values when torso is more upright.
        Range: [0, 4], with 4 being perfectly upright.
    """
    # Get the robot asset
    asset: Articulation = env.scene[asset_cfg.name]

    # projected_gravity_b[:, 2] is the z-component of gravity in body frame
    # When robot is upright: projected_gravity_b = (0, 0, -1), so [:, 2] = -1
    # reward = (1 - (-1))^2 = 4 (maximum)
    # When robot is tilted 45°: [:, 2] ≈ -0.707, reward ≈ 2.9
    # When robot is horizontal: [:, 2] ≈ 0, reward = 1
    reward = torch.square(1 - asset.data.projected_gravity_b[:, 2])

    return reward


def base_heading_to_target(
    env: ManagerBasedRLEnv,
    std: float = 0.5,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Reward for base orientation facing toward the target (navigation target).

    This reward encourages the robot to orient its body (base) toward the navigation target,
    rather than side-stepping or walking sideways. This is crucial for human-like locomotion
    where the robot should face the direction it's walking.

    Args:
        env: The environment.
        std: Standard deviation for exponential kernel.
        asset_cfg: The robot asset configuration.

    Returns:
        Reward tensor [num_envs]. Higher when base is facing the target.
        Range: [0, 1], with 1 when perfectly aligned.
    """
    # Get the robot asset
    asset: Articulation = env.scene[asset_cfg.name]

    # Get base position and orientation
    base_pos = asset.data.root_pos_w[:, :2]  # [num_envs, 2] (x, y)
    base_quat = asset.data.root_quat_w  # [num_envs, 4]

    # Get target position (navigation target, not end effector target)
    nav_target = env.command_manager.get_term("nav_target")
    target_pos = nav_target.base_target[:, :2]  # [num_envs, 2] (x, y)

    # Compute direction from base to target (in world frame, XY plane)
    to_target = target_pos - base_pos  # [num_envs, 2]
    distance = torch.norm(to_target, dim=1, keepdim=True)  # [num_envs, 1]

    # Avoid division by zero for very close targets
    to_target_normalized = torch.where(
        distance > 0.01,
        to_target / distance,
        torch.zeros_like(to_target)
    )  # [num_envs, 2]

    # Get base forward direction (in world frame, XY plane)
    # Assuming robot's forward is X-axis in body frame
    forward_body = torch.tensor([1.0, 0.0, 0.0], device=env.device).repeat(env.num_envs, 1)
    forward_world = math_utils.quat_apply(base_quat, forward_body)[:, :2]  # [num_envs, 2]
    forward_world_normalized = forward_world / torch.norm(forward_world, dim=1, keepdim=True)

    # Compute alignment (dot product in XY plane)
    # alignment = 1.0 when perfectly aligned, -1.0 when facing opposite
    alignment = torch.sum(forward_world_normalized * to_target_normalized, dim=1)  # [num_envs]

    # Convert alignment to [0, 2] range (1 when aligned, 0 when perpendicular, -1 when opposite)
    # Then use exponential reward centered at alignment=1
    reward = torch.exp(-((1.0 - alignment) / std) ** 2)

    # Don't apply reward when already at target (distance < 0.3m)
    # or when navigation is complete
    is_nav_complete = nav_target.is_navigation_complete
    reward = torch.where(is_nav_complete, torch.zeros_like(reward), reward)
    reward = torch.where(distance.squeeze(1) < 0.3, torch.zeros_like(reward), reward)

    return reward


def lateral_velocity_penalty(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """Penalize lateral (sideways) velocity to encourage forward walking.

    Prevents robot from walking sideways/crab-walking toward the target.
    Forces robot to walk in the direction it's facing.

    Args:
        env: The environment.
        asset_cfg: The robot asset configuration.

    Returns:
        Penalty value (negative for lateral movement) [num_envs].
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get robot's base orientation (yaw)
    base_quat = asset.data.root_quat_w

    # Get robot's forward direction in world frame
    forward_body = torch.tensor([1.0, 0.0, 0.0], device=env.device).repeat(env.num_envs, 1)
    forward_world = math_utils.quat_apply(base_quat, forward_body)[:, :2]  # XY only
    forward_world_normalized = forward_world / torch.norm(forward_world, dim=1, keepdim=True)

    # Get robot's lateral (right) direction in world frame
    lateral_body = torch.tensor([0.0, 1.0, 0.0], device=env.device).repeat(env.num_envs, 1)
    lateral_world = math_utils.quat_apply(base_quat, lateral_body)[:, :2]  # XY only
    lateral_world_normalized = lateral_world / torch.norm(lateral_world, dim=1, keepdim=True)

    # Get robot's velocity in world frame (XY only)
    base_vel = asset.data.root_lin_vel_w[:, :2]

    # Project velocity onto lateral axis
    lateral_velocity = torch.sum(base_vel * lateral_world_normalized, dim=1)

    # Return L2 norm (squared) as penalty
    # Higher lateral velocity = higher penalty
    penalty = lateral_velocity ** 2

    return penalty


def feet_contact_forces_balance(
    env: ManagerBasedRLEnv,
    sensor_cfg: SceneEntityCfg = SceneEntityCfg("contact_forces", body_names=".*ankle_roll_link"),
) -> torch.Tensor:
    """Reward balanced contact forces between left and right feet.

    This reward penalizes prolonged single-foot support (e.g., hopping on one foot)
    by measuring the balance between left and right foot contact forces. When forces
    are similar (both feet sharing load), reward is high. When one foot has much more
    force than the other (single-foot support), reward is low.

    This helps prevent reward hacking exploits like:
    - Single-foot hopping for better velocity tracking
    - Keeping one foot always airborne
    - Imbalanced gait patterns

    Args:
        env: The environment.
        sensor_cfg: The contact sensor configuration. Must specify body_names
                   with exactly 2 bodies (left and right feet).

    Returns:
        Reward tensor [num_envs]. Range [0, 0.5]:
        - 0.5: Perfect balance (both feet equal force)
        - 0.25: Moderate balance (one foot 3x other)
        - 0.0: Complete imbalance (one foot only)
    """
    # Get contact sensor
    contact_sensor: ContactSensor = env.scene.sensors[sensor_cfg.name]

    # Get contact forces for feet
    # Shape: [num_envs, num_bodies, 3]
    forces = contact_sensor.data.net_forces_w[:, sensor_cfg.body_ids]

    # Compute force magnitude for each foot
    # Shape: [num_envs, num_bodies]
    force_magnitudes = torch.norm(forces, dim=2)

    # Assuming body_ids has 2 bodies: [left_foot, right_foot]
    # Extract left and right foot forces
    left_force = force_magnitudes[:, 0]  # [num_envs]
    right_force = force_magnitudes[:, 1]  # [num_envs]

    # Compute total force (with small epsilon to avoid division by zero)
    total_force = left_force + right_force + 1e-6

    # Compute balance ratio: min(left, right) / total
    # This gives:
    # - 0.5 when forces are equal (perfect balance)
    # - 0.4 when one foot has 1.5x the other
    # - 0.25 when one foot has 3x the other
    # - ~0.0 when only one foot has force (single-foot support)
    balance_ratio = torch.min(left_force, right_force) / total_force

    # Return balance ratio as reward
    # Higher balance = higher reward
    return balance_ratio


def leg_joint_vel(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
    joint_names_pattern: str = ".*(hip_pitch|hip_roll|knee).*",
) -> torch.Tensor:
    """Reward leg joint velocity to encourage dynamic walking motion.

    DEPRECATED - V25 FAILURE: This linear unbounded reward caused catastrophic
    reward hacking with joint velocities reaching 30+ rad/s (violent flailing).

    DO NOT USE. See leg_joint_vel_exp() for safe saturated version.

    This reward encourages larger joint angle changes in hip and knee joints,
    promoting more human-like gait with:
    - Hip flexion/extension (hip_pitch): lifting thigh forward
    - Hip abduction/adduction (hip_roll): lateral leg movement
    - Knee flexion: bending knee during swing phase

    By rewarding joint velocities, we incentivize:
    - Longer stride length (requires larger hip_pitch motion)
    - Higher leg lift (requires larger hip_pitch and knee motion)
    - More dynamic gait (vs shuffling with minimal joint changes)

    The reward is the mean absolute velocity across selected leg joints.
    This encourages motion while being agnostic to direction.

    Args:
        env: The environment.
        asset_cfg: The articulation asset configuration.
        joint_names_pattern: Regex pattern to match leg joint names.
                            Default matches hip_pitch, hip_roll, knee joints.

    Returns:
        Reward tensor [num_envs]. Higher values for more dynamic leg motion.
        Typical range: [0.0, 5.0] rad/s (0 = static, 5+ = very dynamic)

    Example:
        Small shuffle steps: ~0.5 rad/s (low reward)
        Normal human gait: ~2.0 rad/s (medium reward)
        High-knee marching: ~4.0 rad/s (high reward)
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get all joint names
    joint_names = asset.data.joint_names

    # Find indices of leg joints matching pattern
    import re
    pattern = re.compile(joint_names_pattern)
    leg_joint_indices = [i for i, name in enumerate(joint_names) if pattern.match(name)]

    if not leg_joint_indices:
        raise ValueError(
            f"No joints matched pattern '{joint_names_pattern}'. "
            f"Available joints: {joint_names}"
        )

    # Get joint velocities: [num_envs, num_joints]
    joint_vel = asset.data.joint_vel

    # Extract leg joint velocities: [num_envs, num_leg_joints]
    leg_joint_vel = joint_vel[:, leg_joint_indices]

    # Compute mean absolute velocity across leg joints
    # Using abs() to encourage motion in any direction
    mean_abs_vel = torch.mean(torch.abs(leg_joint_vel), dim=1)

    return mean_abs_vel


def leg_joint_vel_exp(
    env: ManagerBasedRLEnv,
    target_velocity: float = 2.5,
    std: float = 1.5,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
    joint_names_pattern: str = ".*(hip_pitch|hip_roll|knee).*",
) -> torch.Tensor:
    """Reward leg joint velocity with exponential saturation (SAFE version).

    This is the CORRECTED version of leg_joint_vel that prevents reward hacking
    by using exponential saturation instead of unbounded linear scaling.

    Key differences from leg_joint_vel():
    1. Has target velocity (reward peak at target, not unbounded)
    2. Uses exponential decay away from target
    3. Maximum reward = 1.0 (saturated, cannot explode)
    4. Penalizes both too-slow AND too-fast motions

    Why this is safe:
    - V25 failure: linear reward → robot flails at 30 rad/s → 30+ reward
    - V27 design: exp reward → robot flails at 30 rad/s → ~0.0 reward
    - Reward saturates at target_velocity, cannot be exploited

    Human walking characteristics:
    - Hip pitch: 2-4 rad/s during normal walking
    - Knee: 3-5 rad/s during swing phase
    - Average across all leg joints: ~2.5 rad/s

    Current robot (V24):
    - Small shuffle steps: ~0.5 rad/s (low motion)
    - Needs to increase to human range

    Args:
        env: The environment.
        target_velocity: Target joint velocity in rad/s. Default 2.5 (human walking).
        std: Standard deviation for exponential. Controls reward width.
        asset_cfg: The articulation asset configuration.
        joint_names_pattern: Regex pattern to match leg joints.

    Returns:
        Reward tensor [num_envs]. Range [0, 1]:
        - 0.0: Very far from target (too slow or too fast)
        - 1.0: At target velocity (optimal)

    Example with target=2.5, std=1.5:
        joint_vel = 0.0 rad/s (static): exp(-2.5/1.5) = 0.19
        joint_vel = 0.5 rad/s (shuffle): exp(-2.0/1.5) = 0.26
        joint_vel = 1.5 rad/s (better): exp(-1.0/1.5) = 0.51
        joint_vel = 2.5 rad/s (target): exp(0) = 1.0 ✓
        joint_vel = 4.0 rad/s (fast): exp(-1.5/1.5) = 0.37
        joint_vel = 10.0 rad/s (flailing): exp(-7.5/1.5) = 0.01
        joint_vel = 30.0 rad/s (violent): exp(-27.5/1.5) = 0.0

    Clear incentive: move toward 2.5 rad/s, but NO incentive to flail!
    """
    asset: Articulation = env.scene[asset_cfg.name]

    # Get all joint names
    joint_names = asset.data.joint_names

    # Find indices of leg joints matching pattern
    import re
    pattern = re.compile(joint_names_pattern)
    leg_joint_indices = [i for i, name in enumerate(joint_names) if pattern.match(name)]

    if not leg_joint_indices:
        raise ValueError(
            f"No joints matched pattern '{joint_names_pattern}'. "
            f"Available joints: {joint_names}"
        )

    # Get joint velocities: [num_envs, num_joints]
    joint_vel = asset.data.joint_vel

    # Extract leg joint velocities: [num_envs, num_leg_joints]
    leg_joint_vel = joint_vel[:, leg_joint_indices]

    # Compute mean absolute velocity across leg joints
    mean_abs_vel = torch.mean(torch.abs(leg_joint_vel), dim=1)

    # Compute exponential reward centered at target_velocity
    # reward = exp(-|actual - target| / std)
    # - At target: reward = 1.0
    # - Far from target (either too slow or too fast): reward → 0
    velocity_error = torch.abs(mean_abs_vel - target_velocity)
    reward = torch.exp(-velocity_error / std)

    return reward
