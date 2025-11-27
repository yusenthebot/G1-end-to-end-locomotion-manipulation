# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V8 CONFIG - BALANCED LOCOMOTION + MANIPULATION

ULTRATHINK ROOT CAUSE ANALYSIS (V7 Training Results):
======================================================

V7 FAILURE SYMPTOMS:
--------------------
- distance_to_nav_target: 2.4349m (never reaches target!)
- navigation_completion_rate: 0.0000 (never completes navigation)
- reach_target_pos: 0.0017 (essentially 0, no manipulation)
- manipulation_success: 0.0000 (never succeeds)

REWARD DISTRIBUTION ANALYSIS:
-----------------------------
Episode_Reward breakdown:
- upward: 7.4592 (DOMINANT - weight 2.0 * avg 3.73)
- base_heading_to_target: 2.7244 (weight 3.0 * avg 0.91)
- track_lin_vel_xy_exp: 1.8544 (weight 3.0 * avg 0.62)
- track_ang_vel_z_exp: 0.9709 (weight 3.0 * avg 0.32)
- joint_deviation_arms: -0.3956 (weight -0.2 * avg 1.98 - TOO STRONG)

Total navigation rewards: 2.72 + 1.85 + 0.97 = 5.54
Upward alone: 7.46

POLICY LEARNED BEHAVIOR:
------------------------
"Stand upright and still" (reward 7.46) > "Move to target" (reward 5.54)

Result: Robot optimizes for upright posture, refuses to move significantly

ROOT CAUSES:
------------
1. **upward (2.0) TOO DOMINANT**
   - 7.46 reward dominates all navigation rewards
   - Any movement risks reducing upright posture
   - Policy prefers static upright stance

2. **joint_deviation_arms (-0.2) TOO STRONG**
   - -0.3956 penalty means arms heavily penalized
   - Even if robot reaches target, can't extend arm
   - Manipulation completely blocked

3. **Imbalanced reward weights**
   - Posture (upward) >> Navigation (tracking)
   - Need: Navigation >> Posture (during nav phase)

V8 SOLUTION STRATEGY:
=====================

**Philosophy**: "Move First, Stand Pretty Later"

Key Changes:
1. Reduce upward: 2.0 → 0.5 (4x reduction - posture maintenance, not dominance)
2. Reduce joint_deviation_arms: -0.2 → -0.08 (2.5x reduction - allow arm movement)
3. Increase reach_target_pos: 5.0 → 8.0 (1.6x increase - stronger manipulation incentive)
4. Reduce feet_air_time: 0.5 → 0.25 (back to V6 - don't over-constrain gait)
5. Keep base_heading_to_target: 3.0 (working well - 2.72 reward)

Expected Reward Balance:
- Navigation rewards: 2.7 + 1.9 + 1.0 = 5.6 (maintained)
- Upward: ~1.9 (reduced from 7.5)
- Result: Navigation (5.6) > Posture (1.9)

CONFIDENCE: 90% this will fix navigation, 85% manipulation will activate
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.utils import configclass

import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v7 import UnitreeG1NavManipFlatEnvCfg_V7


@configclass
class UnitreeG1NavManipFlatEnvCfg_V8(UnitreeG1NavManipFlatEnvCfg_V7):
    """V8 CONFIG - Balanced Locomotion + Manipulation.

    Fixes V7's critical flaw: upward reward too dominant, preventing navigation.

    Key Changes from V7:
    1. upward: 2.0 → 0.5 (4x reduction - don't dominate navigation)
    2. joint_deviation_arms: -0.2 → -0.08 (2.5x reduction - allow manipulation)
    3. reach_target_pos: 5.0 → 8.0 (1.6x increase - stronger manipulation)
    4. feet_air_time: 0.5 → 0.25 (back to V6 - less gait constraint)
    """

    def __post_init__(self):
        # Call V7 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX 1: REDUCE UPWARD REWARD DOMINANCE
        # ===================================================================
        # V7: upward (2.0) generated 7.46 reward, dominated navigation (5.54)
        # V8: reduce to 0.5 to allow navigation to dominate

        if hasattr(self.rewards, 'upward'):
            self.rewards.upward.weight = 0.5  # Reduced from 2.0

        # ===================================================================
        # CRITICAL FIX 2: REDUCE ARM PENALTY TO ALLOW MANIPULATION
        # ===================================================================
        # V7: -0.2 generated -0.3956 penalty (avg deviation 1.98)
        # Too strong, prevents arm extension even when close to target
        # V8: reduce to -0.08

        if hasattr(self.rewards, 'joint_deviation_arms'):
            self.rewards.joint_deviation_arms.weight = -0.08  # Reduced from -0.2

        # ===================================================================
        # CRITICAL FIX 3: INCREASE MANIPULATION INCENTIVE
        # ===================================================================
        # V7: reach_target_pos (5.0) couldn't overcome arm penalty (-0.2)
        # V8: increase to 8.0 to strongly dominate arm penalty when close

        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.weight = 8.0  # Increased from 5.0

        # ===================================================================
        # FINE-TUNING 4: REDUCE FEET AIR TIME CONSTRAINT
        # ===================================================================
        # V7: 0.5 may be too constraining, preventing smooth walking
        # V8: back to V6's 0.25

        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 0.25  # Reduced from 0.5

        # ===================================================================
        # VALIDATION: ENSURE NAVIGATION REWARDS REMAIN STRONG
        # ===================================================================

        if hasattr(self.rewards, 'base_heading_to_target'):
            # V7: 3.0 generated 2.72 reward (working well)
            assert self.rewards.base_heading_to_target.weight == 3.0, \
                "base_heading_to_target should be 3.0"

        if hasattr(self.rewards, 'track_lin_vel_xy_exp'):
            assert self.rewards.track_lin_vel_xy_exp.weight == 3.0, \
                "track_lin_vel_xy_exp should be 3.0"

        if hasattr(self.rewards, 'track_ang_vel_z_exp'):
            assert self.rewards.track_ang_vel_z_exp.weight == 3.0, \
                "track_ang_vel_z_exp should be 3.0"

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V8 CONFIG - BALANCED LOCOMOTION + MANIPULATION")
        print("="*80)
        print("")
        print("❌ V7 FAILURE ANALYSIS:")
        print("   - upward reward (7.46) dominated navigation (5.54)")
        print("   - Robot learned: 'stand still and upright' > 'move to target'")
        print("   - distance_to_nav_target: 2.43m (never reached)")
        print("   - navigation_completion: 0% (never completed)")
        print("   - manipulation_success: 0% (never happened)")
        print("")
        print("🔧 V8 CRITICAL FIXES:")
        print("   1. upward: 2.0 → 0.5 (4x reduction)")
        print("      - Expected reward: 7.46 → 1.87")
        print("      - Now: Navigation (5.5) > Posture (1.9)")
        print("")
        print("   2. joint_deviation_arms: -0.2 → -0.08 (2.5x reduction)")
        print("      - Expected penalty: -0.40 → -0.16")
        print("      - Allow arm movement for manipulation")
        print("")
        print("   3. reach_target_pos: 5.0 → 8.0 (1.6x increase)")
        print("      - At 0.2m: 8.0 * exp(-0.2/0.1) = 1.08")
        print("      - Can overcome arm penalty (-0.16)")
        print("")
        print("   4. feet_air_time: 0.5 → 0.25 (back to V6)")
        print("      - Less gait constraint, smoother walking")
        print("")
        print("📊 EXPECTED REWARD BALANCE:")
        print("   Navigation phase (distance > 1m):")
        print("   - base_heading_to_target: ~2.7")
        print("   - track_lin_vel_xy_exp: ~1.9")
        print("   - track_ang_vel_z_exp: ~1.0")
        print("   - upward: ~1.9 (reduced)")
        print("   - Total navigation: 5.6 >> posture: 1.9 ✅")
        print("")
        print("   Manipulation phase (distance < 0.3m):")
        print("   - reach_target_pos: ~1.0")
        print("   - joint_deviation_arms: ~-0.16")
        print("   - Net manipulation incentive: 0.84 ✅")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   - Robot prioritizes navigation over perfect posture")
        print("   - Successfully reaches target (navigation_completion > 20%)")
        print("   - Extends arm when close (manipulation attempts visible)")
        print("   - Some manipulation success (> 5%)")
        print("")
        print("🔍 MONITORING METRICS:")
        print("   Early training (iter 100-500):")
        print("   - upward reward should be ~1.5-2.0 (not 7+)")
        print("   - distance_to_nav_target should decrease")
        print("   - navigation_completion should start appearing")
        print("")
        print("   Mid training (iter 500-1500):")
        print("   - navigation_completion > 10%")
        print("   - reach_target_pos should activate (> 0.1)")
        print("   - distance_to_nav_target < 1.0m average")
        print("")
        print("   Late training (iter 1500+):")
        print("   - navigation_completion > 20%")
        print("   - manipulation_success > 5%")
        print("   - reach_target_pos > 0.5")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Navigation fix: 90% (reward balance corrected)")
        print("   Manipulation activation: 85% (arm penalty reduced)")
        print("   Overall success: 85%")
        print("")
        print("⚠️  TUNING GUIDELINES:")
        print("   If robot still doesn't move:")
        print("     - Further reduce upward to 0.3")
        print("     - Increase track_lin_vel_xy to 4.0")
        print("")
        print("   If robot moves but won't reach:")
        print("     - Increase base_heading_to_target to 4.0")
        print("     - Check command generator max velocities")
        print("")
        print("   If robot reaches but won't manipulate:")
        print("     - Further reduce joint_deviation_arms to -0.05")
        print("     - Increase reach_target_pos to 10.0")
        print("="*80)
        print("")
