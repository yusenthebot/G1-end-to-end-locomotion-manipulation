# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V14 CONFIG - FIX UPPER BODY POSTURE (LEANING BACKWARD)

USER FEEDBACK (V13 Training 2000 iters):
========================================

✅ V13 SUCCESSES:
-----------------
"现在整体好了很多"
- 会面对object (base_heading: 5.18)
- 会在走到目标点之后再伸手 (reach_target_pos: 6.07, gate working!)
- lateral_velocity: -0.35 (lateral constraint working)
- distance: 1.48m (closer than V12's 2.31m)

❌ V13 REMAINING PROBLEM:
-------------------------
"但是身体不直，上半身呈现后仰状态，在修一下，让上半身保持直立走路的时候。
其他都不需要变了。"

ROOT CAUSE ANALYSIS:
===================

V13 Results Analysis:
- upward: 1.34 (低于预期，应该>1.8)
- flat_orientation: 0.42 (很低！应该>0.8)
- illegal_contact: 32.4% (still high)

Why "upper body leaning backward"?
1. Robot extends arm forward → shifts center of mass backward
2. flat_orientation weight (1.0) not strong enough
3. upward reward may need increase

V14 SOLUTION: STRENGTHEN UPRIGHT POSTURE
=========================================

User requirement: "其他都不需要变了"
→ Only modify upright-related rewards, keep everything else from V13

Changes:
1. Increase flat_orientation: 1.0 → 2.5
   - This penalizes roll/pitch deviation from vertical
   - Should fix "后仰" (backward lean)

2. Increase upward: 0.5 → 1.5
   - Encourage more upright posture

3. Keep ALL other V13 settings:
   - base_heading: 6.0 ✅
   - lateral_velocity: -1.5 ✅
   - feet_air_time: 0.6 (threshold: 0.25) ✅
   - joint_deviation_arms: -0.2 ✅
   - joint_deviation_hip: -0.15 ✅
   - reach_target_pos with gate_distance=1.0 and ee_body_name ✅

EXPECTED BEHAVIOR:
==================
- Robot walks upright (not leaning backward)
- Still faces target
- Still extends arm only after reaching 1.0m
- Still walks forward (not sideways)
- Lower fall rate
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v13 import UnitreeG1NavManipFlatEnvCfg_V13


@configclass
class UnitreeG1NavManipFlatEnvCfg_V14(UnitreeG1NavManipFlatEnvCfg_V13):
    """V14 CONFIG - Fix Upper Body Posture (Leaning Backward).

    User feedback: V13成功but"上半身呈现后仰状态"

    Key Changes from V13:
    1. flat_orientation: 1.0 → 2.5 (fix backward lean)
    2. upward: 0.5 → 1.5 (more upright)
    3. KEEP all other V13 settings (user: "其他都不需要变了")
    """

    def __post_init__(self):
        # Call V13 post_init to inherit all successful settings
        super().__post_init__()

        # ===================================================================
        # ONLY CHANGE: STRENGTHEN UPRIGHT POSTURE REWARDS
        # ===================================================================

        # 1. Increase flat_orientation (fix backward lean)
        if hasattr(self.rewards, 'flat_orientation'):
            self.rewards.flat_orientation.weight = 2.5  # From 1.0
        else:
            self.rewards.flat_orientation = RewTerm(
                func=isaaclab_mdp.flat_orientation,
                weight=2.5,
            )

        # 2. Increase upward (encourage more upright posture)
        if hasattr(self.rewards, 'upward'):
            self.rewards.upward.weight = 1.5  # From 0.5

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V14 CONFIG - FIX UPPER BODY POSTURE (LEANING BACKWARD)")
        print("="*80)
        print("")
        print("✅ V13 SUCCESSES (User feedback):")
        print("   '现在整体好了很多'")
        print("   - 会面对object (base_heading: 5.18)")
        print("   - 会在走到目标点之后再伸手 (reach_target_pos: 6.07)")
        print("   - lateral constraint working (lateral_velocity: -0.35)")
        print("   - distance improved: 1.48m")
        print("")
        print("❌ V13 REMAINING PROBLEM:")
        print("   '身体不直，上半身呈现后仰状态'")
        print("")
        print("🔧 V14 CHANGES (User: '其他都不需要变了'):")
        print("")
        print("   1. flat_orientation: 1.0 → 2.5")
        print("      - Stronger penalty for roll/pitch deviation")
        print("      - Fix backward lean")
        print("")
        print("   2. upward: 0.5 → 1.5")
        print("      - Encourage more upright z-axis orientation")
        print("")
        print("   3. KEEP all other V13 settings:")
        print("      - base_heading: 6.0 ✅")
        print("      - lateral_velocity: -1.5 ✅")
        print("      - feet_air_time: 0.6 (threshold: 0.25) ✅")
        print("      - joint_deviation_arms: -0.2 ✅")
        print("      - joint_deviation_hip: -0.15 ✅")
        print("      - reach_target_pos (gate_distance=1.0, ee_body_name) ✅")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   - Robot walks UPRIGHT (not leaning backward)")
        print("   - Still faces target")
        print("   - Still extends arm only at <1.0m")
        print("   - Still walks forward (not sideways)")
        print("   - Lower fall rate")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare to V13 (iter 2000):")
        print("   - flat_orientation: should increase from 0.42 to >0.8")
        print("   - upward: should increase from 1.34 to >1.8")
        print("   - illegal_contact: should decrease from 32.4% to <20%")
        print("   - Keep: base_heading ~5.2, reach_target_pos ~6.0")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Fix backward lean: 85%")
        print("   Maintain V13 successes: 95%")
        print("="*80)
        print("")
