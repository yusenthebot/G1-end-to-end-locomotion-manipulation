# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V30 CONFIG - COMPREHENSIVE STABILITY CONSTRAINTS

USER FEEDBACK (V29 Training 2000 iters):
=========================================

❌ V29 COMPLETE FAILURE - UPPER BODY BENDING + SINGLE-FOOT HOPPING:
--------------------------------------------------------------------

User: "完全不行...现在是一只手逆向180度旋转向前然后上半身弯曲单脚跳向目标，
步态和身体姿态都非常差了。ultrathink reward之间的关系，仔细调参"

Translation: "Completely not working. Now one arm rotates 180° backward,
upper body bends, single-foot hopping toward target. Gait and posture very bad.
Ultrathink the relationships between rewards, carefully tune parameters."

Data (iter 1998/2000):
- flat_orientation: 4.5276 ✅ (GOOD! Kept upright pitch/roll)
- feet_air_time: 5.2404 ✅ (GOOD! Improved)
- upward: 2.0065 ❌❌❌ (COLLAPSED! Should be >4.3)
- track_lin_vel: 0.0121 ❌ (barely moving)
- joint_deviation_arms: -1.8621 ❌ (arm severely deviated)
- illegal_contact: 12.93% ❌ (high collision)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

V29's Fatal Oversight:
----------------------

I increased feet_air_time (6.0) and flat_orientation (5.0), but FORGOT upward!

flat_orientation vs upward - TWO DIFFERENT CONSTRAINTS:
- flat_orientation: constrains pitch/roll (forward/backward tilt, left/right tilt)
- upward: constrains torso ABSOLUTE orientation (must point straight up)

Robot's exploit in V29:
"I can keep pitch/roll stable (flat_orientation high)
while bending upper body forward (upward low)
and use single-foot hopping to get feet_air_time!"

This is because:
- feet_air_time: 6.0 (strong incentive)
- flat_orientation: 5.0 (prevents side tilting)
- upward: ~2.0 (TOO WEAK! Doesn't prevent bending)

Result: Robot found new exploit dimension!

The Fundamental Problem - WHACK-A-MOLE EFFECT:
----------------------------------------------

V24-V29 failure trajectory:
- V24: Small shuffle steps (feet_air_time too weak)
- V25: Violent flailing (leg_joint_vel unbounded)
- V26: Too conservative (almost no change)
- V27: Body tilts, arm backward (leg_joint_vel_exp breaks balance)
- V28: Sideways walking (feet_air_time/flat_orientation ratio 3:1)
- V29: Upper body bending + hopping (upward too weak)

Pattern: Every time I strengthen ONE reward, robot finds NEW exploit!

It's WHACK-A-MOLE:
- Fix A → exploit B appears
- Fix B → exploit C appears
- Fix C → exploit D appears
...

Root cause: I've been addressing exploits ONE AT A TIME, reactively.

What's Really Needed - COMPREHENSIVE APPROACH:
----------------------------------------------

Instead of reactive whack-a-mole, PROACTIVE full constraint:

Simultaneously strengthen ALL stability rewards to create
an INESCAPABLE CONSTRAINT NETWORK.

Stability Triangle (all must be satisfied):
1. flat_orientation: prevents pitch/roll tilting
2. upward: prevents torso bending
3. base_height_exp: prevents squatting

PLUS maintain other constraints:
- joint_deviation_arms: prevents arm twisting
- etc.

If ALL stability rewards are STRONG and BALANCED,
robot has NO exploit dimension left.

Only valid solution: Proper upright walking with longer strides.

V30 SOLUTION - COMPREHENSIVE STABILITY CONSTRAINTS:
====================================================

Philosophy: "Create inescapable constraint network by
simultaneously strengthening ALL stability rewards"

Changes:

1. feet_air_time weight: 4.0 → 5.0
   - Moderate increase (not 6.0 like V28/V29)
   - Provides incentive but not dominant

2. flat_orientation weight: 2.0 → 4.0
   - Strong but not extreme (not 5.0 like V29)
   - Prevents pitch/roll tilting

3. upward weight: FIND AND INCREASE TO 4.0
   - NEW! This was missing in V29
   - Prevents torso bending
   - Must be comparable to flat_orientation

4. base_height_exp weight: 5.0 → 6.0
   - Slight increase for consistency
   - Prevents squatting

Ratios:
- feet_air_time : flat_orientation : upward = 5.0 : 4.0 : 4.0
- Ratio: 1.25 : 1.0 : 1.0
- Nearly balanced, stability rewards together (8.0) > gait reward (5.0)

This creates:
- Strong incentive for gait improvement (feet_air_time=5.0)
- Even stronger combined stability constraints (flat_orientation + upward = 8.0)
- Robot CANNOT sacrifice ANY stability dimension

Expected robot behavior:
"I want more feet_air_time (5.0 reward)
But I CANNOT:
- Tilt sideways (lose flat_orientation 4.0)
- Bend upper body (lose upward 4.0)
- Squat down (lose base_height_exp 6.0)
- Twist arms (lose joint_deviation_arms)

Only way: Proper upright walking with longer strides"

CONFIDENCE: 70% for comprehensive stability, 60% for gait improvement
"""

from isaaclab.utils import configclass

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V30(UnitreeG1NavManipFlatEnvCfg_V24):
    """V30 CONFIG - Comprehensive Stability Constraints.

    User feedback: V29 caused upper body bending + single-foot hopping.
    Arm rotates backward 180°. "仔细调参" (carefully tune parameters).

    Root cause: Increased feet_air_time and flat_orientation, but FORGOT upward!
    Robot exploited the missing constraint dimension.

    Solution: Simultaneously strengthen ALL stability rewards to create
    inescapable constraint network.

    Key Changes from V24:
    1. feet_air_time weight: 4.0 → 5.0 (moderate increase)
    2. flat_orientation weight: 2.0 → 4.0 (2x increase)
    3. upward weight: increase to 4.0 (NEW! was missing)
    4. base_height_exp weight: 5.0 → 6.0 (slight increase)
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CHANGE 1: MODERATE feet_air_time INCREASE
        # ===================================================================

        # V24: weight=4.0
        # V28/V29: weight=6.0 (too dominant, caused exploits)
        # V30: weight=5.0 (moderate - 25% increase)
        #
        # Why 5.0 not 6.0?
        # - V28/V29 proved 6.0 is too strong relative to stability rewards
        # - 5.0 provides incentive but stability rewards can compete
        # - Combined stability (flat_orientation + upward = 8.0) > gait (5.0)
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 5.0  # From 4.0

        # ===================================================================
        # CHANGE 2: INCREASE flat_orientation (prevent pitch/roll tilting)
        # ===================================================================

        # V23-V29: weight=2.0 (or 5.0 in V29)
        # V30: weight=4.0 (2x increase from V24, moderate)
        #
        # Prevents side tilting and pitch/roll deviation
        if hasattr(self.rewards, 'flat_orientation'):
            self.rewards.flat_orientation.weight = 4.0  # From 2.0

        # ===================================================================
        # CHANGE 3: INCREASE upward (prevent torso bending) - CRITICAL!
        # ===================================================================

        # This is THE KEY FIX for V29's failure!
        #
        # V29 problem: upward was ~2.0, robot bent upper body forward
        # V30 fix: upward = 4.0, comparable to flat_orientation
        #
        # upward ensures torso points straight up, not bent forward/backward
        if hasattr(self.rewards, 'upward'):
            self.rewards.upward.weight = 4.0  # Increase to match flat_orientation

        # ===================================================================
        # CHANGE 4: SLIGHT INCREASE base_height_exp (prevent squatting)
        # ===================================================================

        # V22-V29: weight=5.0
        # V30: weight=6.0 (20% increase for consistency)
        #
        # Completes the stability constraint network
        if hasattr(self.rewards, 'base_height_exp'):
            self.rewards.base_height_exp.weight = 6.0  # From 5.0

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V30 CONFIG - COMPREHENSIVE STABILITY CONSTRAINTS")
        print("="*80)
        print("")
        print("❌ V29 FAILURE - UPPER BODY BENDING + HOPPING:")
        print("")
        print("   User: '一只手逆向180度旋转，上半身弯曲单脚跳'")
        print("   Translation: 'Arm rotates 180° backward, upper body bends,")
        print("                 single-foot hopping'")
        print("")
        print("   Data showed:")
        print("   - flat_orientation: 4.5276 ✅ (good)")
        print("   - feet_air_time: 5.2404 ✅ (good)")
        print("   - upward: 2.0065 ❌❌❌ (COLLAPSED!)")
        print("   - joint_deviation_arms: -1.8621 ❌ (arm twisted)")
        print("")
        print("🔍 ROOT CAUSE - FORGOT upward:")
        print("")
        print("   flat_orientation vs upward:")
        print("   - flat_orientation: prevents pitch/roll tilting")
        print("   - upward: prevents torso ABSOLUTE BENDING")
        print("")
        print("   V29: I increased flat_orientation but FORGOT upward!")
        print("   Result: Robot kept pitch/roll stable but bent body forward")
        print("")
        print("🎯 THE WHACK-A-MOLE PROBLEM:")
        print("")
        print("   V24-V29 trajectory:")
        print("   V24 → small shuffles (feet_air_time weak)")
        print("   V25 → violent flailing (leg_joint_vel unbounded)")
        print("   V26 → too conservative (no change)")
        print("   V27 → body tilts (leg_joint_vel_exp breaks balance)")
        print("   V28 → sideways walking (ratio 3:1)")
        print("   V29 → upper body bending (upward forgotten)")
        print("")
        print("   Pattern: Fix A → exploit B → fix B → exploit C → ...")
        print("   This is WHACK-A-MOLE! Reactive, not proactive.")
        print("")
        print("🔧 V30 SOLUTION - COMPREHENSIVE APPROACH:")
        print("")
        print("   Instead of whack-a-mole, create INESCAPABLE CONSTRAINT NETWORK")
        print("")
        print("   Simultaneously strengthen ALL stability rewards:")
        print("")
        print("   1. feet_air_time: 4.0 → 5.0")
        print("      (moderate increase, not 6.0)")
        print("")
        print("   2. flat_orientation: 2.0 → 4.0")
        print("      (prevent pitch/roll tilting)")
        print("")
        print("   3. upward: increase to 4.0")
        print("      (prevent torso bending - THE KEY FIX!)")
        print("")
        print("   4. base_height_exp: 5.0 → 6.0")
        print("      (prevent squatting)")
        print("")
        print("   Reward ratios:")
        print("   - feet_air_time : flat_orientation : upward = 5.0 : 4.0 : 4.0")
        print("   - Gait reward: 5.0")
        print("   - Stability rewards combined: 8.0")
        print("   - Stability DOMINATES gait!")
        print("")
        print("   This creates inescapable network:")
        print("   ┌─────────────────────────────────────┐")
        print("   │ Robot wants feet_air_time (5.0)     │")
        print("   │                                      │")
        print("   │ But CANNOT:                          │")
        print("   │ - Tilt sideways (lose flat_orient 4.0) │")
        print("   │ - Bend body (lose upward 4.0)       │")
        print("   │ - Squat (lose base_height 6.0)      │")
        print("   │                                      │")
        print("   │ Only valid solution:                 │")
        print("   │ → Proper upright walking with strides│")
        print("   └─────────────────────────────────────┘")
        print("")
        print("📊 EXPECTED BEHAVIOR:")
        print("")
        print("   Current (V29):")
        print("   - feet_air_time: 5.2 (high but wrong way)")
        print("   - flat_orientation: 4.5 (good)")
        print("   - upward: 2.0 (collapsed)")
        print("   - Gait: bending + hopping")
        print("")
        print("   Target (V30):")
        print("   - feet_air_time: 1.5-2.0 (moderate improvement)")
        print("   - flat_orientation: 3.5-4.0 (maintain)")
        print("   - upward: 4.0-4.5 (maintain upright!)")
        print("   - base_height_exp: >4.0 (no squatting)")
        print("   - Gait: upright with longer strides")
        print("")
        print("   Key metrics to monitor:")
        print("   - upward: MUST stay >4.0 (critical!)")
        print("   - flat_orientation: MUST stay >3.5")
        print("   - base_height_exp: MUST stay >4.0")
        print("   - feet_air_time: expect moderate increase")
        print("   - track_lin_vel: MUST stay >0.3")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Maintain comprehensive stability: 70%")
        print("   Prevent ALL exploits: 65%")
        print("   Gait improvement: 60%")
        print("   Overall success: 65%")
        print("")
        print("📝 IF V30 STILL FAILS:")
        print("")
        print("   At this point, simultaneous multi-reward tuning is not working.")
        print("   May need to consider:")
        print("   1. Different reward formulation (multiplicative gating)")
        print("   2. Curriculum learning (staged training)")
        print("   3. Accept V24 as 'good enough'")
        print("="*80)
        print("")
