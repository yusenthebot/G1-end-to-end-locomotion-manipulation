# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Unitree G1 navigation and manipulation environment configuration."""

from isaaclab.utils import configclass

from manipulation.nav_manip_env_cfg import NavManipEnvCfg

# Import G1 configuration from Isaac Lab Official
from isaaclab_assets import G1_MINIMAL_CFG


@configclass
class UnitreeG1NavManipEnvCfg(NavManipEnvCfg):
    """Configuration for Unitree G1 navigation and manipulation on rough terrain."""

    # Robot-specific settings (Isaac Lab G1_MINIMAL_CFG)
    base_link_name = "torso_link"
    foot_link_name = ".*_ankle_roll_link"
    ee_body_name = "right_palm_link"  # Isaac Lab standard (not right_rubber_hand)

    def __post_init__(self):
        # Call parent post init
        super().__post_init__()

        # ------------------------------Scene------------------------------
        # Set G1 robot (Isaac Lab Official)
        self.scene.robot = G1_MINIMAL_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
        self.scene.height_scanner.prim_path = "{ENV_REGEX_NS}/Robot/" + self.base_link_name

        # ------------------------------Commands------------------------------
        # Update command parameters for G1
        self.commands.nav_target.arm_reach_offset = 0.5  # G1's approximate arm reach

        # ------------------------------Observations------------------------------
        # Update observation scales for G1
        self.observations.policy.base_lin_vel.scale = 2.0
        self.observations.policy.base_ang_vel.scale = 0.25
        self.observations.policy.joint_vel.scale = 0.05

        # Update EE body name in observations
        self.observations.policy.distance_to_target.params["ee_body_name"] = self.ee_body_name
        self.observations.policy.ee_pos_b.params["ee_body_name"] = self.ee_body_name
        self.observations.policy.ee_quat_b.params["ee_body_name"] = self.ee_body_name
        self.observations.policy.ee_lin_vel.params["ee_body_name"] = self.ee_body_name

        # ------------------------------Actions------------------------------
        # Use Isaac Lab standard action scale
        self.actions.joint_pos.scale = 0.5  # Isaac Lab standard
        self.actions.joint_pos.clip = {".*": (-100.0, 100.0)}

        # ------------------------------Events------------------------------
        # Update event body names for G1
        self.events.randomize_com_positions.params["asset_cfg"].body_names = [self.base_link_name]
        self.events.randomize_reset_base.params["pose_range"]["yaw"] = (-3.14, 3.14)

        # ------------------------------Rewards------------------------------
        # Update EE body name in rewards
        self.rewards.reach_target_pos.params["ee_body_name"] = self.ee_body_name
        self.rewards.reach_target_ori.params["ee_body_name"] = self.ee_body_name
        self.rewards.contact_success.params["ee_body_name"] = self.ee_body_name
        self.rewards.ee_vel_penalty_near_target.params["ee_body_name"] = self.ee_body_name

        # Adjust reward weights for G1
        self.rewards.reach_target_pos.weight = 5.0
        self.rewards.reach_target_ori.weight = 2.0
        self.rewards.contact_success.weight = 10.0
        self.rewards.nav_vel_tracking.weight = 2.0  # Lower during manipulation training
        self.rewards.base_stability.weight = 1.0
        self.rewards.flat_orientation.weight = -0.5  # Penalty for non-flat orientation

        # Penalties
        self.rewards.is_terminated.weight = -200.0
        self.rewards.joint_torques_l2.weight = -1.5e-6
        self.rewards.joint_acc_l2.weight = -1.0e-7
        self.rewards.action_rate_l2.weight = -0.01
        self.rewards.ee_vel_penalty_near_target.weight = -0.5
        self.rewards.arm_joint_limits.weight = -2.0

        # ------------------------------Terminations------------------------------
        # Update termination body names for G1
        self.terminations.illegal_contact.params["sensor_cfg"].body_names = [self.base_link_name]

        # Update EE body name in terminations
        self.terminations.manipulation_success.params["ee_body_name"] = self.ee_body_name
        self.terminations.target_out_of_reach.params["ee_body_name"] = self.ee_body_name

        # Adjust termination thresholds
        self.terminations.manipulation_success.params["distance_threshold"] = 0.05  # 5cm
        self.terminations.manipulation_success.params["hold_time"] = 1.0  # 1 second
        self.terminations.manipulation_timeout.params["timeout"] = 15.0  # 15 seconds
        self.terminations.target_out_of_reach.params["max_distance"] = 1.0  # 1 meter
