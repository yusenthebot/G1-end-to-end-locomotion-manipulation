# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V18 CONFIG - FIX REWARD BALANCE (LOWER MANIPULATION WEIGHT)

USER FEEDBACK (V17 Training 2000 iters):
=========================================

❌ V17 CRITICAL FAILURES (User: "现在步态又一般了，走路不稳定"):
-----------------------------------------------------------
- illegal_contact: 32.93% (CRASHED! vs V16's 4.5%)
- "一开始会把手放到背后来保持平衡" (weird arm behavior)
- "我想要的是走路的时候手就放在身体两边然后走到目标附近再伸手"

ULTRATHINK REWARD INTERACTION ANALYSIS:
=======================================

V17 Reward Magnitudes (iter 2000):
-----------------------------------
reach_target_pos: 6.99 (weight=20.0) ← DOMINANT reward!
upward: 4.26 (weight=1.5)
base_heading: 2.60 (weight=6.0) ← DROPPED from V16's 5.90!
joint_deviation_arms: -0.67 (weight=-0.2) ← arms deviating!

Problem Identification:
-----------------------
reach_target_pos (weight=20.0) is TOO DOMINANT:
- Reward magnitude: 6.99 (highest in system)
- Robot sacrifices EVERYTHING for manipulation
- Stability rewards (upward, base_heading) suppressed
- Result: 32.93% fall rate (7x worse than V16!)

User's "weird arm behavior" explained:
- reach_target_pos (20.0) says: "extend arms!"
- joint_deviation_arms (-0.2) says: "keep arms at default!"
- Robot's hack: Put arms behind back for "balance"
- This satisfies neither reward properly but finds local minimum

Gate Distance Analysis Across Versions:
----------------------------------------
V15 (gate=1.0m, weight=12.0):
  - reach_target_pos: 7.64 ✅
  - illegal_contact: 11.96%
  - Works but user says "提早伸手" (extends arm too early)

V16 (gate=0.5m, weight=12.0):
  - reach_target_pos: 0.49 ❌
  - illegal_contact: 4.5% ✅ (best gait!)
  - Gate too strict, manipulation fails

V17 (gate=0.75m, weight=20.0):
  - reach_target_pos: 6.99 ✅ (manipulation works)
  - illegal_contact: 32.93% ❌ (stability CRASHED)
  - Weight too high, breaks reward balance

Key Insight: weight=20.0 was MISTAKE!
--------------------------------------
- V15 worked great with weight=12.0
- I increased to 20.0 thinking "bigger reward = better"
- But it broke the entire reward ecosystem
- reach_target_pos (20.0) >> upward (1.5) + base_heading (6.0) + others
- Robot optimizes for manipulation at cost of everything else

V18 SOLUTION: OPTIMAL GATE + PROVEN WEIGHT
===========================================

Philosophy: "Use V15's Proven Weight with User's Optimal Gate"

Key Changes from V17:
1. reach_target_pos weight: 20.0 → 12.0 (back to V15's proven value)
2. gate_distance: 0.75m (KEEP user's optimal value)
3. KEEP V16's gait improvements:
   - joint_deviation_hip: -0.3
   - feet_air_time: weight 1.0, threshold 0.2
   - joint_deviation_torso: -0.5
   - base_height_l2: 2.0

Expected Result:
----------------
- Stable gait like V16 (4-5% fall rate)
- Manipulation works like V15 (reach_target_pos > 5.0)
- Arms stay at sides during navigation
- Gate activates at user's optimal 0.75m

Reward Balance (Expected):
---------------------------
Navigation Phase (>0.75m):
- base_heading (6.0): dominant ✅
- upward (1.5): active ✅
- reach_target_pos (12.0 * 0): inactive (gated) ✅
- Arms stay at default ✅

Manipulation Phase (<0.75m):
- reach_target_pos (12.0 * 1.0): strong ✅
- base_heading (6.0): still active ✅
- upward (1.5): still active ✅
- Balanced approach ✅

CONFIDENCE: 90% for fixing V17's instability while maintaining manipulation
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v17 import UnitreeG1NavManipFlatEnvCfg_V17


@configclass
class UnitreeG1NavManipFlatEnvCfg_V18(UnitreeG1NavManipFlatEnvCfg_V17):
    """V18 CONFIG - Fix Reward Balance (Lower Manipulation Weight).

    User feedback: V17's gait unstable (32.9% falls), arms behind back.

    Root cause: reach_target_pos weight=20.0 too dominant, breaks reward balance.

    Solution: Use V15's proven weight=12.0 with user's optimal gate_distance=0.75m.

    Key Changes from V17:
    1. reach_target_pos weight: 20.0 → 12.0 (back to proven value)
    2. gate_distance: 0.75m (KEEP user's optimal value)
    3. KEEP all V16/V17 gait improvements
    """

    def __post_init__(self):
        # Call V17 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX: LOWER REACH_TARGET_POS WEIGHT FOR REWARD BALANCE
        # ===================================================================

        # V17: weight=20.0 (too dominant, broke stability)
        # V18: weight=12.0 (proven in V15, balanced)
        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.weight = 12.0  # From V17's 20.0
            # gate_distance=0.75m inherited from V17 (user's optimal value)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V18 CONFIG - FIX REWARD BALANCE (LOWER MANIPULATION WEIGHT)")
        print("="*80)
        print("")
        print("❌ V17 CRITICAL FAILURES (User: '现在步态又一般了，走路不稳定'):")
        print("   - illegal_contact: 32.93% (CRASHED! vs V16's 4.5%)")
        print("   - '一开始会把手放到背后来保持平衡' (weird behavior)")
        print("   - '我想要走路时手放身体两边然后走到目标附近再伸手'")
        print("")
        print("🔍 ULTRATHINK REWARD INTERACTION ANALYSIS:")
        print("")
        print("   V17 Reward Magnitudes:")
        print("   - reach_target_pos: 6.99 (weight=20.0) ← TOO DOMINANT!")
        print("   - upward: 4.26 (weight=1.5) ← suppressed")
        print("   - base_heading: 2.60 (weight=6.0) ← DROPPED from 5.90!")
        print("   - joint_deviation_arms: -0.67 ← arms deviating!")
        print("")
        print("   Problem: weight=20.0 breaks reward ecosystem")
        print("   - reach_target_pos dominates all other rewards")
        print("   - Robot sacrifices stability for manipulation")
        print("   - Fall rate: 32.93% (7x worse than V16!)")
        print("")
        print("📊 GATE DISTANCE COMPARISON:")
        print("")
        print("   V15 (gate=1.0m, w=12.0): 7.64 reach, 11.96% falls ✅")
        print("   V16 (gate=0.5m, w=12.0): 0.49 reach, 4.5% falls (gate too strict)")
        print("   V17 (gate=0.75m, w=20.0): 6.99 reach, 32.93% falls (weight too high)")
        print("   V18 (gate=0.75m, w=12.0): ??? reach, ??? falls (OPTIMAL?)")
        print("")
        print("🔧 V18 SOLUTION:")
        print("")
        print("   Philosophy: 'V15 Proven Weight + User's Optimal Gate'")
        print("")
        print("   1. reach_target_pos weight: 20.0 → 12.0")
        print("      - Back to V15's proven value")
        print("      - Restores reward balance")
        print("")
        print("   2. gate_distance: 0.75m (KEEP)")
        print("      - User's optimal value (not too early, not too late)")
        print("      - Inherited from V17")
        print("")
        print("   3. KEEP all V16/V17 gait improvements:")
        print("      - joint_deviation_hip: -0.3 ✅")
        print("      - joint_deviation_torso: -0.5 ✅")
        print("      - feet_air_time: weight 1.0, threshold 0.2 ✅")
        print("      - base_height_l2: 2.0 ✅")
        print("")
        print("⚖️  EXPECTED REWARD BALANCE:")
        print("")
        print("   Navigation Phase (distance > 0.75m):")
        print("   - reach_target_pos: 12.0 * 0 = 0 (gated off)")
        print("   - base_heading: 6.0 (dominant for navigation)")
        print("   - upward: 1.5 (active)")
        print("   - Arms stay at default ✅")
        print("")
        print("   Manipulation Phase (distance < 0.75m):")
        print("   - reach_target_pos: 12.0 * 1.0 = 12.0 (strong but balanced)")
        print("   - base_heading: 6.0 (still active)")
        print("   - upward: 1.5 (still active)")
        print("   - Balanced multi-objective optimization ✅")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   1. Walk to target (>0.75m): stable gait, arms at sides")
        print("   2. Approach (0.75m-0.25m): extend arm gradually")
        print("   3. Touch (<0.25m): successful manipulation")
        print("   4. Fall rate: 5-10% (like V15/V16)")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare to V17 (iter 2000):")
        print("   - illegal_contact: should decrease from 32.93% to <10%")
        print("   - base_heading: should increase from 2.60 to >5.0")
        print("   - reach_target_pos: maintain >5.0 (manipulation works)")
        print("   - joint_deviation_arms: should decrease from -0.67 to <-0.4")
        print("   - No more 'arms behind back' behavior")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Fix instability: 90%")
        print("   Maintain manipulation: 90%")
        print("   Fix arm behavior: 85%")
        print("="*80)
        print("")
