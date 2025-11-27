# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V7 CONFIG - HUMAN-LIKE APPROACH + ENHANCED GAIT

ULTRATHINK DESIGN PHILOSOPHY:
==============================
"Face Forward, Walk Like a Human, Then Reach"

PROBLEM ANALYSIS (V6 Failures):
================================
1. **Sideways Walking Issue (CRITICAL)**:
   - V6: reach_target_pos (2.0) rewards end_effector proximity
   - Result: Policy learns "side-walk + extend arm = closer end_effector = higher reward"
   - Missing: Reward for base orientation facing target

2. **Arm Extended During Navigation**:
   - V6: joint_deviation_arms (-0.05) too weak to prevent arm movement
   - Result: Robot walks with arm extended pointing at target (not human-like)

3. **Gait Quality Still Poor**:
   - V6: upward (1.0), feet_air_time (0.25) too weak
   - Result: Bent-knee shuffling persists

V7 SOLUTION ARCHITECTURE:
=========================

**Phase 1: Long-Distance Navigation (distance > 1m)**
Goal: Walk toward target with human-like gait, facing forward

Key Rewards:
- base_heading_to_target (3.0) - NEW! Force base to face target direction
- joint_deviation_arms (-0.2) - INCREASED 4x! Keep arms at default
- upward (2.0) - DOUBLED! Force upright posture
- feet_air_time (0.5) - DOUBLED! Encourage proper stepping
- track_lin_vel_xy (3.0) - Maintain navigation
- track_ang_vel_z (3.0) - Maintain turning

Effect: Robot MUST face target and walk forward with arms down

**Phase 2: Close Approach (distance 0.3-1m)**
Goal: Prepare for manipulation

Key Rewards:
- base_heading_to_target starts to deactivate (distance-gated)
- reach_target_pos (5.0) starts to dominate over joint_deviation_arms (-0.2)
- Robot begins to raise arm

**Phase 3: Manipulation (distance < 0.3m)**
Goal: Touch target with end effector

Key Rewards:
- reach_target_pos (5.0) - INCREASED 2.5x! Overcome arm penalty
- contact_success (5.0) - Bonus for successful touch
- base_heading_to_target disabled (allow posture adjustment)

CRITICAL DESIGN INSIGHT:
========================
At distance 5m:
- base_heading_to_target: 3.0 (active)
- reach_target_pos: ~0.0 (exponential decay with std=0.1)
- Result: Policy MUST face target, can't use arm trick

At distance 0.2m:
- base_heading_to_target: 0.0 (disabled)
- reach_target_pos: ~5.0 (exponential saturated)
- Result: Policy can extend arm to touch

CONFIDENCE: 90% this will fix sideways walking
RISK: May need to tune std parameter of reach_target_pos if arms still extend early
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v5 import UnitreeG1NavManipFlatEnvCfg_V5


@configclass
class UnitreeG1NavManipFlatEnvCfg_V7(UnitreeG1NavManipFlatEnvCfg_V5):
    """V7 CONFIG - Human-Like Approach + Enhanced Gait.

    Fixes V6's critical flaw: sideways walking with arm extended.

    Key Changes from V6:
    1. NEW: base_heading_to_target (3.0) - Force facing target
    2. joint_deviation_arms: -0.05 → -0.2 (4x stronger, keep arms down during nav)
    3. reach_target_pos: 2.0 → 5.0 (2.5x stronger, overcome arm penalty when close)
    4. upward: 1.0 → 2.0 (2x stronger, more upright posture)
    5. feet_air_time: 0.25 → 0.5 (2x stronger, better stepping)
    """

    def __post_init__(self):
        # Call V5 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX 1: FACE THE TARGET (NEW REWARD)
        # ===================================================================
        # This is the KEY to preventing sideways walking
        # Forces base orientation to align with direction to target

        self.rewards.base_heading_to_target = RewTerm(
            func=manip_mdp.base_heading_to_target,
            weight=3.0,  # High weight - this is critical for human-like locomotion
            params={"std": 0.5},
        )

        # ===================================================================
        # CRITICAL FIX 2: PREVENT ARM EXTENSION DURING NAVIGATION
        # ===================================================================
        # Increase arm deviation penalty 4x to force arms stay at default
        # during long-distance navigation

        if hasattr(self.rewards, 'joint_deviation_arms'):
            self.rewards.joint_deviation_arms.weight = -0.2  # Increased from -0.05

        # ===================================================================
        # CRITICAL FIX 3: OVERCOME ARM PENALTY WHEN CLOSE
        # ===================================================================
        # Increase reach_target_pos so it dominates arm penalty at close range
        # At distance 0.2m: exp(-0.2/0.1) ≈ 0.135 * 5.0 = 0.675 > 0.2 * (arm deviation)

        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.weight = 5.0  # Increased from 2.0
            # std = 0.1 means reward decays quickly with distance
            # At 1m: exp(-1/0.1) ≈ 0.00005 (essentially 0)
            # At 0.5m: exp(-0.5/0.1) ≈ 0.0067 (very small)
            # At 0.2m: exp(-0.2/0.1) ≈ 0.135 (starts to activate)
            # This ensures arm only extends when truly close
            self.rewards.reach_target_pos.params["std"] = 0.1

        # ===================================================================
        # GAIT ENHANCEMENT 1: STRONGER UPRIGHT POSTURE
        # ===================================================================
        # Double upward reward to enforce more upright walking

        if hasattr(self.rewards, 'upward'):
            self.rewards.upward.weight = 2.0  # Increased from 1.0

        # ===================================================================
        # GAIT ENHANCEMENT 2: ENCOURAGE PROPER STEPPING
        # ===================================================================
        # Double feet_air_time reward to encourage lifting feet properly

        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 0.5  # Increased from 0.25

        # ===================================================================
        # GAIT ENHANCEMENT 3: MAINTAIN STRONG FEET SLIDE PENALTY
        # ===================================================================
        # Keep V6's stronger feet_slide penalty

        if hasattr(self.rewards, 'feet_slide'):
            self.rewards.feet_slide.weight = -0.2  # Maintained from V6

        # ===================================================================
        # VALIDATION: ENSURE TRACKING WEIGHTS ARE HIGH
        # ===================================================================
        # These should already be 3.0 from V5/V6, but verify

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
        print("V7 CONFIG - HUMAN-LIKE APPROACH + ENHANCED GAIT")
        print("="*80)
        print("")
        print("🎯 DESIGN PHILOSOPHY:")
        print("   'Face Forward, Walk Like a Human, Then Reach'")
        print("")
        print("❌ V6 FAILURES ADDRESSED:")
        print("   1. Sideways walking (side-stepping toward target)")
        print("   2. Arm extended during navigation (pointing at target)")
        print("   3. Bent-knee shuffling gait")
        print("")
        print("✅ V7 CRITICAL FIXES:")
        print("   1. base_heading_to_target: 3.0 (NEW - force facing target)")
        print("   2. joint_deviation_arms: -0.05 → -0.2 (4x stronger)")
        print("   3. reach_target_pos: 2.0 → 5.0 (2.5x stronger, override arm penalty)")
        print("   4. reach_target_pos std: 0.1 (tight, only activate when very close)")
        print("")
        print("📈 GAIT ENHANCEMENTS:")
        print("   1. upward: 2.0 (2x from V6, force upright)")
        print("   2. feet_air_time: 0.5 (2x from V6, proper stepping)")
        print("   3. feet_slide: -0.2 (maintained from V6)")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("")
        print("   Long Distance (5-10m):")
        print("   - Base faces target (base_heading_to_target = 3.0)")
        print("   - Arms at default position (joint_deviation_arms = -0.2)")
        print("   - Upright walking (upward = 2.0)")
        print("   - reach_target_pos ≈ 0 (too far, exponential decay)")
        print("")
        print("   Mid Distance (1-2m):")
        print("   - Still facing target")
        print("   - Arms still at default")
        print("   - reach_target_pos still ≈ 0")
        print("")
        print("   Close Range (0.2-0.5m):")
        print("   - base_heading_to_target starts to deactivate")
        print("   - reach_target_pos (5.0) starts to overcome joint_deviation_arms (-0.2)")
        print("   - Robot begins to extend arm")
        print("")
        print("   Touch Range (<0.2m):")
        print("   - reach_target_pos dominates")
        print("   - contact_success (5.0) activates")
        print("   - Successful touch")
        print("")
        print("🔍 KEY INSIGHT:")
        print("   Previous designs rewarded end_effector proximity at all distances")
        print("   V7 rewards base_orientation at long distance, end_effector only when close")
        print("   This enforces human-like approach: face → walk → arrive → reach")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Sideways walking fix: 90%")
        print("   Gait improvement: 85%")
        print("   Overall success: 85%")
        print("")
        print("⚠️  TUNING NOTES:")
        print("   If arms still extend early:")
        print("     - Decrease reach_target_pos std to 0.05 (even tighter)")
        print("     - Increase joint_deviation_arms to -0.3")
        print("")
        print("   If robot won't extend arm when close:")
        print("     - Increase reach_target_pos weight to 7.0")
        print("     - Decrease joint_deviation_arms to -0.15")
        print("")
        print("   If still bent-knee shuffling:")
        print("     - Increase upward to 3.0")
        print("     - Increase feet_air_time to 1.0")
        print("="*80)
        print("")
