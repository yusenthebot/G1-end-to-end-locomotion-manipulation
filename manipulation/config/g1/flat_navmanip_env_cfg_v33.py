# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V33 CONFIG - ULTRA-CONSERVATIVE MICRO-ADJUSTMENT

USER FEEDBACK (V32 Training 2000 iters):
=========================================

❌ V32 COMPLETE REGRESSION:
----------------------------

User: "身体反倒更后仰了，而且下半身步态还是小碎步。ultrathink，修改不要激进"
Translation: "Body leaning back even more, and lower body gait still small shuffle steps.
Ultrathink, don't be aggressive with modifications."

Data (iter 1999/2000):
- feet_air_time: 0.0254 ❌❌❌ (REGRESSED! From V31's 0.0546, 53% decrease!)
- flat_orientation: 0.7304 ⚠️ (improved from 0.145, but still far from >3.0)
- upward: 3.4685 ❌ (WORSE! From V31's 4.79, body leaning back more!)
- base_height_exp: 3.1344 ❌ (decreased from V31's 3.72)
- manipulation_success: 8.36% ❌ (decreased from V31's 12.16%)
- mean_reward: 620.92 (vs V31's 629.67)

V31 vs V32 comparison:
- V31 (5.0/2.0 = 2.5:1): feet_air_time GOOD (0.0546), flat_orientation BAD (0.145)
- V32 (5.0/3.0 = 1.67:1): flat_orientation BETTER (0.73), feet_air_time BAD (0.0254)

Result: OVERCORRECTED! V32's flat_orientation=3.0 TOO STRONG!

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

The Overcorrection Problem:
---------------------------

V32's change (flat_orientation 2.0 → 3.0) was TOO LARGE:
- 50% increase suppressed feet_air_time reward
- Robot now thinks: "flat_orientation weight is 3.0, I must stay stable"
- Robot: "Can't take big steps, might lose flat_orientation reward"
- Result: Back to small shuffle steps + body leaning back

Why this happened:
- V31: feet_air_time (5.0) >> flat_orientation (2.0) → robot prioritizes gait
- V32: feet_air_time (5.0) only slightly > flat_orientation (3.0) → robot prioritizes stability
- The 3.0 weight was too close to 5.0, changing the behavior priority

The balance problem:
- V31 ratio 2.5:1: gait improving, posture collapsing
- V32 ratio 1.67:1: posture slightly better, gait regressing
- Need to find the EXACT middle ground

User's Key Constraint:
----------------------

"修改不要激进" (Don't be aggressive)

This tells us:
1. V32's change (2.0 → 3.0, 50% increase) was TOO aggressive
2. Need SMALLER incremental changes
3. Find the balance point more carefully

The Fundamental Issue - Finding the Sweet Spot:
------------------------------------------------

We need to find the ratio where:
- feet_air_time reward is strong enough to drive gait improvement
- flat_orientation reward is strong enough to prevent collapse
- BUT not so strong that it suppresses feet_air_time

Known data points:
- V31 (2.0): flat_orientation collapsed to 0.145 (TOO WEAK)
- V32 (3.0): feet_air_time regressed to 0.0254 (TOO STRONG)
- Sweet spot: somewhere between 2.0 and 3.0

The precise middle: 2.5

V33 SOLUTION - ULTRA-CONSERVATIVE MICRO-ADJUSTMENT:
====================================================

Philosophy: "Find the exact middle ground between V31 and V32"

Changes from V24:
1. feet_air_time weight: 4.0 → 5.0 (keep V31's successful change)
2. flat_orientation weight: 2.0 → 2.5 (NEW! Only 25% increase, half of V32's 50%)

That's it. Only TWO parameters, but with SMALLER flat_orientation increase.

Why flat_orientation = 2.5 (not 3.0):
--------------------------------------

Mathematical precision:
- V31: 2.0 (too weak → collapsed)
- V32: 3.0 (too strong → suppressed feet_air_time)
- V33: 2.5 (exact middle)

This is the MOST CONSERVATIVE incremental search:
- 2.0 → 2.5 is only 25% increase (vs V32's 50%)
- 2.5 is halfway between failure points
- If 2.5 doesn't work, we know the boundary more precisely

Ratio analysis:
- V31: 5.0/2.0 = 2.5:1 (gait good, posture bad)
- V33: 5.0/2.5 = 2.0:1 (TARGET: middle ground)
- V32: 5.0/3.0 = 1.67:1 (posture ok, gait bad)

Expected behavior:
- Robot: "feet_air_time gives 5.0 reward"
- Robot: "flat_orientation gives 2.5 reward"
- Robot: "Ratio 2:1 means I should prioritize gait but not ignore posture"
- Result: Maintain V31's gait improvement while preventing flat_orientation collapse

Why this is more conservative than V32:
----------------------------------------

1. Smaller change: 25% vs 50% increase
2. Minimal exploration: testing exact midpoint
3. Single small step: can adjust up or down next

If V33 results:
- feet_air_time maintains ~0.05, flat_orientation improves to ~2.0 → SUCCESS
- feet_air_time still good but flat_orientation still low → try 2.7 next
- feet_air_time regresses again → boundary is 2.0-2.5, try 2.3 next

This is BINARY SEARCH for optimal parameter!

CONFIDENCE: 65% for finding better balance, 90% for not being aggressive
"""

from isaaclab.utils import configclass

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V33(UnitreeG1NavManipFlatEnvCfg_V24):
    """V33 CONFIG - Ultra-Conservative Micro-Adjustment.

    User feedback: V32 caused regression - body leaning back more, gait back to
    small shuffle steps. "修改不要激进" (don't be aggressive).

    Analysis:
    - V31 (flat_orientation=2.0): feet_air_time good (0.0546), posture bad (0.145)
    - V32 (flat_orientation=3.0): posture better (0.73), feet_air_time regressed (0.0254)
    - V32's 50% increase was TOO aggressive, suppressed feet_air_time

    Solution: Find exact middle ground
    - V33 (flat_orientation=2.5): only 25% increase, halfway between V31 and V32
    - Ratio: 5.0/2.5 = 2.0:1 (balanced between 2.5:1 and 1.67:1)

    Key Changes from V24:
    1. feet_air_time weight: 4.0 → 5.0 (keep V31's improvement)
    2. flat_orientation weight: 2.0 → 2.5 (NEW! Ultra-conservative 25% increase)
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CHANGE 1: KEEP V31's feet_air_time WEIGHT (PROVEN TO WORK)
        # ===================================================================

        # V31: weight=5.0 → feet_air_time improved to 0.0546 (7x improvement)
        # V32: weight=5.0 → but feet_air_time regressed to 0.0254 (not weight's fault!)
        # V33: weight=5.0 (KEEP IT, problem was flat_orientation too strong)
        #
        # Why keep 5.0:
        # - V31 proved this weight works for gait improvement
        # - V32's regression was due to flat_orientation=3.0 being too strong
        # - Don't change what was working
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 5.0  # From 4.0 (keep V31)

        # ===================================================================
        # CHANGE 2: ULTRA-CONSERVATIVE flat_orientation INCREASE
        # ===================================================================

        # The problem:
        # - V31 (2.0): too weak → flat_orientation collapsed to 0.145
        # - V32 (3.0): too strong → suppressed feet_air_time, regressed to 0.0254
        #
        # V33 solution: Exact middle ground (2.5)
        # - Only 25% increase from V24's 2.0 (vs V32's 50%)
        # - Halfway between V31's failure and V32's overcorrection
        # - This is BINARY SEARCH for optimal parameter
        #
        # Why 2.5 specifically:
        # - Mathematical precision: (2.0 + 3.0) / 2 = 2.5
        # - Most conservative incremental test
        # - If 2.5 doesn't work, we know boundary more precisely
        #
        # Ratio analysis:
        # - V31: 5.0/2.0 = 2.5:1 (gait good, posture bad)
        # - V33: 5.0/2.5 = 2.0:1 (target middle ground)
        # - V32: 5.0/3.0 = 1.67:1 (posture ok, gait bad)
        #
        # Expected effect:
        # - Ratio 2:1 balances gait priority with posture maintenance
        # - Robot maintains V31's gait improvement (feet_air_time ~0.05)
        # - Robot avoids flat_orientation collapse (target >1.5-2.0)
        # - Robot doesn't suppress gait like V32 did
        #
        # User requirement: "不要激进" (not aggressive)
        # - V33 is HALF as aggressive as V32 (25% vs 50%)
        # - This is the MINIMAL next step in parameter search
        # - Binary search approach: most efficient way to find optimal value
        if hasattr(self.rewards, 'flat_orientation'):
            self.rewards.flat_orientation.weight = 2.5  # From 2.0 (25% increase)

        # ===================================================================
        # EVERYTHING ELSE: IDENTICAL TO V24
        # ===================================================================
        # - upward: unchanged (hope to recover to >4.3)
        # - base_height_exp: unchanged (hope to recover to >3.5)
        # - track_lin_vel: unchanged
        # - ALL other rewards: unchanged
        # - Minimal change philosophy

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V33 CONFIG - ULTRA-CONSERVATIVE MICRO-ADJUSTMENT")
        print("="*80)
        print("")
        print("❌ V32 COMPLETE REGRESSION:")
        print("")
        print("   User: '身体反倒更后仰了，而且下半身步态还是小碎步'")
        print("   Translation: 'Body leaning back more, gait still small shuffle'")
        print("")
        print("   User: '修改不要激进' (Don't be aggressive)")
        print("")
        print("   Data showed:")
        print("   - feet_air_time: 0.0254 ❌ (vs V31's 0.0546, 53% REGRESSION!)")
        print("   - upward: 3.4685 ❌ (vs V31's 4.79, body leaning back more)")
        print("   - flat_orientation: 0.7304 (better than 0.145, but still low)")
        print("")
        print("🔍 ULTRATHINK - OVERCORRECTION PROBLEM:")
        print("")
        print("   V32's flat_orientation=3.0 was TOO STRONG:")
        print("")
        print("   V31 (2.0): feet_air_time GOOD (0.0546), flat_orientation BAD (0.145)")
        print("   V32 (3.0): flat_orientation BETTER (0.73), feet_air_time BAD (0.0254)")
        print("")
        print("   Ratio comparison:")
        print("   - V31: 5.0/2.0 = 2.5:1 → robot prioritizes gait")
        print("   - V32: 5.0/3.0 = 1.67:1 → robot prioritizes stability")
        print("")
        print("   V32 change (2.0 → 3.0, 50% increase) was TOO LARGE!")
        print("   Robot now: 'Must stay stable, can't take big steps'")
        print("   Result: Back to small shuffle + body leaning back")
        print("")
        print("💡 THE BINARY SEARCH APPROACH:")
        print("")
        print("   Known failure points:")
        print("   - 2.0: flat_orientation collapses (TOO WEAK)")
        print("   - 3.0: feet_air_time regresses (TOO STRONG)")
        print("")
        print("   Sweet spot: somewhere between 2.0 and 3.0")
        print("   Precise middle: (2.0 + 3.0) / 2 = 2.5")
        print("")
        print("   This is the MOST EFFICIENT parameter search:")
        print("   - Test exact midpoint first")
        print("   - If fails, narrow the search range")
        print("   - Converge to optimal value quickly")
        print("")
        print("🔧 V33 SOLUTION - EXACT MIDDLE GROUND:")
        print("")
        print("   Change 1: feet_air_time weight: 4.0 → 5.0")
        print("   (KEEP V31's successful change)")
        print("")
        print("   Change 2: flat_orientation weight: 2.0 → 2.5")
        print("   (NEW! Only 25% increase, HALF of V32's 50%)")
        print("")
        print("   Why 2.5:")
        print("   ========")
        print("")
        print("   1. Exact mathematical middle between V31 and V32")
        print("   2. Most conservative incremental step (25% vs 50%)")
        print("   3. Binary search for optimal parameter")
        print("")
        print("   Ratio progression:")
        print("   - V31: 5.0/2.0 = 2.5:1 (gait ✓, posture ✗)")
        print("   - V33: 5.0/2.5 = 2.0:1 (target balanced)")
        print("   - V32: 5.0/3.0 = 1.67:1 (gait ✗, posture ~)")
        print("")
        print("   Expected behavior:")
        print("   - Ratio 2:1 balances gait priority with posture maintenance")
        print("   - Maintain V31's gait improvement (feet_air_time ~0.05)")
        print("   - Prevent flat_orientation collapse (target >1.5-2.0)")
        print("   - Don't suppress gait like V32 did")
        print("")
        print("📊 EXPECTED BEHAVIOR:")
        print("")
        print("   Current trajectory:")
        print("   - V31: feet_air_time 0.0546 ✓, flat_orientation 0.145 ✗")
        print("   - V32: feet_air_time 0.0254 ✗, flat_orientation 0.73 ~")
        print("")
        print("   Target (V33):")
        print("   - feet_air_time: maintain ~0.04-0.05 (close to V31)")
        print("   - flat_orientation: improve to >1.5-2.0 (better than V31)")
        print("   - upward: recover to >4.3 (fix V32's regression)")
        print("   - base_height_exp: recover to >3.5")
        print("   - manipulation_success: recover to >12%")
        print("")
        print("🎯 WHY THIS IS NOT AGGRESSIVE:")
        print("")
        print("   Comparison:")
        print("   - V32 change: 2.0 → 3.0 (50% increase)")
        print("   - V33 change: 2.0 → 2.5 (25% increase)")
        print("   - V33 is HALF as aggressive as V32")
        print("")
        print("   This is MINIMAL incremental search:")
        print("   - Only 0.5 increase (vs V32's 1.0)")
        print("   - Testing exact midpoint (most efficient)")
        print("   - Can fine-tune further if needed")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Find better balance: 65%")
        print("   Maintain gait improvement: 70%")
        print("   Improve posture without suppressing gait: 65%")
        print("   Not being aggressive (follows user request): 100%")
        print("")
        print("📝 IF V33 RESULTS:")
        print("")
        print("   Good outcome (feet_air_time ~0.05, flat_orientation >1.5):")
        print("   → SUCCESS! V33 is the sweet spot")
        print("")
        print("   flat_orientation still low (<1.5):")
        print("   → Try 2.7 next (between 2.5 and 3.0)")
        print("")
        print("   feet_air_time regresses (<0.03):")
        print("   → Try 2.3 next (between 2.0 and 2.5)")
        print("")
        print("   This binary search will converge to optimal value!")
        print("="*80)
        print("")
