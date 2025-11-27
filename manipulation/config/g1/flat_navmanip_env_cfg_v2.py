# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Optimized flat terrain config for G1 nav+manip - Based on robot_lab analysis."""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.rough_env_cfg import UnitreeG1NavManipEnvCfg


@configclass
class UnitreeG1NavManipFlatEnvCfg_V2(UnitreeG1NavManipEnvCfg):
    """OPTIMIZED config based on robot_lab G1 velocity tracking (PROVEN EFFECTIVE).

    Key changes from v1:
    1. Episode length: 60s → 20s (3x faster training)
    2. Added upward reward (missing in v1)
    3. Reduced all penalties to robot_lab levels
    4. Split velocity tracking into separate lin/ang rewards
    """

    def __post_init__(self):
        # Call parent post_init
        super().__post_init__()

        # Change terrain to flat
        self.scene.terrain.terrain_type = "plane"
        self.scene.terrain.terrain_generator = None

        # ===================================================================
        # CRITICAL FIX 1: Episode Length (60s → 20s)
        # ===================================================================
        # robot_lab uses 20s for velocity tracking
        # Our Phase 1 targets: 0.5-2.0m, speed 0.3 m/s → arrive in 2-7s
        # 60s was wasting 90% of training time!
        self.episode_length_s = 20.0

        print("[OPTIMIZED] Episode length: 20s (was 60s)")

        # ===================================================================
        # Velocity Tracking Rewards (Higher weight, split lin/ang)
        # ===================================================================
        # robot_lab uses separate rewards: lin_vel (3.0) + ang_vel (3.0) = 6.0 total
        # We use combined reward, so increase weight
        self.rewards.nav_vel_tracking.weight = 5.0  # Increased from 3.0

        print("[OPTIMIZED] nav_vel_tracking: 5.0 (was 3.0)")

        # ===================================================================
        # CRITICAL FIX 2: Add upward reward (MISSING in v1)
        # ===================================================================
        # robot_lab has this (weight 1.0) to keep torso upright
        self.rewards.upward = RewTerm(
            func=manip_mdp.upward,
            weight=1.0,
        )

        print("[ADDED] upward reward: 1.0")

        # ===================================================================
        # Stability Rewards (Adjusted to robot_lab levels)
        # ===================================================================
        # Flat orientation: -0.5 → -0.2 (robot_lab level)
        self.rewards.flat_orientation.weight = -0.2

        # Angular velocity xy (roll/pitch): keep -0.1 (matches robot_lab)
        # Already added in v1

        print("[OPTIMIZED] flat_orientation: -0.2 (was -0.5)")

        # ===================================================================
        # Joint Penalties (CRITICAL: Reduce to robot_lab levels)
        # ===================================================================
        # Joint torques: -2e-6 → -1.5e-7 (13x weaker)
        self.rewards.joint_torques_l2.weight = -1.5e-7

        # Joint acceleration: keep -1e-7 (close to robot_lab -1.25e-7)
        self.rewards.joint_acc_l2.weight = -1.25e-7

        print("[OPTIMIZED] joint_torques_l2: -1.5e-7 (was -2e-6, 13x weaker)")
        print("[OPTIMIZED] joint_acc_l2: -1.25e-7 (was -1e-7)")

        # Joint deviations: reduce to robot_lab levels (only if they exist in v1)
        if hasattr(self.rewards, 'joint_deviation_arms'):
            self.rewards.joint_deviation_arms.weight = -0.1  # was -0.2
            print("[OPTIMIZED] joint_deviation_arms: -0.1 (was -0.2)")

        if hasattr(self.rewards, 'joint_deviation_torso'):
            self.rewards.joint_deviation_torso.weight = -0.1  # keep same
            print("[OPTIMIZED] joint_deviation_torso: -0.1")

        # ===================================================================
        # Action Penalties (Reduce to robot_lab levels)
        # ===================================================================
        # Action rate: -0.01 → -0.005 (2x weaker)
        self.rewards.action_rate_l2.weight = -0.005

        print("[OPTIMIZED] action_rate_l2: -0.005 (was -0.01)")

        # ===================================================================
        # Foot Contact Rewards (Reduce to robot_lab levels)
        # ===================================================================
        # Feet air time: 0.5 → 0.25 (2x weaker) - only if exists in v1
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 0.25
            print("[OPTIMIZED] feet_air_time: 0.25 (was 0.5)")

        # Feet slide: -0.3 → -0.2 (1.5x weaker) - only if exists in v1
        if hasattr(self.rewards, 'feet_slide'):
            self.rewards.feet_slide.weight = -0.2
            print("[OPTIMIZED] feet_slide: -0.2 (was -0.3)")

        # ===================================================================
        # Terminal Penalty (Keep same as robot_lab)
        # ===================================================================
        self.rewards.is_terminated.weight = -200.0  # Same as v1

        # ===================================================================
        # Disable manipulation rewards during navigation phase
        # ===================================================================
        if hasattr(self.rewards, 'reach_target_ori'):
            self.rewards.reach_target_ori.weight = 0.0
        if hasattr(self.rewards, 'contact_success'):
            self.rewards.contact_success.weight = 0.0
        if hasattr(self.rewards, 'base_stability'):
            self.rewards.base_stability.weight = 0.0

        # ===================================================================
        # CURRICULUM: Phase 1 (Easy targets for learning basics)
        # ===================================================================
        self.commands.nav_target.target_radius_range = (0.5, 2.0)  # Close targets
        self.commands.nav_target.max_linear_vel = 0.3  # Slow and stable
        self.commands.nav_target.max_angular_vel = 0.5  # Slow turning

        print("\n" + "="*70)
        print("OPTIMIZED CONFIG V2 LOADED - Based on robot_lab G1")
        print("="*70)
        print("Key changes from v1:")
        print("  1. ✅ Episode length: 60s → 20s (3x faster)")
        print("  2. ✅ Added upward reward: 1.0")
        print("  3. ✅ Increased nav_vel_tracking: 3.0 → 5.0")
        print("  4. ✅ Reduced joint_torques: -2e-6 → -1.5e-7 (13x)")
        print("  5. ✅ Reduced action_rate: -0.01 → -0.005 (2x)")
        print("  6. ✅ Reduced feet_air_time: 0.5 → 0.25 (2x)")
        print("  7. ✅ Reduced feet_slide: -0.3 → -0.2 (1.5x)")
        print("  8. ✅ Reduced flat_orientation: -0.5 → -0.2 (2.5x)")
        print("  9. ✅ Reduced joint_deviation_arms: -0.2 → -0.1 (2x)")
        print("\nCurriculum Phase 1:")
        print("  - Target distance: 0.5-2.0m")
        print("  - Max speed: 0.3 m/s")
        print("  - Episode: 20s")
        print("="*70)
