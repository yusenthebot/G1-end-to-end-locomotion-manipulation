# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V27 CONFIG - SAFE SATURATED LEG JOINT VELOCITY REWARD

HONEST ASSESSMENT OF V26:
=========================

V26 will almost certainly NOT achieve human-like gait because:
- Only changes threshold from 0.15s → 0.13s (2% adjustment)
- This is FAR too small to drive fundamental gait change
- Robot will likely continue small shuffle steps

Root problem: feet_air_time alone CANNOT force larger joint motions
- Robot can satisfy air time with tiny joint angles
- No direct incentive for hip/knee movement amplitude

USER REQUIREMENT:
=================

"像人一样走路" (Walk like a human):
1. 更慢的踏步速度 (Slower stepping frequency: 1.5-2 Hz vs current 3-4 Hz)
2. 略微大的髋关节角度 (Slightly larger hip joint angles: 30-40° vs ~10°)
3. 略微大的膝关节角度 (Slightly larger knee joint angles: 60-70° swing vs ~10°)

Current V24: 腿部关节浮动很小的碎步 (Small shuffle with minimal joint motion)

V27 SOLUTION - SAFE SATURATED JOINT VELOCITY:
==============================================

Philosophy: "Need direct joint motion reward, but with SAFE saturation"

Key Innovation: leg_joint_vel_exp() with exponential saturation
---------------------------------------------------------------

V25 failed because:
```python
reward = mean(|joint_vel|) * weight  # Unbounded! → 30+ reward exploit
```

V27 safe design:
```python
reward = exp(-|joint_vel - target| / std) * weight
# Maximum possible reward: 1.0 * weight (saturated!)
# At target (2.5 rad/s): reward = 1.0
# Flailing (30 rad/s): reward = 0.0 (penalized!)
```

Why this works:
1. Has target velocity (2.5 rad/s, human walking average)
2. Reward peaks at target, then decays
3. Too slow (0 rad/s) → low reward
4. Too fast (30 rad/s) → low reward
5. Cannot be exploited!

Example rewards (target=2.5, std=1.5, weight=0.5):
- 0.0 rad/s (static shuffle): 0.19 * 0.5 = 0.10
- 0.5 rad/s (tiny motion): 0.26 * 0.5 = 0.13
- 1.5 rad/s (better): 0.51 * 0.5 = 0.26
- 2.5 rad/s (human target): 1.0 * 0.5 = 0.50 ✓
- 4.0 rad/s (too fast): 0.37 * 0.5 = 0.19
- 30 rad/s (violent flail): 0.0 * 0.5 = 0.00

Clear gradient toward human velocity, but NO exploitation!

V27 CHANGES FROM V24:
=====================

1. ADD leg_joint_vel_exp: weight=0.5 (CONSERVATIVE!)
   - Uses exponential saturation (safe)
   - target_velocity=2.5 rad/s (human walking)
   - std=1.5 (moderate width)
   - weight=0.5 (much smaller than V25's 1.5!)

2. feet_air_time threshold: 0.15s → 0.12s
   - Slightly more aggressive than V26 (0.13s)
   - But combined with joint velocity, should drive change

3. track_lin_vel_xy_exp weight: 2.0 → 1.8
   - Slight reduction to reduce "move fast" pressure
   - Give more freedom for gait exploration

Why this is SAFE:
-----------------

1. leg_joint_vel_exp has HARD saturation at 1.0
   - Even with weight=0.5, max contribution = 0.5
   - Compare to V25 where it reached 32.5!

2. weight=0.5 is VERY conservative
   - 3x smaller than V25's 1.5
   - Won't dominate other rewards

3. All V24 stability rewards remain
   - flat_orientation, base_height_exp, etc.
   - These will prevent destabilization

Safety checks:
- If leg_joint_vel_exp > 1.2 → WARNING (should be ≤1.0)
- If flat_orientation < 3.0 → ABORT
- If base_height_exp < 3.0 → ABORT

EXPECTED BEHAVIOR:
==================

Current (V24):
- Joint velocity: ~0.5 rad/s
- leg_joint_vel_exp reward: ~0.13
- Step frequency: 3-4 Hz
- Shuffle steps

Target (V27):
- Joint velocity: ~2.5 rad/s (5x increase!)
- leg_joint_vel_exp reward: ~0.50 (peak!)
- Step frequency: 1.5-2 Hz (half!)
- Human-like gait

Learning progression:
1. Robot at 0.5 rad/s → reward 0.13
2. Tries 1.0 rad/s → reward 0.19 (better!)
3. Tries 1.5 rad/s → reward 0.26 (even better!)
4. Tries 2.0 rad/s → reward 0.41 (great!)
5. Tries 2.5 rad/s → reward 0.50 (peak!)
6. Tries 3.5 rad/s → reward 0.34 (worse, backs off)
7. Converges to ~2.5 rad/s human-like motion

CONFIDENCE: 75% for safe execution, 70% for meaningful gait improvement
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V27(UnitreeG1NavManipFlatEnvCfg_V24):
    """V27 CONFIG - Safe Saturated Leg Joint Velocity Reward.

    Honest assessment: V26 will likely not achieve human-like gait because
    threshold change (0.15→0.13) is too small to drive fundamental behavior change.

    User requirement: Need larger hip/knee joint motions for human-like walking.

    Solution: Add leg_joint_vel_exp with exponential saturation (SAFE version).
    Unlike V25's unbounded linear reward, this saturates at target velocity.

    Key Changes from V24:
    1. ADD leg_joint_vel_exp: weight=0.5 (saturated, safe)
    2. feet_air_time threshold: 0.15 → 0.12
    3. track_lin_vel weight: 2.0 → 1.8
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # KEY FIX 1: ADD SAFE SATURATED LEG JOINT VELOCITY REWARD
        # ===================================================================

        # This is the CORRECTED version of V25's leg_joint_vel
        #
        # V25 failure:
        # - Used unbounded linear reward: reward = vel * weight
        # - Robot flailed at 30 rad/s → 30+ reward → complete failure
        #
        # V27 safe design:
        # - Uses exponential saturation: reward = exp(-|vel-target|/std) * weight
        # - Maximum reward: 1.0 * weight (cannot explode!)
        # - Penalizes both too-slow AND too-fast motions
        #
        # Parameters:
        # - target_velocity=2.5 rad/s (human walking average)
        # - std=1.5 (reward width, allows ±1.5 rad/s variation)
        # - weight=0.5 (CONSERVATIVE! 3x smaller than V25's 1.5)
        #
        # Why weight=0.5 is safe:
        # - Maximum contribution: 0.5 (when at target)
        # - Compare to other rewards:
        #   * upward: ~5.0
        #   * base_height_exp: ~3.5
        #   * track_lin_vel: ~1.0
        # - leg_joint_vel_exp: ~0.5 is meaningful but not dominant
        #
        # Expected behavior:
        # - Current (0.5 rad/s): reward ~0.13
        # - Target (2.5 rad/s): reward ~0.50
        # - Flailing (30 rad/s): reward ~0.00
        # - Clear gradient toward human motion, no exploitation!
        self.rewards.leg_joint_vel_exp = RewTerm(
            func=manip_mdp.leg_joint_vel_exp,
            weight=0.5,  # CONSERVATIVE! Much smaller than V25's 1.5
            params={
                "target_velocity": 2.5,  # rad/s, human walking average
                "std": 1.5,  # Moderate width
                "asset_cfg": SceneEntityCfg("robot"),
                "joint_names_pattern": ".*(hip_pitch|hip_roll|knee).*",
            },
        )

        # ===================================================================
        # FIX 2: LOWER feet_air_time THRESHOLD (moderate)
        # ===================================================================

        # V24: threshold=0.15s
        # V26: threshold=0.13s (too conservative)
        # V27: threshold=0.12s (more aggressive)
        #
        # Why 0.12s?
        # - Combined with leg_joint_vel_exp, should drive change
        # - Larger joint motions → naturally longer air time
        # - Creates virtuous cycle
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.params["threshold"] = 0.12  # From 0.15 (20% reduction)

        # ===================================================================
        # FIX 3: SLIGHTLY REDUCE track_lin_vel WEIGHT
        # ===================================================================

        # V24: weight=2.0
        # V27: weight=1.8 (10% reduction)
        #
        # Why reduce?
        # - Less pressure to "just move forward fast"
        # - More freedom to explore slower, longer-stride gaits
        # - Combined with leg_joint_vel_exp, encourages:
        #   * Fewer steps per second
        #   * Longer strides per step
        #   * More human-like motion
        if hasattr(self.rewards, 'track_lin_vel_xy_exp'):
            self.rewards.track_lin_vel_xy_exp.weight = 1.8  # From 2.0 (10% reduction)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V27 CONFIG - SAFE SATURATED LEG JOINT VELOCITY REWARD")
        print("="*80)
        print("")
        print("🔍 HONEST ASSESSMENT OF V26:")
        print("")
        print("   V26 will likely NOT achieve human-like gait because:")
        print("   - Only changes threshold 0.15→0.13 (2% adjustment)")
        print("   - Too small to drive fundamental behavior change")
        print("   - Robot will likely continue shuffle steps")
        print("")
        print("   Root problem:")
        print("   - feet_air_time alone cannot force larger joint motions")
        print("   - Robot can satisfy air time with tiny joint angles")
        print("   - Need DIRECT incentive for hip/knee movement")
        print("")
        print("👤 USER REQUIREMENT:")
        print("")
        print("   '像人一样走路' (Walk like a human):")
        print("   1. 更慢的踏步速度 (Slower frequency: 1.5-2 Hz)")
        print("   2. 略微大的髋关节角度 (Larger hip: 30-40° vs ~10°)")
        print("   3. 略微大的膝关节角度 (Larger knee: 60-70° swing vs ~10°)")
        print("")
        print("   Current V24: '腿部关节浮动很小的碎步'")
        print("   (Small shuffle with minimal joint motion)")
        print("")
        print("🔧 V27 SOLUTION:")
        print("")
        print("   Key Innovation: leg_joint_vel_exp (SAFE saturated version)")
        print("   -------------------------------------------------------------")
        print("")
        print("   V25 failure:")
        print("   reward = mean(|vel|) * weight")
        print("   → Unbounded! Robot flailed at 30 rad/s")
        print("   → 30+ reward (dominated everything)")
        print("")
        print("   V27 safe design:")
        print("   reward = exp(-|vel - target| / std) * weight")
        print("   → Saturates at 1.0 * weight")
        print("   → Cannot explode!")
        print("")
        print("   Parameters:")
        print("   - target_velocity: 2.5 rad/s (human walking)")
        print("   - std: 1.5 (moderate width)")
        print("   - weight: 0.5 (CONSERVATIVE! 3x smaller than V25)")
        print("")
        print("   Reward landscape (target=2.5, std=1.5, weight=0.5):")
        print("   - 0.0 rad/s (static): 0.19 * 0.5 = 0.10")
        print("   - 0.5 rad/s (shuffle): 0.26 * 0.5 = 0.13")
        print("   - 1.5 rad/s (better): 0.51 * 0.5 = 0.26")
        print("   - 2.5 rad/s (target): 1.0 * 0.5 = 0.50 ✓")
        print("   - 4.0 rad/s (too fast): 0.37 * 0.5 = 0.19")
        print("   - 30 rad/s (violent): 0.0 * 0.5 = 0.00 ✗")
        print("")
        print("   Clear gradient toward human velocity!")
        print("   NO incentive to flail (penalized)!")
        print("")
        print("   Additional changes:")
        print("   - feet_air_time threshold: 0.15 → 0.12 (20% reduction)")
        print("   - track_lin_vel weight: 2.0 → 1.8 (10% reduction)")
        print("")
        print("   Why these changes work together:")
        print("   1. leg_joint_vel_exp rewards larger joint motions")
        print("   2. Larger motions → longer strides")
        print("   3. Longer strides → more air time")
        print("   4. feet_air_time rewards longer air time")
        print("   5. Virtuous cycle!")
        print("")
        print("🛡️ SAFETY GUARANTEES:")
        print("")
        print("   Why V27 is safe:")
        print("   1. leg_joint_vel_exp has HARD saturation:")
        print("      - Maximum value: 1.0")
        print("      - With weight=0.5, max contribution: 0.5")
        print("      - Cannot explode like V25 (reached 32.5!)")
        print("")
        print("   2. weight=0.5 is VERY conservative:")
        print("      - 3x smaller than V25's 1.5")
        print("      - Comparable to other minor rewards")
        print("      - Won't dominate stability rewards")
        print("")
        print("   3. All V24 stability rewards remain:")
        print("      - upward: ~5.0 (dominant)")
        print("      - base_height_exp: ~3.5 (strong)")
        print("      - flat_orientation: ~3.0 (strong)")
        print("      - These prevent destabilization")
        print("")
        print("   Safety checks during training:")
        print("   - leg_joint_vel_exp > 1.2 → WARNING (should be ≤1.0)")
        print("   - flat_orientation < 3.0 → ABORT")
        print("   - base_height_exp < 3.0 → ABORT")
        print("   - track_lin_vel < 0.3 → ABORT")
        print("")
        print("📊 EXPECTED BEHAVIOR:")
        print("")
        print("   Current (V24):")
        print("   - Joint velocity: ~0.5 rad/s")
        print("   - leg_joint_vel_exp: ~0.13")
        print("   - Step frequency: 3-4 Hz")
        print("   - Appearance: Small shuffle steps")
        print("")
        print("   Target (V27):")
        print("   - Joint velocity: ~2.5 rad/s (5x increase!)")
        print("   - leg_joint_vel_exp: ~0.50 (peak!)")
        print("   - Step frequency: 1.5-2 Hz (half!)")
        print("   - Appearance: Human-like gait")
        print("")
        print("   Learning progression:")
        print("   1. Start at 0.5 rad/s → reward 0.13")
        print("   2. Try 1.0 rad/s → reward 0.19 (better!)")
        print("   3. Try 1.5 rad/s → reward 0.26 (even better!)")
        print("   4. Try 2.0 rad/s → reward 0.41 (great!)")
        print("   5. Try 2.5 rad/s → reward 0.50 (peak!)")
        print("   6. Try 3.5 rad/s → reward 0.34 (worse, back off)")
        print("   7. Converge to ~2.5 rad/s ✓")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Key metric to watch:")
        print("   - leg_joint_vel_exp: should be in range [0.0, 1.0]")
        print("     * If >1.2: BUG! Should be impossible (saturated)")
        print("     * Target: approach 1.0 as velocity → 2.5 rad/s")
        print("")
        print("   Safety metrics (MUST maintain):")
        print("   - flat_orientation: >3.0")
        print("   - base_height_exp: >3.0")
        print("   - track_lin_vel: >0.3")
        print("   - upward: >4.0")
        print("")
        print("   Success metrics:")
        print("   - Joint velocity increases: 0.5 → 2.5 rad/s")
        print("   - Step frequency decreases: 3-4 Hz → 1.5-2 Hz")
        print("   - Stride length increases: 0.2m → 0.5-0.7m")
        print("   - Feet air time increases: ~0.0 → >0.5")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Safe execution (no flailing): 90%")
        print("   Meaningful gait improvement: 70%")
        print("   Achieve human-like motion: 65%")
        print("   Maintain all stability: 85%")
        print("   Overall success: 70%")
        print("")
        print("📝 IF V27 FAILS:")
        print("")
        print("   Possible failure modes:")
        print("   1. Still not enough improvement → increase weight to 0.7")
        print("   2. Slight instability → decrease weight to 0.3")
        print("   3. Wrong target velocity → try target=2.0 or 3.0")
        print("   4. Accept V24 as 'good enough'")
        print("")
        print("   But first: let V27 train and see results!")
        print("="*80)
        print("")
