# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V3 CONFIG - Based on robot_lab G1 (PROVEN WORKING)

ROOT CAUSE OF V1/V2 FAILURES:
=============================
1. REWARD HACKING: Policy learned to exploit combined nav_vel_tracking reward
   - V1/V2 used single nav_vel_tracking (weight 3.0-5.0)
   - Correct: Separate track_lin_vel_xy_exp (3.0) + track_ang_vel_z_exp (3.0)

2. WRONG JOINT PENALTIES: Applied torques/acc to ALL joints including arms
   - V1/V2 penalized all 29 joints equally
   - Correct: Only penalize locomotion joints (hip, knee, ankle)
   - Arms need freedom for balance!

3. WEAK ORIENTATION PENALTY: flat_orientation_l2 was -0.2, should be -1.0
   - Robot learned to move while tilted because orientation penalty too weak

4. MISSING JOINT DEVIATIONS: Didn't penalize non-locomotion joints staying at default
   - Hip yaw/roll, arms, torso should stay near default during locomotion
   - V1/V2 only added these partially in post_init

SOLUTION: Use robot_lab's exact reward structure (tested and working)
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

# Import velocity tracking functions from isaaclab_tasks
from isaaclab_tasks.manager_based.locomotion.velocity.mdp import (
    track_lin_vel_xy_yaw_frame_exp,
    track_ang_vel_z_world_exp,
)

from manipulation.config.g1.rough_env_cfg import UnitreeG1NavManipEnvCfg


@configclass
class UnitreeG1NavManipFlatEnvCfg_V3(UnitreeG1NavManipEnvCfg):
    """V3 CONFIG - Based on robot_lab G1 velocity tracking (PROVEN WORKING).

    This config fixes the reward hacking problem by:
    1. Using separate lin/ang velocity tracking (not combined)
    2. Applying joint penalties ONLY to locomotion joints
    3. Using stronger flat_orientation penalty (-1.0 not -0.2)
    4. Adding proper joint deviation penalties for non-locomotion joints
    """

    def __post_init__(self):
        # Call parent post_init
        super().__post_init__()

        # ===================================================================
        # SCENE: Flat terrain
        # ===================================================================
        self.scene.terrain.terrain_type = "plane"
        self.scene.terrain.terrain_generator = None

        # ===================================================================
        # EPISODE LENGTH: 30s (increased to give more time for navigation)
        # ===================================================================
        self.episode_length_s = 30.0

        # ===================================================================
        # CRITICAL FIX 1: Replace combined nav_vel_tracking with SEPARATE rewards
        # ===================================================================
        # Remove our custom combined reward (if it exists)
        if hasattr(self.rewards, 'nav_vel_tracking'):
            self.rewards.nav_vel_tracking = None

        # Add separate lin/ang tracking (robot_lab style)
        # These use different functions and reward both separately
        # NOTE: Our command is "nav_target" not "base_velocity"
        self.rewards.track_lin_vel_xy_exp = RewTerm(
            func=track_lin_vel_xy_yaw_frame_exp,
            weight=3.0,
            params={"command_name": "nav_target", "std": 0.5},
        )

        self.rewards.track_ang_vel_z_exp = RewTerm(
            func=track_ang_vel_z_world_exp,
            weight=3.0,
            params={"command_name": "nav_target", "std": 0.5},
        )

        # ===================================================================
        # CRITICAL FIX 2: Apply joint penalties ONLY to locomotion joints
        # ===================================================================
        # Joint torques: ONLY hip, knee, ankle (NOT arms, NOT fingers)
        self.rewards.joint_torques_l2.weight = -1.5e-7
        self.rewards.joint_torques_l2.params["asset_cfg"] = SceneEntityCfg(
            "robot", joint_names=[".*_hip_.*", ".*_knee_joint", ".*_ankle_.*"]
        )

        # Joint acceleration: ONLY hip, knee (NOT ankle, NOT arms)
        self.rewards.joint_acc_l2.weight = -1.25e-7
        self.rewards.joint_acc_l2.params["asset_cfg"] = SceneEntityCfg(
            "robot", joint_names=[".*_hip_.*", ".*_knee_joint"]
        )

        # ===================================================================
        # CRITICAL FIX 3: Stronger flat orientation penalty
        # ===================================================================
        self.rewards.flat_orientation.weight = -1.0  # Was -0.2 in V2!

        # ===================================================================
        # CRITICAL FIX 4: Add joint deviation penalties (robot_lab style)
        # ===================================================================
        # Keep hip yaw/roll at default (not used for walking)
        self.rewards.joint_deviation_hip = RewTerm(
            func=isaaclab_mdp.joint_deviation_l1,
            weight=-0.1,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names=[".*_hip_yaw_joint", ".*_hip_roll_joint"])},
        )

        # Keep arms at default during locomotion (reduced penalty to allow arm swing)
        # G1 has: shoulder_pitch/roll/yaw, elbow_joint, wrist_roll/pitch/yaw
        if hasattr(self.rewards, 'joint_deviation_arms'):
            self.rewards.joint_deviation_arms.weight = -0.05  # Reduced from -0.1
        else:
            self.rewards.joint_deviation_arms = RewTerm(
                func=isaaclab_mdp.joint_deviation_l1,
                weight=-0.05,  # Reduced from -0.1
                params={
                    "asset_cfg": SceneEntityCfg(
                        "robot",
                        joint_names=[
                            ".*_shoulder_pitch_joint",
                            ".*_shoulder_roll_joint",
                            ".*_shoulder_yaw_joint",
                            ".*_elbow_joint",  # G1 uses _elbow_joint not _elbow_pitch_joint
                            ".*_wrist_.*",     # Include all wrist joints
                        ],
                    )
                },
            )

        # Keep torso (waist yaw) at default (reduced penalty)
        if hasattr(self.rewards, 'joint_deviation_torso'):
            self.rewards.joint_deviation_torso.weight = -0.05  # Reduced from -0.1
        else:
            self.rewards.joint_deviation_torso = RewTerm(
                func=isaaclab_mdp.joint_deviation_l1,
                weight=-0.05,  # Reduced from -0.1
                params={"asset_cfg": SceneEntityCfg("robot", joint_names="waist_yaw_joint")},
            )

        # ===================================================================
        # Additional penalties from robot_lab
        # ===================================================================
        # Penalize joint position limits (especially ankles)
        if hasattr(self.rewards, 'joint_pos_limits'):
            self.rewards.joint_pos_limits.weight = -0.5

        # Angular velocity xy (roll/pitch rates)
        if hasattr(self.rewards, 'ang_vel_xy'):
            self.rewards.ang_vel_xy.weight = -0.1

        # ===================================================================
        # Action penalties (reduced to allow faster response)
        # ===================================================================
        self.rewards.action_rate_l2.weight = -0.0025  # Reduced from -0.005

        # ===================================================================
        # Foot contact rewards (robot_lab level)
        # ===================================================================
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 0.25
            self.rewards.feet_air_time.params["threshold"] = 0.4

        if hasattr(self.rewards, 'feet_slide'):
            self.rewards.feet_slide.weight = -0.2

        # ===================================================================
        # Upward reward (keep torso upright)
        # ===================================================================
        if not hasattr(self.rewards, 'upward'):
            self.rewards.upward = RewTerm(
                func=manip_mdp.upward,
                weight=1.0,
            )

        # ===================================================================
        # CRITICAL FIX: Add missing stability penalties
        # ===================================================================
        # Angular velocity xy (roll/pitch rates) - prevents wobbling
        if not hasattr(self.rewards, 'ang_vel_xy'):
            self.rewards.ang_vel_xy = RewTerm(
                func=isaaclab_mdp.ang_vel_xy_l2,
                weight=-0.1,
            )

        # Linear velocity z (jumping/falling) - prevents jumping
        if not hasattr(self.rewards, 'lin_vel_z'):
            self.rewards.lin_vel_z = RewTerm(
                func=isaaclab_mdp.lin_vel_z_l2,
                weight=-2.0,  # Strong penalty for vertical movement
            )

        # ===================================================================
        # Terminal penalty
        # ===================================================================
        self.rewards.is_terminated.weight = -200.0

        # ===================================================================
        # Disable manipulation rewards during navigation phase
        # ===================================================================
        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.weight = 0.0
        if hasattr(self.rewards, 'reach_target_ori'):
            self.rewards.reach_target_ori.weight = 0.0
        if hasattr(self.rewards, 'contact_success'):
            self.rewards.contact_success.weight = 0.0
        if hasattr(self.rewards, 'base_stability'):
            self.rewards.base_stability.weight = 0.0
        if hasattr(self.rewards, 'ee_vel_penalty_near_target'):
            self.rewards.ee_vel_penalty_near_target.weight = 0.0

        # ===================================================================
        # CURRICULUM: Phase 1 (Learn to walk - adjusted for better learning)
        # ===================================================================
        self.commands.nav_target.target_radius_range = (0.5, 2.0)  # Easier targets (closer)
        self.commands.nav_target.max_linear_vel = 0.8  # Increased from 0.3 m/s
        self.commands.nav_target.max_angular_vel = 1.0  # Increased from 0.3 rad/s

        print("\n" + "="*70)
        print("V3 CONFIG LOADED - PLAY MODE FIX")
        print("="*70)
        print("Critical fixes from V1/V2:")
        print("  1. ✅ SEPARATED velocity tracking:")
        print("       - track_lin_vel_xy_exp: 3.0")
        print("       - track_ang_vel_z_exp: 3.0")
        print("")
        print("  2. ✅ Joint penalties ONLY on locomotion joints:")
        print("       - joint_torques_l2: hip/knee/ankle only")
        print("       - joint_acc_l2: hip/knee only")
        print("")
        print("  3. ✅ Stronger orientation penalty: -1.0")
        print("")
        print("  4. ✅ Added joint deviations (REDUCED for play mode):")
        print("       - hip: -0.1, arms/torso: -0.05 (was -0.1)")
        print("")
        print("  5. ✅ Added missing penalties:")
        print("       - ang_vel_xy_l2: -0.1 (roll/pitch rates)")
        print("       - lin_vel_z_l2: -2.0 (vertical movement)")
        print("")
        print("  6. ✅ CRITICAL: velocity_commands observation added!")
        print("       - Policy can now see what velocity to track")
        print("")
        print("  7. ✅ NEW: Play mode distribution mismatch fix:")
        print("       - Increased speed: 0.8 m/s (was 0.3)")
        print("       - Reduced action_rate penalty: -0.0025 (was -0.005)")
        print("       - Easier targets: 0.5-2.0m (was 1.0-3.0m)")
        print("       - Longer episodes: 30s (was 20s)")
        print("")
        print("Curriculum Phase 1 (Optimized for Play Mode):")
        print("  - Target distance: 0.5-2.0m (easier)")
        print("  - Max speed: 0.8 m/s (realistic)")
        print("  - Episode: 30s (more time)")
        print("="*70)
