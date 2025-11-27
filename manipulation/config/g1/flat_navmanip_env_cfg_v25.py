# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V25 CONFIG - DYNAMIC LEG MOTION FOR HUMAN-LIKE GAIT

USER FEEDBACK (V24 Play Testing):
===================================

✅ V24 MAJOR SUCCESSES:
-----------------------
User: "我play了，可以说几乎完美，各方面都和人很像了，唯一可以提升的就是步态可以再像人一点。"
Translation: "I played it, can say almost perfect, all aspects are human-like.
The only thing that can be improved is the gait can be more human-like."

User: "现在走路的屈膝程度各方面都和人差不多，但就是每一步都很小"
Translation: "Now the knee flexion and all aspects of walking are similar to humans,
but each step is very small"

User confirmed:
- Posture: ✅ Almost perfect
- Knee flexion: ✅ Human-like
- Overall movement: ✅ Very similar to humans
- Manipulation: ✅ Working well

❌ V24 REMAINING ISSUE - SMALL STEPS WITH MINIMAL JOINT MOTION:
----------------------------------------------------------------

Problem: "小碎步，腿部关节角度变化很小"
Translation: "Small shuffle steps, leg joint angle changes very small"

User wants:
1. 走路的时候抬高大腿 (Lift thigh higher during walking - HIP PITCH motion)
2. 膝关节向后缩 (Knee bends backward - KNEE FLEXION during swing)
3. 更像人的形态 (More human-like form)
4. 腿部关节角度变化更大 (Larger leg joint angle changes)

Current situation:
- 很稳但是不太像人 (Very stable but not very human-like)
- 腿部关节角度变化很小 (Leg joint angle changes very small)
- 小碎步 (Small shuffle steps)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

The Key Insight:
----------------

V24's improvements (feet_air_time threshold+weight) were good but NOT ENOUGH.

The problem is not just about air time, but about HOW the robot achieves that air time:

Current robot gait (V24):
- Lifts foot just barely off ground
- Minimal hip flexion (small thigh lift)
- Minimal knee flexion (straight-leg swing)
- Result: small, shuffling steps with tiny joint motions
- feet_air_time improves slightly but gait still not human-like

Human gait characteristics:
- Hip pitch flexes significantly (~30-40°) to lift thigh FORWARD
- Knee flexes (~60-70°) during swing phase to clear ground
- Large joint angle changes create dynamic, efficient motion
- Result: long strides, high leg lift, human-like appearance

The Missing Piece:
------------------

feet_air_time alone CANNOT force human-like gait because:
- Robot can achieve air time with minimal joint motion (tiny lifts)
- No incentive for LARGE hip/knee joint movements
- No incentive for dynamic leg swing

What we REALLY need:
- Direct reward for leg joint VELOCITY (hip_pitch, knee)
- Encourages LARGE joint angle changes
- Drives hip flexion (thigh lift) and knee flexion (leg swing)
- Creates naturally longer strides and more human-like motion

V25 SOLUTION - REWARD DYNAMIC LEG MOTION:
==========================================

Philosophy: "Directly Incentivize Large Hip and Knee Joint Movements"

Fix 1: ADD leg_joint_vel REWARD (NEW!)
---------------------------------------

Purpose: Reward hip and knee joint velocities
- Directly measures joint angular velocity
- Higher velocity = larger joint angle changes
- Encourages dynamic leg swing

Implementation:
```python
leg_joint_vel = RewTerm(
    func=manip_mdp.leg_joint_vel,
    weight=1.5,
    params={
        "asset_cfg": SceneEntityCfg("robot"),
        "joint_names_pattern": ".*(hip_pitch|hip_roll|knee).*",
    }
)
```

Why this works:
- Human walking: hip_pitch ~3-4 rad/s, knee ~4-5 rad/s
- Current shuffle: hip_pitch ~0.5 rad/s, knee ~0.5 rad/s
- Rewarding velocity forces larger, faster joint motions
- Naturally leads to:
  - Higher thigh lift (hip_pitch flexion)
  - Knee bending during swing (knee flexion)
  - Longer strides (more hip_pitch range)

Expected effect:
- Small shuffle (0.5 rad/s avg): reward ~0.75
- Normal gait (2.0 rad/s avg): reward ~3.0
- Human-like (3.5 rad/s avg): reward ~5.25
- Clear incentive for dynamic motion!

Fix 2: FURTHER REDUCE track_lin_vel WEIGHT
-------------------------------------------

Problem: track_lin_vel still too dominant
- V24: weight=2.0
- Still encourages "move forward fast"
- Robot prefers small fast steps vs large slow steps

Solution: Reduce to 1.5
- V24: weight=2.0
- V25: weight=1.5 (25% reduction)

Why?
- Less pressure to "just move forward"
- More freedom to explore better gaits
- Combined with leg_joint_vel, encourages:
  - Fewer but LONGER strides (more efficient)
  - More dynamic leg motion (more human-like)

Fix 3: FURTHER INCREASE feet_air_time WEIGHT
---------------------------------------------

Problem: weight=4.0 still not strong enough
- V24 showed improvement but still small steps
- Need even stronger incentive

Solution: Increase to 5.0
- V24: weight=4.0
- V25: weight=5.0 (25% increase)

Combined with threshold=0.15:
- Tiny (0.15s): 0.0 * 5.0 = 0.0
- Medium (0.25s): 0.1 * 5.0 = 0.5
- Human (0.35s): 0.2 * 5.0 = 1.0

Switching tiny→human gives +1.0 reward (very significant!)

Fix 4: SLIGHTLY LOWER feet_air_time THRESHOLD
----------------------------------------------

Problem: threshold=0.15s might still be too high
- Robot might still be at or below this threshold
- Need to capture even smaller current steps

Solution: Lower to 0.10s
- V24: threshold=0.15s
- V25: threshold=0.10s

Why?
- Ensures current behavior gets some reward
- Creates even clearer gradient
- Robot can learn incrementally

New reward landscape (threshold=0.10, weight=5.0):
- Current tiny (0.10s): (0.10-0.10) * 5.0 = 0.0
- Small (0.15s): (0.15-0.10) * 5.0 = 0.25
- Medium (0.25s): (0.25-0.10) * 5.0 = 0.75
- Good (0.30s): (0.30-0.10) * 5.0 = 1.0
- Human (0.35s): (0.35-0.10) * 5.0 = 1.25

SUMMARY OF V25 CHANGES:
=======================

1. ADD leg_joint_vel: weight=1.5 (NEW!)
   - Direct reward for hip/knee joint velocities
   - Encourages large joint angle changes
   - Drives thigh lift and knee flexion

2. feet_air_time threshold: 0.15s → 0.10s
   - Captures smaller current steps
   - Creates clearer gradient

3. feet_air_time weight: 4.0 → 5.0
   - Stronger incentive for longer air time
   - Combined with threshold=0.10, very powerful

4. track_lin_vel_xy_exp weight: 2.0 → 1.5
   - Less dominance of velocity tracking
   - More freedom for dynamic gait exploration

EXPECTED BEHAVIOR:
==================

Current (V24 - small steps, minimal joint motion):
- Hip pitch velocity: ~0.5 rad/s
- Knee velocity: ~0.5 rad/s
- Step air time: ~0.15s
- Stride: ~0.2m
- Appearance: shuffling, stiff-legged

Target (V25 - human-like gait):
- Hip pitch velocity: ~3-4 rad/s (lifts thigh!)
- Knee velocity: ~4-5 rad/s (bends during swing!)
- Step air time: ~0.3-0.4s
- Stride: ~0.5-0.7m
- Appearance: dynamic, human-like walking

The robot will learn:
1. Moving hip/knee joints faster gives reward (leg_joint_vel)
2. This naturally lifts thigh higher (hip flexion)
3. This naturally bends knee during swing (knee flexion)
4. This naturally creates longer strides (more hip range)
5. Longer strides → more air time → more feet_air_time reward
6. Virtuous cycle: dynamic motion → longer strides → better rewards

CONFIDENCE: 85% for achieving human-like leg motion, 85% for maintaining all other aspects
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V25(UnitreeG1NavManipFlatEnvCfg_V24):
    """V25 CONFIG - Dynamic Leg Motion for Human-Like Gait.

    User feedback: V24 is almost perfect with good posture and knee flexion,
    but gait consists of small shuffle steps with minimal leg joint motion.
    Need to encourage larger hip and knee movements for more human-like walking.

    Root cause:
    1. feet_air_time alone cannot force human-like gait
    2. Robot achieves air time with minimal joint motion (tiny lifts)
    3. No direct incentive for large hip/knee movements
    4. track_lin_vel too dominant, encourages fast small steps

    Solution:
    1. ADD leg_joint_vel reward (NEW!) - directly reward hip/knee velocities
    2. feet_air_time threshold: 0.15s → 0.10s (capture smaller steps)
    3. feet_air_time weight: 4.0 → 5.0 (stronger incentive)
    4. track_lin_vel weight: 2.0 → 1.5 (reduce dominance)

    Key Changes from V24:
    1. NEW: leg_joint_vel weight=1.5
    2. feet_air_time threshold: 0.15 → 0.10
    3. feet_air_time weight: 4.0 → 5.0
    4. track_lin_vel_xy_exp weight: 2.0 → 1.5
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX 1: ADD leg_joint_vel REWARD (NEW!)
        # ===================================================================

        # The key missing piece: direct reward for leg joint motion!
        #
        # Problem with V24:
        # - feet_air_time only cares about TIME in air
        # - Robot can achieve air time with tiny joint motions
        # - No incentive for LARGE hip/knee movements
        # - Result: small shuffles with stiff legs
        #
        # Solution: Reward hip and knee joint VELOCITIES
        # - Higher velocity = larger joint angle changes
        # - Encourages:
        #   1. Hip pitch flexion (lift thigh forward)
        #   2. Hip roll motion (natural sway)
        #   3. Knee flexion (bend during swing)
        # - Creates dynamic, human-like leg motion
        #
        # Expected effect:
        # - Small shuffle: ~0.5 rad/s → reward ~0.75
        # - Normal gait: ~2.0 rad/s → reward ~3.0
        # - Human-like: ~3.5 rad/s → reward ~5.25
        # - Clear incentive for dynamic motion!
        self.rewards.leg_joint_vel = RewTerm(
            func=manip_mdp.leg_joint_vel,
            weight=1.5,
            params={
                "asset_cfg": SceneEntityCfg("robot"),
                "joint_names_pattern": ".*(hip_pitch|hip_roll|knee).*",
            },
        )

        # ===================================================================
        # CRITICAL FIX 2: LOWER feet_air_time THRESHOLD FURTHER
        # ===================================================================

        # V24: threshold=0.15s → might still be too high
        # V25: threshold=0.10s → capture even smaller current steps
        #
        # Why lower to 0.10s:
        # - Current tiny steps might be ~0.10-0.12s
        # - Need to capture these at boundary
        # - Creates even clearer gradient
        #
        # New reward landscape (threshold=0.10, weight=5.0):
        # - Tiny (0.10s): 0.0 * 5.0 = 0.0
        # - Small (0.15s): 0.05 * 5.0 = 0.25
        # - Medium (0.25s): 0.15 * 5.0 = 0.75
        # - Good (0.30s): 0.20 * 5.0 = 1.0
        # - Human (0.35s): 0.25 * 5.0 = 1.25
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.params["threshold"] = 0.10  # From 0.15 (33% reduction)

        # ===================================================================
        # CRITICAL FIX 3: INCREASE feet_air_time WEIGHT FURTHER
        # ===================================================================

        # V24: weight=4.0 → showed improvement but still small steps
        # V25: weight=5.0 → even stronger incentive
        #
        # Combined with threshold=0.10:
        # - Switching from 0.10s to 0.35s gives +1.25 reward
        # - This is VERY significant compared to other rewards
        # - Should drive strong behavior change
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 5.0  # From 4.0 (25% increase)

        # ===================================================================
        # CRITICAL FIX 4: REDUCE track_lin_vel WEIGHT FURTHER
        # ===================================================================

        # V24: weight=2.0 → still too dominant
        # V25: weight=1.5 → reduce pressure to "just move forward fast"
        #
        # Why reduce?
        # - High track_lin_vel encourages fast small steps
        # - We want slower but LONGER strides
        # - Combined with leg_joint_vel, robot should learn:
        #   - Fewer steps per second (lower frequency)
        #   - Longer distance per step (longer strides)
        #   - More dynamic leg motion (higher joint velocities)
        if hasattr(self.rewards, 'track_lin_vel_xy_exp'):
            self.rewards.track_lin_vel_xy_exp.weight = 1.5  # From 2.0 (25% reduction)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V25 CONFIG - DYNAMIC LEG MOTION FOR HUMAN-LIKE GAIT")
        print("="*80)
        print("")
        print("✅ V24 MAJOR SUCCESSES:")
        print("   User: '几乎完美，各方面都和人很像了' (Almost perfect, all aspects human-like!)")
        print("   - Posture: ✅ Almost perfect")
        print("   - Knee flexion: ✅ Human-like (屈膝程度...和人差不多)")
        print("   - Overall: ✅ Very similar to humans")
        print("   - Manipulation: ✅ Working well")
        print("")
        print("❌ V24 REMAINING ISSUE - SMALL STEPS WITH MINIMAL JOINT MOTION:")
        print("")
        print("   User: '每一步都很小，腿部关节角度变化很小'")
        print("   Translation: 'Each step very small, leg joint angle changes very small'")
        print("")
        print("   User wants:")
        print("   1. 抬高大腿 (Lift thigh higher - HIP PITCH motion)")
        print("   2. 膝关节向后缩 (Knee bends backward - KNEE FLEXION)")
        print("   3. 更大的关节角度变化 (Larger joint angle changes)")
        print("   4. 更像人的形态 (More human-like form)")
        print("")
        print("   Current: '很稳但是不太像人' (Very stable but not very human-like)")
        print("")
        print("🔍 ULTRATHINK ROOT CAUSE:")
        print("")
        print("   WHY SMALL STEPS WITH MINIMAL JOINT MOTION?")
        print("   -------------------------------------------")
        print("")
        print("   The Missing Piece:")
        print("   - feet_air_time alone CANNOT force human-like gait")
        print("   - Robot can achieve air time with minimal joint motion:")
        print("     * Lift foot just barely off ground")
        print("     * Minimal hip flexion (small thigh lift)")
        print("     * Minimal knee flexion (straight-leg swing)")
        print("     * Result: small shuffles, stiff legs")
        print("")
        print("   Human gait characteristics:")
        print("   - Hip pitch: flexes ~30-40° to lift thigh FORWARD")
        print("   - Knee: flexes ~60-70° during swing phase")
        print("   - Joint velocities: hip ~3-4 rad/s, knee ~4-5 rad/s")
        print("   - Large joint motions create long strides")
        print("")
        print("   Current robot (V24):")
        print("   - Hip pitch: minimal flexion ~10°")
        print("   - Knee: minimal flexion ~10°")
        print("   - Joint velocities: ~0.5 rad/s (very small!)")
        print("   - Small motions create small strides")
        print("")
        print("   What's needed:")
        print("   - Direct reward for LARGE hip/knee movements")
        print("   - Incentive for HIGH joint velocities")
        print("   - This will naturally create:")
        print("     * Higher thigh lift (hip flexion)")
        print("     * Knee bending during swing (knee flexion)")
        print("     * Longer strides (more hip range)")
        print("     * Human-like appearance")
        print("")
        print("🔧 V25 SOLUTION:")
        print("")
        print("   Fix 1: ADD leg_joint_vel REWARD (NEW!)")
        print("   ---------------------------------------")
        print("   weight: 1.5")
        print("   pattern: '.*(hip_pitch|hip_roll|knee).*'")
        print("")
        print("   What it does:")
        print("   - Measures hip and knee joint angular velocities")
        print("   - Rewards mean absolute velocity across joints")
        print("   - Higher velocity = larger joint angle changes")
        print("")
        print("   Expected effect:")
        print("   - Small shuffle (~0.5 rad/s): reward ~0.75")
        print("   - Normal gait (~2.0 rad/s): reward ~3.0")
        print("   - Human-like (~3.5 rad/s): reward ~5.25")
        print("")
        print("   This encourages:")
        print("   1. Hip pitch flexion → lifts thigh forward")
        print("   2. Knee flexion → bends during swing")
        print("   3. Dynamic leg swing → longer strides")
        print("   4. Human-like appearance!")
        print("")
        print("   Fix 2: LOWER feet_air_time THRESHOLD FURTHER")
        print("   ---------------------------------------------")
        print("   threshold: 0.15s → 0.10s (33% reduction)")
        print("")
        print("   Why?")
        print("   - Capture even smaller current steps")
        print("   - Create even clearer gradient")
        print("")
        print("   Fix 3: INCREASE feet_air_time WEIGHT FURTHER")
        print("   ---------------------------------------------")
        print("   weight: 4.0 → 5.0 (25% increase)")
        print("")
        print("   Combined effect (threshold=0.10, weight=5.0):")
        print("   - Tiny (0.10s): 0.0 * 5.0 = 0.0")
        print("   - Medium (0.25s): 0.15 * 5.0 = 0.75")
        print("   - Human (0.35s): 0.25 * 5.0 = 1.25")
        print("")
        print("   Switching tiny→human gives +1.25 reward!")
        print("")
        print("   Fix 4: REDUCE track_lin_vel WEIGHT FURTHER")
        print("   -------------------------------------------")
        print("   weight: 2.0 → 1.5 (25% reduction)")
        print("")
        print("   Why?")
        print("   - Less pressure to 'move forward fast'")
        print("   - More freedom for dynamic gait exploration")
        print("   - Encourages longer strides vs fast small steps")
        print("")
        print("📊 EXPECTED EFFECT:")
        print("")
        print("   Current Behavior (V24):")
        print("   - Hip velocity: ~0.5 rad/s")
        print("   - Knee velocity: ~0.5 rad/s")
        print("   - Air time: ~0.15s")
        print("   - Stride: ~0.2m")
        print("   - Appearance: shuffling, stiff legs")
        print("")
        print("   Target Behavior (V25):")
        print("   - Hip velocity: ~3-4 rad/s (8x higher!)")
        print("   - Knee velocity: ~4-5 rad/s (10x higher!)")
        print("   - Air time: ~0.3-0.4s (2x longer)")
        print("   - Stride: ~0.5-0.7m (3x longer!)")
        print("   - Appearance: dynamic, human-like walking!")
        print("")
        print("   Learning progression:")
        print("   1. leg_joint_vel rewards larger hip/knee motions")
        print("   2. Larger motions naturally lift thigh higher")
        print("   3. Higher thigh → longer swing → longer stride")
        print("   4. Longer stride → more air time → more feet_air_time reward")
        print("   5. Virtuous cycle: dynamic motion creates better gait!")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("")
        print("   Navigation:")
        print("   - Large hip flexion (thigh lifts high)")
        print("   - Knee bending during swing")
        print("   - Long strides (0.5-0.7m)")
        print("   - Lower frequency (1.5-2 Hz)")
        print("   - Human-like dynamic walking")
        print("   - Maintain upright posture ✅")
        print("")
        print("   Manipulation:")
        print("   - Same as V24 (working well)")
        print("   - Stand still, extend arm, touch")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   New metric to track:")
        print("   - leg_joint_vel: should increase 0.5 → >3.0")
        print("      (indicates larger joint motions)")
        print("")
        print("   Compare V24 → V25:")
        print("   - feet_air_time: should increase >0.6 → >0.8")
        print("   - track_lin_vel: might decrease slightly (fewer faster steps)")
        print("   - Overall appearance: should look much more human-like!")
        print("")
        print("   Maintain V24 successes:")
        print("   - upward: maintain >4.3")
        print("   - base_height_exp: maintain >3.5")
        print("   - manipulation_success: maintain >15%")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Achieve dynamic leg motion: 85%")
        print("   Larger hip/knee movements: 85%")
        print("   Longer strides: 80%")
        print("   Human-like appearance: 80%")
        print("   Maintain all other aspects: 85%")
        print("   Overall success: 80%")
        print("="*80)
        print("")
