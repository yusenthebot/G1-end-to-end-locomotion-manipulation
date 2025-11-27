# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V16 CONFIG - GAIT QUALITY OPTIMIZATION

USER FEEDBACK (V15 Training 8000 iters):
========================================

✅ V15 SUCCESSES (User: "整体还不错...v15很好，以及大致完成需要的状态"):
----------------------------------------------------------
- reach_target_pos: 7.64 (manipulation working!)
- base_heading: 5.75 (facing target correctly)
- upward: 5.59 (upright posture maintained)
- distance: 0.39m (very close to target!)
- illegal_contact: 11.96% (much better than V14's 29.7%)
- joint_deviation_torso: -0.12 (torso constraint working, 5x stronger than V14)
- Core task SUCCESS: Face → Walk → Reach ✅

❌ V15 GAIT PROBLEMS (User: "只是需要优化一些步态"):
-----------------------------------------------
1. "膝盖间距更加像人（现在有点内扣）" - Knee inward rotation
2. "小碎步" - Short choppy steps (feet_air_time: 0.0036 not working)
3. "屈膝过度" - Excessive knee bending (no height constraint)
4. "提早伸手" - Premature arm extension (gate_distance=1.0m too early)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

PROBLEM 1: 膝盖内扣 (Knee Inward Rotation)
-------------------------------------------
Current: joint_deviation_hip: -0.15 (V13 setting)

Root Cause:
- Hip joint (especially hip_yaw and hip_roll) not constrained enough
- Robot learns inward knee rotation to optimize other rewards
- Hip constraint (-0.15) too weak compared to other rewards (upward: 5.59!)

Solution:
- Increase joint_deviation_hip: -0.15 → -0.3 (2x stronger)
- Force hips to stay in more neutral, human-like position

PROBLEM 2: 小碎步 (Short Choppy Steps)
---------------------------------------
V15 Data:
- feet_air_time: 0.0036 (almost zero!)
- episode_length: 2204 steps
- distance traveled: ~5-10m
- Estimated: ~0.025-0.04m per step (very short!)

Root Cause:
- feet_air_time reward not working (0.0036)
- Current: weight=0.6, threshold=0.25s
- Threshold 0.25s too hard to achieve OR weight too weak
- Robot learns fast small steps instead of normal strides

Solution:
- Increase feet_air_time weight: 0.6 → 1.0 (stronger incentive)
- Reduce threshold: 0.25s → 0.2s (easier to achieve)
- This should encourage longer strides with proper swing phase

PROBLEM 3: 屈膝过度 (Excessive Knee Bending)
---------------------------------------------
V15 Missing: No base_height constraint

Root Cause:
- Robot lowers center of mass for stability
- No reward to maintain upright standing height
- Leads to bent-knee walking posture

Solution:
- Add base_height_l2 reward (weight: 2.0, target_height: 0.73m)
- G1 nominal standing height ~0.73m (to be verified)
- Force robot to maintain proper standing height

PROBLEM 4: 提早伸手 (Premature Arm Extension)
----------------------------------------------
V15 Setting:
- gate_distance: 1.0m
- Gate ramps from 1.0m to 0.5m

User wants:
- Extend arm even closer to target

Solution:
- Reduce gate_distance: 1.0m → 0.5m
- New gate: ramps from 0.5m to 0m
- Robot will only extend arm when very close (<0.5m)

V16 SOLUTION SUMMARY:
=====================

Philosophy: "Task Success Achieved, Now Polish Gait Quality"

Key Changes from V15:
1. joint_deviation_hip: -0.15 → -0.3 (fix knee inward rotation)
2. feet_air_time: weight 0.6→1.0, threshold 0.25→0.2 (fix choppy steps)
3. ADD base_height_l2: weight 2.0, target 0.73m (fix excessive knee bending)
4. gate_distance: 1.0m → 0.5m (fix premature arm extension)
5. KEEP all V15 successes (torso: -0.5, flat_orientation: 2.5, upward: 1.5, etc.)

Expected Behavior:
------------------
- Wider knee spacing (less inward rotation)
- Longer strides (reduced step count)
- More upright standing height (less knee bending)
- Arm extension only when <0.5m from target
- Maintain V15's core task success

CONFIDENCE: 80% for gait improvement, 95% for maintaining task success
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v15 import UnitreeG1NavManipFlatEnvCfg_V15


@configclass
class UnitreeG1NavManipFlatEnvCfg_V16(UnitreeG1NavManipFlatEnvCfg_V15):
    """V16 CONFIG - Gait Quality Optimization.

    User feedback: V15 core task works great, but needs gait polish:
    1. Fix knee inward rotation (内扣)
    2. Fix short choppy steps (小碎步)
    3. Fix excessive knee bending (屈膝过度)
    4. Fix premature arm extension (提早伸手)

    Key Changes from V15:
    1. joint_deviation_hip: -0.15 → -0.3 (2x stronger)
    2. feet_air_time: weight 0.6→1.0, threshold 0.25→0.2
    3. ADD base_height_l2: weight 2.0, target_height 0.73m
    4. gate_distance: 1.0m → 0.5m
    """

    def __post_init__(self):
        # Call V15 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # FIX 1: STRENGTHEN HIP CONSTRAINT (PREVENT KNEE INWARD ROTATION)
        # ===================================================================

        # V15: -0.15 (too weak, allows knee inward rotation)
        # V16: -0.3 (2x stronger, force neutral hip position)
        if hasattr(self.rewards, 'joint_deviation_hip'):
            self.rewards.joint_deviation_hip.weight = -0.3  # From -0.15

        # ===================================================================
        # FIX 2: OPTIMIZE FEET_AIR_TIME (FIX SHORT CHOPPY STEPS)
        # ===================================================================

        # V15: weight=0.6, threshold=0.25s → feet_air_time: 0.0036 (not working!)
        # V16: Increase weight AND reduce threshold for better swing phase
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 1.0  # From 0.6 (stronger incentive)
            self.rewards.feet_air_time.params["threshold"] = 0.2  # From 0.25 (easier to achieve)

        # ===================================================================
        # FIX 3: ADD BASE HEIGHT CONSTRAINT (PREVENT EXCESSIVE KNEE BENDING)
        # ===================================================================

        # V15: Missing base_height → robot crouches
        # V16: Add base_height constraint to maintain upright standing
        self.rewards.base_height_l2 = RewTerm(
            func=isaaclab_mdp.base_height_l2,
            weight=2.0,
            params={
                "asset_cfg": SceneEntityCfg("robot"),
                "target_height": 0.73,  # G1's nominal standing height (approximate)
            },
        )

        # ===================================================================
        # FIX 4: TIGHTEN GATE DISTANCE (PREVENT PREMATURE ARM EXTENSION)
        # ===================================================================

        # V15: gate_distance=1.0m (arm extends at 1.0-0.5m)
        # V16: gate_distance=0.5m (arm extends at 0.5-0.0m)
        if hasattr(self.rewards, 'reach_target_pos'):
            self.rewards.reach_target_pos.params["gate_distance"] = 0.5  # From 1.0m

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V16 CONFIG - GAIT QUALITY OPTIMIZATION")
        print("="*80)
        print("")
        print("✅ V15 SUCCESSES (User: '整体还不错...v15很好'):")
        print("   - Core task working: Face → Walk → Reach ✅")
        print("   - reach_target_pos: 7.64 ✅")
        print("   - base_heading: 5.75 ✅")
        print("   - upward: 5.59 ✅")
        print("   - distance: 0.39m ✅")
        print("   - illegal_contact: 11.96% (improved from V14's 29.7%)")
        print("")
        print("❌ V15 GAIT PROBLEMS (User: '只是需要优化一些步态'):")
        print("   1. 膝盖内扣 (knee inward rotation)")
        print("   2. 小碎步 (feet_air_time: 0.0036, not working)")
        print("   3. 屈膝过度 (no base_height constraint)")
        print("   4. 提早伸手 (gate_distance=1.0m too early)")
        print("")
        print("🔧 V16 GAIT FIXES:")
        print("")
        print("   1. joint_deviation_hip: -0.15 → -0.3 (2x stronger)")
        print("      - Fix knee inward rotation")
        print("      - Force more neutral hip position")
        print("")
        print("   2. feet_air_time optimization:")
        print("      - weight: 0.6 → 1.0 (stronger incentive)")
        print("      - threshold: 0.25s → 0.2s (easier to achieve)")
        print("      - Fix short choppy steps")
        print("")
        print("   3. ADD base_height_l2: weight 2.0, target 0.73m")
        print("      - Maintain upright standing height")
        print("      - Prevent excessive knee bending")
        print("")
        print("   4. gate_distance: 1.0m → 0.5m")
        print("      - Arm extends only when <0.5m from target")
        print("      - More conservative manipulation initiation")
        print("")
        print("   5. KEEP all V15 successes:")
        print("      - joint_deviation_torso: -0.5 ✅")
        print("      - flat_orientation: 2.5 ✅")
        print("      - upward: 1.5 ✅")
        print("      - base_heading: 6.0 ✅")
        print("      - lateral_velocity: -1.5 ✅")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   - Wider knee spacing (less inward rotation)")
        print("   - Longer strides (better feet_air_time)")
        print("   - More upright posture (base_height maintained)")
        print("   - Later arm extension (<0.5m instead of <1.0m)")
        print("   - Maintain all V15 core task successes")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare to V15 (iter 8000):")
        print("   - feet_air_time: should increase from 0.0036 to >0.2")
        print("   - joint_deviation_hip: should increase from -0.27 to ~-0.5")
        print("   - base_height_l2: new reward, target ~2.0")
        print("   - reach_target_pos: should activate later (when closer)")
        print("   - Maintain: base_heading ~5.7, upward ~5.6")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Gait improvement: 80%")
        print("   Maintain task success: 95%")
        print("="*80)
        print("")
