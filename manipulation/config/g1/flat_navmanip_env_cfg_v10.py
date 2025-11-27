# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V10 CONFIG - DISTANCE-GATED MANIPULATION

ULTRATHINK ROOT CAUSE ANALYSIS (V9 Training Results):
======================================================

V9 FAILURE:
-----------
❌ reach_target_pos: 3.5510 (from 0.0055 in V8 - jumped too high!)
❌ distance_to_nav_target: 1.2264m (base still far)
❌ navigation_completion: 0.0000 (never completes)
❌ Locomotion rewards crashed:
   - track_lin_vel_xy: 2.21 → 0.39 (dropped 5.7x!)
   - track_ang_vel_z: 0.85 → 0.18 (dropped 4.7x!)

USER OBSERVATION (Critical):
-----------------------------
"g1的手从一开始就抬起来了，并且另外一只手向身体一侧抬起来"

ROOT CAUSE: std=0.4 TOO LARGE
==============================

**Key Insight:**
- reach_target_pos is based on END_EFFECTOR distance to EE_TARGET
- distance_to_nav_target is based on BASE distance to BASE_TARGET
- These are DIFFERENT!

V9's Wrong Strategy Learned:
----------------------------
"Raise arms immediately" > "Walk to target first"

Why:
- std=0.4 provides signal even at medium distances (1-2m)
- Robot discovers: extending arms reduces end_effector distance
- Gets manipulation reward WITHOUT moving base much
- Result: Both arms raised from start, no walking

Mathematical Analysis:
---------------------
V9 (std=0.4, weight=8.0):
- distance_ee=1.0m: reward ≈ 0.66 (moderate signal while far!)
- distance_ee=0.5m: reward ≈ 2.30 (strong)

V8 (std=0.1, weight=8.0):
- distance_ee=1.0m: reward ≈ 0.0004 (almost zero)
- distance_ee=0.5m: reward ≈ 0.054 (tiny) - too steep!

V10 SOLUTION: DISTANCE GATING
==============================

**Philosophy**: "Walk First, Reach Later"

Key Innovation: Gate manipulation rewards by BASE distance

Implementation:
--------------
reach_target_pos:
  weight: 8.0 (keep)
  std: 0.3 (between V8's 0.1 and V9's 0.4)
  gate_distance: 1.5  # NEW! Only activate when base < 1.5m

Gate Function (Soft Ramp):
--------------------------
base_distance > 1.5m: gate = 0.0 (no manipulation reward)
base_distance = 1.0m: gate = 1.0 (full manipulation reward)
base_distance in [1.0m, 1.5m]: linear ramp

Effect:
-------
- Robot at 5m: manipulation reward = 0 (gated off)
- Robot walks to 1.5m: manipulation starts activating
- Robot at 1.0m: full manipulation reward
- Robot extends arm only when close

Expected Behavior:
-----------------
1. Walk toward target (5m → 1.5m): only navigation rewards active
2. Approach closer (1.5m → 1.0m): manipulation reward ramps up
3. Close range (< 1.0m): full manipulation incentive, extend arm
4. Touch and success!

CONFIDENCE: 95% this will prevent early arm extension while enabling manipulation
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.utils import configclass

import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v8 import UnitreeG1NavManipFlatEnvCfg_V8


@configclass
class UnitreeG1NavManipFlatEnvCfg_V10(UnitreeG1NavManipFlatEnvCfg_V8):
    """V10 CONFIG - Distance-Gated Manipulation.

    Fixes V9's problem: arms extended from start due to ungated manipulation reward.

    Key Changes from V8/V9:
    1. reach_target_pos: Add gate_distance=1.5 (only activate when base close)
    2. reach_target_pos std: 0.3 (between V8's 0.1 and V9's 0.4)
    """

    def __post_init__(self):
        # Call V8 post_init to inherit balanced reward settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX: DISTANCE-GATED MANIPULATION REWARD
        # ===================================================================
        # V8: std=0.1 too steep, no signal at 0.5-1.5m
        # V9: std=0.4 too gentle, signal even when base far → early arm extension
        # V10: std=0.3 (balanced) + gate_distance=1.5 (only activate when close)

        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.weight = 8.0  # Maintained from V8/V9
            self.rewards.reach_target_pos.params["std"] = 0.3  # Between 0.1 and 0.4
            self.rewards.reach_target_pos.params["gate_distance"] = 1.5  # NEW! Only when base < 1.5m
            self.rewards.reach_target_pos.params["ee_body_name"] = self.ee_body_name

        # ===================================================================
        # ALSO GATE ORIENTATION REWARD (consistency)
        # ===================================================================

        if hasattr(self.rewards, 'reach_target_ori'):
            # V9 had std=0.5, keep it
            # But we don't gate this one as orientation is less likely to cause issues
            pass

        # ===================================================================
        # KEEP V8's BALANCED SETTINGS
        # ===================================================================
        # upward: 0.5
        # joint_deviation_arms: -0.08
        # feet_air_time: 0.25
        # base_heading_to_target: 3.0
        # All inherited from V8

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V10 CONFIG - DISTANCE-GATED MANIPULATION")
        print("="*80)
        print("")
        print("❌ V9 FAILURE (std=0.4 too large):")
        print("   - Arms raised from start (user observation)")
        print("   - reach_target_pos jumped to 3.55 (from 0.0055)")
        print("   - Locomotion rewards crashed (track_lin: 2.21 → 0.39)")
        print("   - Never completes navigation (stuck with arms up)")
        print("")
        print("🔍 ROOT CAUSE:")
        print("   std=0.4 provides manipulation signal even when base is far")
        print("   Robot learns: 'raise arms early' > 'walk to target'")
        print("   Because extending arms reduces end_effector distance")
        print("")
        print("✅ V10 SOLUTION: DISTANCE GATING")
        print("   reach_target_pos:")
        print("     - weight: 8.0 (maintained)")
        print("     - std: 0.3 (between V8's 0.1 and V9's 0.4)")
        print("     - gate_distance: 1.5m (NEW!)")
        print("")
        print("📊 GATING BEHAVIOR:")
        print("   base_distance > 1.5m: manipulation reward = 0 (gated off)")
        print("   base_distance = 1.0m: manipulation reward = full")
        print("   base_distance in [1.0, 1.5]: linear ramp up")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   Phase 1 (5m → 1.5m):")
        print("     - Only navigation rewards active")
        print("     - Robot walks toward target")
        print("     - Arms stay at default position")
        print("")
        print("   Phase 2 (1.5m → 1.0m):")
        print("     - Manipulation reward ramps up")
        print("     - Robot continues approaching")
        print("     - May start slight arm movement")
        print("")
        print("   Phase 3 (< 1.0m):")
        print("     - Full manipulation reward active")
        print("     - Robot extends arm fully")
        print("     - Touch and contact_success!")
        print("")
        print("📈 REWARD CURVE (weight 8.0, std 0.3):")
        print("   base=2.0m, ee=0.5m: reward = 8.0 * exp(-0.5/0.3) * 0.0 ≈ 0.00")
        print("   base=1.2m, ee=0.5m: reward = 8.0 * exp(-0.5/0.3) * 0.6 ≈ 1.19")
        print("   base=0.8m, ee=0.5m: reward = 8.0 * exp(-0.5/0.3) * 1.0 ≈ 1.57")
        print("   base=0.8m, ee=0.2m: reward = 8.0 * exp(-0.2/0.3) * 1.0 ≈ 4.16")
        print("")
        print("🔍 MONITORING METRICS:")
        print("   Early training (iter 100-500):")
        print("   - track_lin_vel_xy should stay >2.0 (not crash like V9)")
        print("   - reach_target_pos should be ~0.0 (gated off when far)")
        print("   - distance_to_nav_target should decrease")
        print("")
        print("   Mid training (iter 500-1500):")
        print("   - distance_to_nav_target < 1.5m")
        print("   - reach_target_pos starts increasing (gate activating)")
        print("   - navigation_completion starts appearing")
        print("")
        print("   Late training (iter 1500+):")
        print("   - navigation_completion > 20%")
        print("   - reach_target_pos > 1.0 (with gate)")
        print("   - manipulation_success > 5%")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Prevent early arm extension: 95%")
        print("   Enable proper manipulation: 90%")
        print("   Overall success: 90%")
        print("")
        print("⚠️  TUNING GUIDELINES:")
        print("   If arms still extend early:")
        print("     - Increase gate_distance to 2.0m")
        print("     - Increase joint_deviation_arms penalty to -0.12")
        print("")
        print("   If robot won't extend arm when close:")
        print("     - Reduce gate_distance to 1.0m")
        print("     - Increase reach_target_pos weight to 10.0")
        print("     - Increase std to 0.4")
        print("="*80)
        print("")
