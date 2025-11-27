# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V17 CONFIG - FIX MANIPULATION WITH OPTIMAL GATE DISTANCE

USER FEEDBACK (V16 Training 2000 iters):
=========================================

✅ V16 GAIT SUCCESSES (User: "这个步态很稳了"):
------------------------------------------------
- illegal_contact: 4.5% (excellent! vs V15's 11.96%)
- upward: 5.89 (upright posture maintained)
- base_heading: 5.90 (facing target)
- track_lin_vel: 2.08 (good locomotion)
- Gait quality improved! ✅

❌ V16 MANIPULATION FAILURE (User: "不到目标附近之后不会伸手触摸，只会微微抬手"):
-----------------------------------------------------------------------------
- reach_target_pos: 0.49 (FAILED! vs V15's 7.64)
- distance: 2.87m (too far! vs V15's 0.39m)
- manipulation_success: 0.0000 (never succeeds)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

V16 Change: gate_distance: 1.0m → 0.5m

Effect:
- Gate activates only when base < 0.5m from target
- Robot can't get close enough OR gate too strict
- Manipulation reward completely suppressed
- Result: Robot gives up manipulation, only does navigation

V15 vs V16 Comparison:
----------------------
V15: gate_distance=1.0m
  - reach_target_pos: 7.64 ✅
  - distance: 0.39m ✅
  - Works but arm extends "too early" per user

V16: gate_distance=0.5m
  - reach_target_pos: 0.49 ❌
  - distance: 2.87m ❌
  - Gate too strict, manipulation fails

USER'S OPTIMAL PROPOSAL:
========================

"改成到目标0.75米内伸手，这个范围之前伸手给惩罚，但是这个范围之内伸手并且摸到目标点给很大的奖励"

Translation:
- Gate distance: 0.75m (between V15's 1.0m and V16's 0.5m)
- Outside 0.75m: penalize arm extension
- Inside 0.75m: BIG reward for reaching and touching

Implementation:
---------------
1. gate_distance: 0.5m → 0.75m (user's optimal value)
2. reach_target_pos weight: 12.0 → 20.0 (BIG reward when inside gate)
3. Keep V16's gait improvements (all other settings)

Mathematical Effect:
--------------------
Gate function (soft ramp):
- distance > 0.75m: gate = 0.0 (no manipulation reward, arms should stay down)
- distance = 0.25m: gate = 1.0 (full manipulation reward)
- distance in [0.25m, 0.75m]: linear ramp

With weight=20.0:
- At 0.3m with 0.1m ee_error: reward ≈ 20.0 * exp(-0.1/0.35) * 0.9 = ~14.5 (VERY STRONG)
- Strong incentive to reach when close enough

V17 SOLUTION:
=============

Philosophy: "Stable Gait + Optimal Manipulation Timing"

Key Changes from V16:
1. gate_distance: 0.5m → 0.75m (user's optimal balance)
2. reach_target_pos weight: 12.0 → 20.0 (BIG reward when inside gate)
3. KEEP all V16 gait improvements:
   - joint_deviation_hip: -0.3 ✅
   - feet_air_time: weight 1.0, threshold 0.2 ✅
   - base_height_l2: weight 2.0, target 0.73m ✅

Expected Behavior:
------------------
1. Walk to target (0.75m+): arms stay down, focus on locomotion
2. Approach (0.75m-0.25m): manipulation reward ramps up, extend arm
3. Close range (<0.25m): full reward, touch target
4. Maintain V16's stable gait throughout

CONFIDENCE: 90% for solving manipulation issue while keeping gait quality
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v16 import UnitreeG1NavManipFlatEnvCfg_V16


@configclass
class UnitreeG1NavManipFlatEnvCfg_V17(UnitreeG1NavManipFlatEnvCfg_V16):
    """V17 CONFIG - Fix Manipulation with Optimal Gate Distance.

    User feedback: V16 gait is stable, but robot doesn't extend arm to touch.

    Root cause: gate_distance=0.5m too strict, manipulation reward suppressed.

    User's optimal proposal: 0.75m gate distance with BIG reward inside gate.

    Key Changes from V16:
    1. gate_distance: 0.5m → 0.75m (user's optimal balance)
    2. reach_target_pos weight: 12.0 → 20.0 (BIG reward when inside gate)
    3. KEEP all V16 gait improvements
    """

    def __post_init__(self):
        # Call V16 post_init to inherit all gait improvements
        super().__post_init__()

        # ===================================================================
        # FIX MANIPULATION: OPTIMAL GATE DISTANCE + STRONGER REWARD
        # ===================================================================

        # User's optimal proposal: 0.75m gate distance
        # V15: 1.0m (worked but "too early" per user)
        # V16: 0.5m (too strict, manipulation failed)
        # V17: 0.75m (optimal balance)
        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.params["gate_distance"] = 0.75  # From V16's 0.5m

            # User wants "很大的奖励" (BIG reward) when inside gate
            self.rewards.reach_target_pos.weight = 20.0  # From 12.0 (67% increase)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V17 CONFIG - FIX MANIPULATION WITH OPTIMAL GATE DISTANCE")
        print("="*80)
        print("")
        print("✅ V16 GAIT SUCCESSES (User: '这个步态很稳了'):")
        print("   - illegal_contact: 4.5% (excellent! vs V15's 11.96%)")
        print("   - upward: 5.89 (upright)")
        print("   - base_heading: 5.90 (facing target)")
        print("   - track_lin_vel: 2.08 (good locomotion)")
        print("")
        print("❌ V16 MANIPULATION FAILURE (User: '不会伸手触摸，只会微微抬手'):")
        print("   - reach_target_pos: 0.49 (FAILED! vs V15's 7.64)")
        print("   - distance: 2.87m (too far! vs V15's 0.39m)")
        print("   - manipulation_success: 0.0000")
        print("")
        print("🔍 ROOT CAUSE:")
        print("   V16 gate_distance=0.5m too strict")
        print("   → Manipulation reward suppressed")
        print("   → Robot gives up on getting close enough")
        print("")
        print("💡 USER'S OPTIMAL PROPOSAL:")
        print("   '改成到目标0.75米内伸手，这个范围之前伸手给惩罚，")
        print("    但是这个范围之内伸手并且摸到目标点给很大的奖励'")
        print("")
        print("🔧 V17 SOLUTION:")
        print("")
        print("   1. gate_distance: 0.5m → 0.75m (user's optimal value)")
        print("      - V15: 1.0m (worked but 'too early')")
        print("      - V16: 0.5m (too strict, failed)")
        print("      - V17: 0.75m (optimal balance)")
        print("")
        print("   2. reach_target_pos weight: 12.0 → 20.0 (67% increase)")
        print("      - User wants '很大的奖励' when inside gate")
        print("      - Strong incentive to reach when close")
        print("")
        print("   3. KEEP all V16 gait improvements:")
        print("      - joint_deviation_hip: -0.3 ✅")
        print("      - feet_air_time: weight 1.0, threshold 0.2 ✅")
        print("      - base_height_l2: 2.0 ✅")
        print("")
        print("📐 GATE MECHANISM (V17):")
        print("")
        print("   Distance > 0.75m:")
        print("   - gate = 0.0 (no manipulation reward)")
        print("   - Arms should stay down")
        print("   - Focus on locomotion")
        print("")
        print("   Distance in [0.25m, 0.75m]:")
        print("   - gate ramps from 0.0 to 1.0")
        print("   - Gradual arm extension")
        print("")
        print("   Distance < 0.25m:")
        print("   - gate = 1.0 (full reward)")
        print("   - With weight=20.0, VERY STRONG incentive")
        print("   - Touch target!")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   1. Walk to target (>0.75m): stable gait, arms down")
        print("   2. Approach (0.75m-0.25m): extend arm gradually")
        print("   3. Close range (<0.25m): touch with strong reward")
        print("   4. Maintain V16's 4.5% fall rate throughout")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare to V16 (iter 2000):")
        print("   - reach_target_pos: should increase from 0.49 to >5.0")
        print("   - distance: should decrease from 2.87m to <0.5m")
        print("   - manipulation_success: should increase from 0.0% to >5%")
        print("")
        print("   Maintain V16 gait quality:")
        print("   - illegal_contact: maintain ~4.5% (excellent)")
        print("   - upward: maintain ~5.9")
        print("   - base_heading: maintain ~5.9")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Fix manipulation: 90%")
        print("   Maintain gait quality: 95%")
        print("="*80)
        print("")
