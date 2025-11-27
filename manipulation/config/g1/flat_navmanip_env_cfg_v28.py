# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V28 CONFIG - MINIMAL INTERVENTION: ONLY INCREASE feet_air_time WEIGHT

USER FEEDBACK (V27 Training ~2000 iters):
==========================================

❌ V27 FAILURE - BODY TILTING, ARM MISPLACEMENT:
-------------------------------------------------

User: "效果并不好。脚步确实稍微像人了一些，但是身体倾斜，一只手臂不知为何像后置。
还是需要仔细思考reward之间的联系，ultrathink提出解决方案，只需要提升v24就可以"

Translation: "Effect not good. Footsteps indeed slightly more human-like,
but body tilting, one arm somehow positioned backward. Need to carefully
think about connections between rewards, just need to improve V24."

Data (iter 1998/2000):
- leg_joint_vel_exp: 0.0669 ⚠️ (too low, target was ~0.5)
- feet_air_time: 2.5163 ✅ (improved! vs V24's ~0.5-1.0)
- flat_orientation: 0.0648 ❌❌❌ (COLLAPSED! V24 was >3.0)
- upward: 5.3218 ✅ (ok)
- base_height_exp: 4.1173 ✅ (ok)
- track_lin_vel: 0.4391 ✅ (ok)
- joint_deviation_arms: -0.5869 ⚠️ (arm deviation)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

V27's Fundamental Mistake:
--------------------------

Despite saturation, adding leg_joint_vel_exp STILL broke V24's delicate reward balance:
- V24 was carefully tuned over 24 iterations
- Each reward has precise weight relative to others
- Adding ANY new reward (even with small weight=0.5) shifts the equilibrium
- Result: body tilts, arm goes backward

Proof from data:
- feet_air_time DID improve (2.5163, success!)
- BUT flat_orientation COLLAPSED (0.0648 vs >3.0, catastrophic!)
- System is highly sensitive to reward changes

User's Key Insight:
-------------------

"只需要提升v24就可以" (Just need to improve V24)

This means:
1. V24 is ALMOST PERFECT (user confirmed this earlier)
2. DO NOT add new rewards (breaks balance)
3. DO NOT change multiple parameters (unpredictable)
4. Only make MINIMAL, TARGETED adjustments to V24

The Real Problem with V24:
---------------------------

It's NOT that V24 lacks the right rewards.
It's that feet_air_time's weight is TOO LOW relative to other rewards.

V24 reward weight hierarchy:
- upward: dominant (~5.0 effective)
- base_heading_to_target: dominant (~5.0 effective)
- base_height_exp: strong (~3.5 effective)
- track_lin_vel_xy_exp: medium (2.0 weight → ~1.0 effective reward)
- feet_air_time: 4.0 weight → but LOW effective reward (<1.0)

Why feet_air_time is effectively weak:
1. Current behavior: air_time ~0.15s
2. Current threshold: 0.15s
3. Current reward: (0.15-0.15) * 4.0 = 0.0
4. Robot gets ZERO feedback!

Even if robot improves slightly:
- air_time 0.20s: (0.20-0.15) * 4.0 = 0.2
- This 0.2 is TINY compared to:
  - upward: ~5.0
  - base_heading: ~5.0
  - track_lin_vel: ~1.0

Robot's learning priority:
1. Stay upright (upward gives 5.0)
2. Face target (heading gives 5.0)
3. Move forward (track_lin_vel gives 1.0)
4. ...feet_air_time gives 0.2? Ignore it!

The Solution:
-------------

Make feet_air_time reward LARGE ENOUGH to matter.

Simple math:
- Current: (0.25-0.15) * 4.0 = 0.4 (robot ignores)
- Needed: (0.25-0.15) * X = ~0.8-1.0 (robot pays attention)
- Therefore: X = 6.0-8.0

V28 SOLUTION - EXTREME MINIMALISM:
===================================

Change EXACTLY ONE PARAMETER:

feet_air_time.weight: 4.0 → 6.0

That's it. Nothing else.

Why this is the RIGHT solution:
--------------------------------

1. MINIMAL intervention (user's request)
2. Preserves ALL of V24's careful balance
3. Only amplifies existing reward, doesn't add new dynamics
4. Safe: feet_air_time already proven stable in V16-V24
5. Direct: addresses the actual problem (weight too low)

Expected effect:
----------------

With weight=6.0 and threshold=0.15s:
- Tiny steps (0.15s): (0.15-0.15) * 6.0 = 0.0
- Small improvement (0.20s): (0.20-0.15) * 6.0 = 0.3
- Medium (0.25s): (0.25-0.15) * 6.0 = 0.6
- Good (0.30s): (0.30-0.15) * 6.0 = 0.9
- Human-like (0.35s): (0.35-0.15) * 6.0 = 1.2

Now 0.6-1.2 reward is COMPARABLE to:
- track_lin_vel: ~1.0
- Other medium rewards

Robot will think:
- "If I improve my gait, I get 0.6-1.2 reward"
- "That's as much as moving forward fast!"
- "Maybe I should try longer strides"

Why 6.0 specifically (not 8.0 or 10.0):
----------------------------------------

Conservative reasoning:
- 4.0 → 6.0 is 50% increase (significant but not extreme)
- Want feet_air_time to be COMPARABLE to track_lin_vel, not DOMINANT
- If too high (8.0+), might sacrifice forward motion for gait
- If too low (5.0), might not be enough
- 6.0 is the sweet spot

Alternative considered and REJECTED:
------------------------------------

1. Lower threshold (0.15 → 0.12):
   - Pro: Creates gradient earlier
   - Con: Adds complexity, changes two things
   - Reject: User wants minimal change

2. Add leg_joint_vel_exp (V27):
   - Pro: Direct incentive for joint motion
   - Con: Breaks reward balance (proven by V27 failure)
   - Reject: Too complex

3. Change multiple parameters:
   - Con: Unpredictable interactions
   - Reject: User wants "只需要提升"

V28 is the SIMPLEST possible intervention that has a chance of working.

CONFIDENCE: 70% for meaningful improvement, 95% for stability
"""

from isaaclab.utils import configclass

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V28(UnitreeG1NavManipFlatEnvCfg_V24):
    """V28 CONFIG - Minimal Intervention: Only Increase feet_air_time Weight.

    User feedback: V27 broke V24's reward balance. Body tilts, arm backward.
    User request: "只需要提升v24就可以" (Just need to improve V24)

    Analysis: V24's problem is feet_air_time weight too LOW relative to
    dominant rewards (upward, base_heading). Robot ignores gait improvement
    because reward delta too small.

    Solution: Increase feet_air_time weight to make gait improvement
    COMPARABLE to other medium rewards like track_lin_vel.

    Key Change from V24:
    1. feet_air_time weight: 4.0 → 6.0 (ONLY CHANGE)
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # SINGLE MINIMAL CHANGE: INCREASE feet_air_time WEIGHT
        # ===================================================================

        # V24: weight=4.0 → effective reward ~0.2-0.4 (too small)
        # V28: weight=6.0 → effective reward ~0.3-1.2 (comparable to track_lin_vel)
        #
        # Why 6.0?
        # - 50% increase from V24 (significant but not extreme)
        # - Makes feet_air_time reward comparable to track_lin_vel (~1.0)
        # - Robot will start paying attention to gait quality
        #
        # Why NOT higher (8.0, 10.0)?
        # - Want COMPARABLE, not DOMINANT
        # - Too high might sacrifice forward motion for gait
        # - Conservative approach: can always increase later
        #
        # Why NOT change anything else?
        # - User: "只需要提升v24就可以" (just improve V24)
        # - V27 proved: adding new rewards breaks balance
        # - Minimal intervention = maximum stability
        #
        # Expected effect:
        # - Small improvement (0.20s): 0.3 reward (robot notices!)
        # - Medium (0.25s): 0.6 reward (comparable to track_lin_vel)
        # - Human-like (0.35s): 1.2 reward (strong incentive)
        #
        # Robot learning:
        # - "Improving gait gives 0.6-1.2 reward"
        # - "That's as much as moving forward fast"
        # - "I should try longer strides"
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 6.0  # From 4.0 (50% increase)

        # ===================================================================
        # EVERYTHING ELSE: IDENTICAL TO V24
        # ===================================================================
        # - threshold: 0.15s (unchanged)
        # - track_lin_vel: 2.0 (unchanged)
        # - upward, base_height_exp, etc: all unchanged
        # - NO new rewards added
        # - NO other parameters modified

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V28 CONFIG - MINIMAL INTERVENTION: ONLY INCREASE feet_air_time WEIGHT")
        print("="*80)
        print("")
        print("❌ V27 FAILURE:")
        print("")
        print("   User: '效果并不好。身体倾斜，一只手臂后置'")
        print("   Translation: 'Effect not good. Body tilting, arm backward'")
        print("")
        print("   Data showed:")
        print("   - feet_air_time: 2.5163 ✅ (improved!)")
        print("   - flat_orientation: 0.0648 ❌ (collapsed! was >3.0)")
        print("   - Conclusion: leg_joint_vel_exp broke reward balance")
        print("")
        print("🔍 USER'S KEY INSIGHT:")
        print("")
        print("   '只需要提升v24就可以' (Just need to improve V24)")
        print("")
        print("   Interpretation:")
        print("   1. V24 is almost perfect (confirmed earlier)")
        print("   2. Don't add new rewards (breaks balance)")
        print("   3. Don't change multiple parameters")
        print("   4. Make MINIMAL targeted adjustment")
        print("")
        print("🎯 THE REAL PROBLEM WITH V24:")
        print("")
        print("   feet_air_time weight is TOO LOW relative to dominant rewards")
        print("")
        print("   V24 reward hierarchy:")
        print("   - upward: ~5.0 (dominant)")
        print("   - base_heading: ~5.0 (dominant)")
        print("   - base_height_exp: ~3.5 (strong)")
        print("   - track_lin_vel: ~1.0 effective (medium)")
        print("   - feet_air_time: ~0.2-0.4 effective (TOO WEAK!)")
        print("")
        print("   Robot's learning priority:")
        print("   1. Stay upright (5.0 reward)")
        print("   2. Face target (5.0 reward)")
        print("   3. Move forward (1.0 reward)")
        print("   4. ...feet_air_time (0.2 reward)? Ignore it!")
        print("")
        print("🔧 V28 SOLUTION - EXTREME MINIMALISM:")
        print("")
        print("   Change EXACTLY ONE PARAMETER:")
        print("")
        print("   feet_air_time.weight: 4.0 → 6.0")
        print("")
        print("   That's it. Nothing else changed.")
        print("")
        print("   Why this is the RIGHT solution:")
        print("   1. MINIMAL intervention (user's request)")
        print("   2. Preserves ALL of V24's careful balance")
        print("   3. Only amplifies existing reward")
        print("   4. Safe: feet_air_time already stable in V16-V24")
        print("   5. Direct: addresses actual problem (weight too low)")
        print("")
        print("   Expected effect (threshold=0.15, weight=6.0):")
        print("   - Tiny (0.15s): (0.15-0.15) * 6.0 = 0.0")
        print("   - Small (0.20s): (0.20-0.15) * 6.0 = 0.3")
        print("   - Medium (0.25s): (0.25-0.15) * 6.0 = 0.6 ✓")
        print("   - Good (0.30s): (0.30-0.15) * 6.0 = 0.9 ✓")
        print("   - Human (0.35s): (0.35-0.15) * 6.0 = 1.2 ✓")
        print("")
        print("   Now 0.6-1.2 is COMPARABLE to:")
        print("   - track_lin_vel: ~1.0")
        print("   - Other medium rewards")
        print("")
        print("   Robot will think:")
        print("   'If I improve my gait, I get 0.6-1.2 reward'")
        print("   'That's as much as moving forward fast!'")
        print("   'Maybe I should try longer strides'")
        print("")
        print("   Why 6.0 specifically (not 8.0 or 10.0)?")
        print("   - 50% increase (significant but not extreme)")
        print("   - Makes feet_air_time COMPARABLE, not DOMINANT")
        print("   - Too high (8.0+) might sacrifice forward motion")
        print("   - 6.0 is the conservative sweet spot")
        print("")
        print("📊 EXPECTED BEHAVIOR:")
        print("")
        print("   Current (V24):")
        print("   - feet_air_time effective reward: ~0.2-0.4")
        print("   - Robot ignores gait (too small)")
        print("   - Small shuffle steps")
        print("")
        print("   Target (V28):")
        print("   - feet_air_time effective reward: ~0.6-1.2")
        print("   - Robot pays attention (comparable to other rewards)")
        print("   - Gradually longer strides")
        print("")
        print("   Should maintain ALL V24 stability:")
        print("   - upward: >4.3")
        print("   - flat_orientation: >3.0 (NOT collapse like V27!)")
        print("   - base_height_exp: >3.5")
        print("   - track_lin_vel: >0.4")
        print("   - manipulation_success: >15%")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Maintain V24 stability: 95%")
        print("   Meaningful gait improvement: 70%")
        print("   NO body tilting: 95%")
        print("   NO arm misplacement: 95%")
        print("   Overall success: 70%")
        print("")
        print("📝 IF V28 DOESN'T IMPROVE ENOUGH:")
        print("")
        print("   Option 1: Increase to 7.0 or 8.0")
        print("   Option 2: Lower threshold to 0.13s (add second change)")
        print("   Option 3: Accept V24 as 'good enough'")
        print("")
        print("   But first: let V28 train with THIS minimal change!")
        print("="*80)
        print("")
