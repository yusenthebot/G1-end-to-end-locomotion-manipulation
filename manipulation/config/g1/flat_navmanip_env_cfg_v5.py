# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V5 CONFIG - FULL NAVIGATION + MANIPULATION TASK

ULTRATHINK DESIGN PHILOSOPHY:
==============================
"Hierarchical Task Decomposition with Phase-Aware Rewards"

TASK: Walk 5-10m to target, then touch target with end effector

KEY DESIGN DECISIONS:
====================
1. Keep V4's proven locomotion stability parameters
2. Add long-distance navigation (5-10m vs V4's 0.5-2.5m)
3. Enable manipulation rewards with MODERATE weights (not too strong)
4. CRITICAL: Reduce joint_deviation_arms to -0.05 (allow arm movement)
5. Natural phase separation: manipulation rewards distance-based
   - Robot 8m away during nav → manip reward ≈ 0
   - Robot close after nav → manip reward activates

RISK MITIGATION:
===============
- If locomotion breaks → increase joint_deviation_arms back to -0.07
- If nav completion 0% → relax position_tolerance to 0.5m
- If robot ignores manip → increase reach_target_pos to 4.0

CONFIDENCE: 75% this will work without major tuning
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

# Import velocity tracking functions
from isaaclab_tasks.manager_based.locomotion.velocity.mdp import (
    track_lin_vel_xy_yaw_frame_exp,
    track_ang_vel_z_world_exp,
)

from manipulation.config.g1.rough_env_cfg import UnitreeG1NavManipEnvCfg


@configclass
class UnitreeG1NavManipFlatEnvCfg_V5(UnitreeG1NavManipEnvCfg):
    """V5 CONFIG - Full Navigation (5-10m) + Manipulation Task.

    Based on V4's proven locomotion stability, extended for long-distance
    navigation and end effector manipulation.

    Key Changes from V4:
    1. target_radius: (0.5, 2.5) → (5.0, 10.0) meters
    2. Manipulation rewards: ENABLED with moderate weights
    3. joint_deviation_arms: -0.1 → -0.05 (allow arm movement)
    4. episode_length: 30s → 45s (more time for long navigation)
    5. Manipulation terminations: RE-ENABLED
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
        # EPISODE LENGTH: 45s (longer for 10m navigation + manipulation)
        # ===================================================================
        self.episode_length_s = 45.0

        # ===================================================================
        # VELOCITY TRACKING REWARDS (keep V4's proven values)
        # ===================================================================
        # Remove any existing combined nav_vel_tracking
        if hasattr(self.rewards, 'nav_vel_tracking'):
            self.rewards.nav_vel_tracking = None

        # Add separate lin/ang tracking
        self.rewards.track_lin_vel_xy_exp = RewTerm(
            func=track_lin_vel_xy_yaw_frame_exp,
            weight=3.0,  # Keep V4's proven value
            params={"command_name": "nav_target", "std": 0.5},
        )

        self.rewards.track_ang_vel_z_exp = RewTerm(
            func=track_ang_vel_z_world_exp,
            weight=3.0,  # Keep V4's proven value
            params={"command_name": "nav_target", "std": 0.5},
        )

        # ===================================================================
        # JOINT PENALTIES - Locomotion only (keep V4 values)
        # ===================================================================
        self.rewards.joint_torques_l2.weight = -1.5e-7
        self.rewards.joint_torques_l2.params["asset_cfg"] = SceneEntityCfg(
            "robot", joint_names=[".*_hip_.*", ".*_knee_joint", ".*_ankle_.*"]
        )

        self.rewards.joint_acc_l2.weight = -1.25e-7
        self.rewards.joint_acc_l2.params["asset_cfg"] = SceneEntityCfg(
            "robot", joint_names=[".*_hip_.*", ".*_knee_joint"]
        )

        # ===================================================================
        # STABILITY REWARDS (keep V4's proven values)
        # ===================================================================
        self.rewards.flat_orientation.weight = -1.0

        if not hasattr(self.rewards, 'ang_vel_xy'):
            self.rewards.ang_vel_xy = RewTerm(
                func=isaaclab_mdp.ang_vel_xy_l2,
                weight=-0.1,
            )

        if not hasattr(self.rewards, 'upward'):
            self.rewards.upward = RewTerm(
                func=manip_mdp.upward,
                weight=1.0,
            )

        # Disable lin_vel_z constraint
        if hasattr(self.rewards, 'lin_vel_z'):
            self.rewards.lin_vel_z = None

        # ===================================================================
        # JOINT DEVIATION PENALTIES - CRITICAL CHANGES
        # ===================================================================
        # Hip: Keep at -0.1
        self.rewards.joint_deviation_hip = RewTerm(
            func=isaaclab_mdp.joint_deviation_l1,
            weight=-0.1,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names=[".*_hip_yaw_joint", ".*_hip_roll_joint"])},
        )

        # Arms: REDUCE to -0.05 to allow manipulation
        # CRITICAL: This is the key change from V4
        # V4: -0.1 (keep arms at default during nav-only)
        # V5: -0.05 (allow arm movement for reaching target)
        # If locomotion breaks, increase back to -0.07 or -0.08
        if hasattr(self.rewards, 'joint_deviation_arms'):
            self.rewards.joint_deviation_arms.weight = -0.05  # CHANGED from -0.1
        else:
            self.rewards.joint_deviation_arms = RewTerm(
                func=isaaclab_mdp.joint_deviation_l1,
                weight=-0.05,  # CRITICAL: Allow arm movement
                params={
                    "asset_cfg": SceneEntityCfg(
                        "robot",
                        joint_names=[
                            ".*_shoulder_pitch_joint",
                            ".*_shoulder_roll_joint",
                            ".*_shoulder_yaw_joint",
                            ".*_elbow_pitch_joint",
                            ".*_elbow_roll_joint",
                        ],
                    )
                },
            )

        # Torso: Keep at -0.1 (stability)
        if hasattr(self.rewards, 'joint_deviation_torso'):
            self.rewards.joint_deviation_torso.weight = -0.1
        else:
            self.rewards.joint_deviation_torso = RewTerm(
                func=isaaclab_mdp.joint_deviation_l1,
                weight=-0.1,
                params={"asset_cfg": SceneEntityCfg("robot", joint_names="torso_joint")},
            )

        # ===================================================================
        # ACTION PENALTIES (keep V4's proven value)
        # ===================================================================
        self.rewards.action_rate_l2.weight = -0.005

        # ===================================================================
        # FEET REWARDS (keep V4 values)
        # ===================================================================
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 0.25
            self.rewards.feet_air_time.params["threshold"] = 0.4

        if hasattr(self.rewards, 'feet_slide'):
            self.rewards.feet_slide.weight = -0.2

        # ===================================================================
        # JOINT LIMITS
        # ===================================================================
        if hasattr(self.rewards, 'joint_pos_limits'):
            self.rewards.joint_pos_limits.weight = -0.5

        # ===================================================================
        # TERMINATION
        # ===================================================================
        self.rewards.is_terminated.weight = -200.0

        # ===================================================================
        # ENABLE MANIPULATION REWARDS - MODERATE WEIGHTS
        # ===================================================================
        # CRITICAL: These are DISTANCE-BASED (exponential decay)
        # When robot is far (5-10m), these rewards ≈ 0
        # Only contribute when robot gets close after navigation
        # This creates natural phase separation without explicit conditioning

        # Reaching target position
        # rough_env_cfg original: 5.0
        # V5: 2.0 (reduced to not dominate navigation rewards)
        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.weight = 2.0  # ENABLED (was 0.0 in V4)
        else:
            self.rewards.reach_target_pos = RewTerm(
                func=manip_mdp.reach_target_position_exp,
                weight=2.0,
                params={"std": 0.1, "ee_body_name": self.ee_body_name},
            )

        # Reaching target orientation
        # rough_env_cfg original: 2.0
        # V5: 1.0 (reduced)
        if hasattr(self.rewards, 'reach_target_ori'):
            self.rewards.reach_target_ori.weight = 1.0  # ENABLED (was 0.0 in V4)
        else:
            self.rewards.reach_target_ori = RewTerm(
                func=manip_mdp.reach_target_orientation_exp,
                weight=1.0,
                params={"std": 0.2, "ee_body_name": self.ee_body_name},
            )

        # Contact success bonus
        # rough_env_cfg original: 10.0
        # V5: 5.0 (moderate bonus for touching target)
        if hasattr(self.rewards, 'contact_success'):
            self.rewards.contact_success.weight = 5.0  # ENABLED (was 0.0 in V4)
        else:
            self.rewards.contact_success = RewTerm(
                func=manip_mdp.contact_success_bonus,
                weight=5.0,
                params={
                    "distance_threshold": 0.05,
                    "force_threshold": 0.5,
                    "ee_body_name": self.ee_body_name,
                },
            )

        # Base stability during manipulation
        # rough_env_cfg original: 1.0
        # V5: 0.5 (gentle encouragement, not strict)
        if hasattr(self.rewards, 'base_stability'):
            self.rewards.base_stability.weight = 0.5  # ENABLED (was 0.0 in V4)
        else:
            self.rewards.base_stability = RewTerm(
                func=manip_mdp.base_stability_exp,
                weight=0.5,
                params={"std": 0.2},
            )

        # EE velocity penalty near target
        # rough_env_cfg original: -0.5
        # V5: -0.2 (gentle penalty)
        if hasattr(self.rewards, 'ee_vel_penalty_near_target'):
            self.rewards.ee_vel_penalty_near_target.weight = -0.2  # ENABLED (was 0.0 in V4)
        else:
            self.rewards.ee_vel_penalty_near_target = RewTerm(
                func=manip_mdp.ee_velocity_penalty_near_target,
                weight=-0.2,
                params={
                    "distance_threshold": 0.3,
                    "ee_body_name": self.ee_body_name,
                },
            )

        # ===================================================================
        # RE-ENABLE MANIPULATION TERMINATIONS
        # ===================================================================
        # V4 disabled these for navigation-only training
        # V5 re-enables them for full task

        # Manipulation timeout (after navigation complete)
        # rough_env_cfg: 15.0s
        # V5: 20.0s (more time for complex manipulation)
        if hasattr(self.terminations, 'manipulation_timeout'):
            if self.terminations.manipulation_timeout is None:
                self.terminations.manipulation_timeout = DoneTerm(
                    func=manip_mdp.manipulation_timeout,
                    params={"timeout": 20.0},
                )
            else:
                self.terminations.manipulation_timeout.params["timeout"] = 20.0

        # Manipulation success
        if hasattr(self.terminations, 'manipulation_success'):
            if self.terminations.manipulation_success is None:
                self.terminations.manipulation_success = DoneTerm(
                    func=manip_mdp.manipulation_success,
                    params={
                        "distance_threshold": 0.05,
                        "hold_time": 1.0,
                        "ee_body_name": self.ee_body_name,
                    },
                )

        # Target out of reach
        if hasattr(self.terminations, 'target_out_of_reach'):
            if self.terminations.target_out_of_reach is None:
                self.terminations.target_out_of_reach = DoneTerm(
                    func=manip_mdp.target_out_of_reach,
                    params={
                        "max_distance": 1.0,
                        "ee_body_name": self.ee_body_name,
                    },
                )

        # ===================================================================
        # CURRICULUM - LONG DISTANCE NAVIGATION
        # ===================================================================
        # V4: (0.5, 2.5)m
        # V5: (5.0, 10.0)m (user requirement)
        self.commands.nav_target.target_radius_range = (5.0, 10.0)

        # Relaxed navigation tolerance for long-distance
        # V4: 0.15m (strict for short distance)
        # V5: 0.3m (relaxed, can increase to 0.5m if nav_completion stays 0%)
        self.commands.nav_target.position_tolerance = 0.3

        # Keep V4's proven speed limits
        self.commands.nav_target.max_linear_vel = 1.0
        self.commands.nav_target.max_angular_vel = 1.0

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V5 CONFIG - FULL NAVIGATION + MANIPULATION TASK")
        print("="*80)
        print("")
        print("🎯 TASK:")
        print("   1. Walk 5-10 meters to target")
        print("   2. Touch target with end effector")
        print("")
        print("🏗️  ARCHITECTURE:")
        print("   Base: V4's proven locomotion stability")
        print("   Extension: Long-distance nav + manipulation")
        print("   Phase Separation: Distance-based (natural)")
        print("")
        print("📈 KEY CHANGES FROM V4:")
        print("   1. ✅ target_radius: (0.5, 2.5) → (5.0, 10.0) meters")
        print("   2. ✅ episode_length: 30s → 45s")
        print("   3. ✅ position_tolerance: 0.15 → 0.3m (relaxed for long nav)")
        print("   4. 🔧 joint_deviation_arms: -0.1 → -0.05 (allow arm movement)")
        print("   5. ✅ Manipulation rewards: ENABLED (moderate weights)")
        print("   6. ✅ Manipulation terminations: RE-ENABLED")
        print("")
        print("🎯 REWARD STRUCTURE:")
        print("   Navigation (always active):")
        print("     - track_lin_vel_xy_exp: 3.0")
        print("     - track_ang_vel_z_exp: 3.0")
        print("   Stability (always active):")
        print("     - flat_orientation: -1.0")
        print("     - ang_vel_xy: -0.1")
        print("     - upward: 1.0")
        print("   Joint Deviations:")
        print("     - hip: -0.1")
        print("     - arms: -0.05 (REDUCED - allow movement)")
        print("     - torso: -0.1")
        print("   Manipulation (distance-based):")
        print("     - reach_target_pos: 2.0")
        print("     - reach_target_ori: 1.0")
        print("     - contact_success: 5.0")
        print("     - base_stability: 0.5")
        print("     - ee_vel_penalty: -0.2")
        print("")
        print("⚠️  CRITICAL PARAMETER:")
        print("   joint_deviation_arms = -0.05")
        print("   - If locomotion breaks → increase to -0.07")
        print("   - If can't reach target → decrease to -0.03")
        print("")
        print("📊 EXPECTED OUTCOMES:")
        print("   Iter 0-500: Learning long-distance navigation")
        print("   Iter 500-1500: Nav completion 5-15%, manip reward starts")
        print("   Iter 1500-3000: Nav completion 15-30%, reaching attempts")
        print("   Iter 3000+: Full task mastery, manip success 5-15%")
        print("")
        print("🔍 CONFIDENCE: 75%")
        print("   Risk: joint_deviation_arms may need tuning")
        print("   Mitigation: Monitor closely, ready to adjust")
        print("="*80)
        print("")
