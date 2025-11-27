# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Flat terrain configuration for G1 navigation and manipulation - FIXED VERSION."""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.rough_env_cfg import UnitreeG1NavManipEnvCfg


@configclass
class UnitreeG1NavManipFlatEnvCfg(UnitreeG1NavManipEnvCfg):
    """Configuration for G1 nav+manip on FLAT terrain with WORKING locomotion rewards."""

    def __post_init__(self):
        # Call parent post_init
        super().__post_init__()

        # Change terrain to flat
        self.scene.terrain.terrain_type = "plane"
        self.scene.terrain.terrain_generator = None

        # ===================================================================
        # CRITICAL FIX: Use proven locomotion rewards from robot_lab
        # ===================================================================

        # --- Remove broken manipulation rewards during navigation ---
        # The robot was getting +0.87 from reach_target_ori while standing still
        # This prevented it from learning to walk
        self.rewards.reach_target_ori.weight = 0.0  # Disable during nav
        self.rewards.contact_success.weight = 0.0   # Disable during nav
        self.rewards.base_stability.weight = 0.0    # Disable during nav

        # --- Core locomotion rewards (from successful robot_lab G1) ---
        # Primary goal: track velocity commands
        self.rewards.nav_vel_tracking.weight = 3.0

        # Stability and posture
        self.rewards.flat_orientation.weight = -0.5  # Stronger penalty

        # Add missing critical reward: angular velocity penalty (roll/pitch)
        self.rewards.ang_vel_xy_l2 = RewTerm(
            func=isaaclab_mdp.ang_vel_xy_l2,
            weight=-0.1,
        )


        # --- Joint penalties (keep joints near default) ---
        # Arms should hang naturally during navigation
        self.rewards.joint_deviation_arms = RewTerm(
            func=isaaclab_mdp.joint_deviation_l1,
            weight=-0.2,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*_shoulder_.*|.*_elbow_.*")},
        )

        # Torso/waist should stay centered
        self.rewards.joint_deviation_torso = RewTerm(
            func=isaaclab_mdp.joint_deviation_l1,
            weight=-0.1,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names="waist_yaw_joint")},
        )

        # --- Action smoothness ---
        self.rewards.action_rate_l2.weight = -0.01
        self.rewards.joint_torques_l2.weight = -2e-6
        self.rewards.joint_acc_l2.weight = -1e-7

        # --- Leg-specific penalties ---
        # Apply torque penalty to legs
        self.rewards.leg_torques = RewTerm(
            func=isaaclab_mdp.joint_torques_l2,
            weight=-2e-6,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*_hip_.*|.*_knee_.*|.*_ankle_.*")},
        )

        # --- Foot contact rewards (CRITICAL for walking) ---
        # Reward feet air time (encourages lifting feet)
        self.rewards.feet_air_time = RewTerm(
            func=manip_mdp.feet_air_time,
            weight=0.5,  # Important!
            params={
                "command_name": "nav_target",
                "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_ankle_roll_link"),
                "threshold": 0.4,
            },
        )

        # Penalize foot sliding
        self.rewards.feet_slide = RewTerm(
            func=manip_mdp.feet_slide,
            weight=-0.3,
            params={
                "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_ankle_roll_link"),
                "asset_cfg": SceneEntityCfg("robot", body_names=".*_ankle_roll_link"),
            },
        )

        # --- Terminal penalty ---
        self.rewards.is_terminated.weight = -200.0

        # ===================================================================
        # Episode timeout (longer for far targets)
        # ===================================================================
        self.episode_length_s = 60.0

        print("[INFO] Loaded UnitreeG1NavManipFlatEnvCfg with WORKING locomotion rewards")
        print("[INFO] - Disabled manipulation rewards during navigation")
        print("[INFO] - Added feet_air_time, feet_slide, ang_vel_xy")
        print("[INFO] - Added joint_deviation for arms and torso")
        print("[INFO] - Episode length: 60 seconds")

        # ===================================================================
        # CURRICULUM: Start with easier targets
        # ===================================================================
        # Phase 1 (0-500 iter): Learn to stand and walk short distances
        # Start with MUCH closer targets: 0.5-2.0 meters (not 5-10!)
        # Slower speed: 0.3 m/s (not 0.8!)
        self.commands.nav_target.target_radius_range = (0.5, 2.0)  # Close targets
        self.commands.nav_target.max_linear_vel = 0.3  # Slow speed
        self.commands.nav_target.max_angular_vel = 0.5  # Slow turning

        print("[INFO] === CURRICULUM PHASE 1 (EASY) ===")
        print("[INFO] - Target distance: 0.5-2.0 meters (learning to stand/walk)")
        print("[INFO] - Max speed: 0.3 m/s (slow and stable)")
        print("[INFO] - This will help robot learn balance first!")
        print("[INFO] - After robot can walk, manually increase to 5-10m")
