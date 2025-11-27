# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V31 CONFIG - MINIMAL WEIGHT INCREASE (CONSERVATIVE MIDDLE GROUND)

USER FEEDBACK (V24-V30 Analysis):
==================================

❌ V30 TOO AGGRESSIVE - REWARD INFLATION:
-----------------------------------------

User: "你v30的参数太激进了，会导致reward虚高。我只需要你在v24的基础上稍加修改，
让机器人的下半身动作更像人就可以。ultrathink。"

Translation: "V30 parameters too aggressive, will cause reward inflation.
Just need minimal modification based on V24 to make lower body motion more human-like."

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

The V24→V30 Failure Trajectory:
---------------------------------

V24 (baseline):
- feet_air_time weight: 4.0, threshold: 0.15
- Result: 几乎完美 (almost perfect), BUT still small shuffle steps
- Problem: weight=4.0 NOT strong enough to incentivize longer strides

V28 (single parameter increase):
- feet_air_time weight: 4.0 → 6.0 (50% increase)
- Result: FAILURE - sideways walking exploit
- Problem: Too aggressive, ratio imbalance (6.0 vs flat_orientation 2.0 = 3:1)

V29 (dual parameter balance):
- feet_air_time weight: 6.0 + flat_orientation weight: 5.0
- Result: FAILURE - upper body bending + single-foot hopping
- Problem: Still too aggressive, forgot upward constraint

V30 (comprehensive stability):
- feet_air_time: 5.0 + flat_orientation: 4.0 + upward: 4.0 + base_height_exp: 6.0
- Result: USER REJECTION - "太激进了，会导致reward虚高"
- Problem: Simultaneously increasing MULTIPLE rewards inflates total reward scale
- This makes it hard to judge real training progress

The Fundamental Problem - Reward Inflation:
--------------------------------------------

When we increase multiple stability reward weights:
- feet_air_time: 4.0 → 5.0 (+1.0)
- flat_orientation: 2.0 → 4.0 (+2.0)
- upward: → 4.0 (+~2.0)
- base_height_exp: 5.0 → 6.0 (+1.0)
- Total increase: +6.0 in weights

Result: mean_reward will be ARTIFICIALLY HIGH
- V24: mean_reward ~590
- V30: mean_reward might reach ~650-700
- But this doesn't mean behavior improved!
- It just means we inflated the reward scale

This is "reward虚高" (reward inflation):
- Misleading training curves
- Hard to compare across versions
- Doesn't reflect real behavioral improvement

User's Key Insight:
-------------------

"我只需要你在v24的基础上稍加修改" (Just need minimal modification based on V24)

This means:
1. Start from V24 (almost perfect baseline)
2. Change as LITTLE as possible
3. Only modify what's necessary for gait
4. Don't inflate overall reward scale

The Real Problem with V24:
---------------------------

V24's gait issue is NOT about missing constraints.
It's about feet_air_time weight being slightly too LOW.

V24 effective rewards (current ~0.15s air time):
- feet_air_time: (0.15-0.15) * 4.0 = 0.0
- Even with improvement to 0.25s: (0.25-0.15) * 4.0 = 0.4
- This 0.4 is small compared to other dominant rewards:
  - upward: ~4.5
  - base_heading: ~4.0
  - track_lin_vel: ~1.0

Robot's priority:
1. Stay upright (4.5)
2. Face target (4.0)
3. Move forward (1.0)
4. ...improve gait (0.4)? Maybe later...

The Solution:
-------------

Make feet_air_time JUST strong enough to matter.

Key constraint: 4.0 < weight < 6.0
- 4.0 (V24): not enough
- 6.0 (V28): too much (exploit)
- Middle ground: 5.0

Why 5.0?
--------

1. Conservative increase: 4.0 → 5.0 (25% increase, not 50% like V28)
2. Reward comparison:
   - Medium steps (0.25s): (0.25-0.15) * 5.0 = 0.5
   - Human steps (0.35s): (0.35-0.15) * 5.0 = 1.0
   - Now 0.5-1.0 is more comparable to track_lin_vel (~1.0)
3. Not too dominant vs flat_orientation:
   - feet_air_time: 5.0
   - flat_orientation: 2.0 (V24 value)
   - Ratio: 5.0/2.0 = 2.5:1 (less extreme than V28's 3:1)
4. Single parameter change: NO reward inflation

Expected robot behavior:
"I still want to stay upright (4.5) and face target (4.0),
but now improving my gait (0.5-1.0) is also worthwhile.
I'll try slightly longer strides."

V31 SOLUTION - MINIMAL WEIGHT INCREASE:
========================================

Philosophy: "Conservative Middle Ground Between V24 and V28"

ONLY ONE CHANGE:

feet_air_time weight: 4.0 → 5.0

That's it. Nothing else.

Why this is the RIGHT solution:
--------------------------------

1. MINIMAL intervention (user's explicit request)
2. Preserves ALL of V24's careful balance
3. No reward inflation (only one parameter changed)
4. Conservative: 5.0 is middle ground between 4.0 (V24) and 6.0 (V28)
5. If 5.0 not enough, can try 5.5 next
6. If 5.0 causes exploit, we know 4.0-5.0 is the boundary

Expected effect (threshold=0.15, weight=5.0):
----------------------------------------------

Tiny (0.15s): (0.15-0.15) * 5.0 = 0.0
Small (0.20s): (0.20-0.15) * 5.0 = 0.25
Medium (0.25s): (0.25-0.15) * 5.0 = 0.50
Good (0.30s): (0.30-0.15) * 5.0 = 0.75
Human (0.35s): (0.35-0.15) * 5.0 = 1.00

vs V24 (weight=4.0):
- Medium: 0.50 vs 0.40 (+25%)
- Human: 1.00 vs 0.80 (+25%)

This 25% increase should be enough to get robot's attention,
but not so much that it sacrifices posture for gait.

CONFIDENCE: 65% for gait improvement, 95% for stability
"""

from isaaclab.utils import configclass

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V31(UnitreeG1NavManipFlatEnvCfg_V24):
    """V31 CONFIG - Minimal Weight Increase (Conservative Middle Ground).

    User feedback: V30 too aggressive, causes reward inflation.
    Request: "在v24的基础上稍加修改" (minimal modification based on V24).

    Analysis:
    - V24 (weight=4.0): not strong enough, still small steps
    - V28 (weight=6.0): too aggressive, sideways walking
    - V30 (multiple changes): reward inflation

    Solution: Conservative middle ground
    - V31 (weight=5.0): 25% increase, single parameter change

    Key Change from V24:
    1. feet_air_time weight: 4.0 → 5.0 (ONLY CHANGE)
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # SINGLE MINIMAL CHANGE: INCREASE feet_air_time WEIGHT TO 5.0
        # ===================================================================

        # V24: weight=4.0 → effective reward ~0.4 (not enough)
        # V28: weight=6.0 → effective reward ~1.2 (too much, caused exploit)
        # V31: weight=5.0 → effective reward ~0.5-1.0 (middle ground)
        #
        # Why 5.0?
        # - Conservative: 25% increase from V24 (not 50% like V28)
        # - Middle ground between working (4.0) and exploit (6.0)
        # - Makes gait reward comparable to track_lin_vel (~1.0)
        # - Single change: NO reward inflation
        #
        # Why NOT 4.5?
        # - Might be too conservative, still not enough
        # - User tried many iterations, need meaningful change
        # - 5.0 provides clear signal
        #
        # Why NOT 5.5 or 6.0?
        # - 6.0 already proven to cause sideways walking (V28)
        # - 5.5 might be too close to exploit boundary
        # - Start conservative, can increase if needed
        #
        # Expected effect:
        # - Medium steps (0.25s): 0.5 reward (vs 0.4 in V24, +25%)
        # - Human steps (0.35s): 1.0 reward (vs 0.8 in V24, +25%)
        #
        # Robot learning:
        # - "Improving gait now gives 0.5-1.0 reward"
        # - "That's comparable to moving forward (track_lin_vel ~1.0)"
        # - "Worth trying slightly longer strides"
        #
        # Ratio analysis:
        # - feet_air_time: 5.0
        # - flat_orientation: 2.0 (V24 value, unchanged)
        # - Ratio: 5.0/2.0 = 2.5:1
        # - Less extreme than V28's 6.0/2.0 = 3:1
        # - Should be safe from sideways walking exploit
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 5.0  # From 4.0 (25% increase)

        # ===================================================================
        # EVERYTHING ELSE: IDENTICAL TO V24
        # ===================================================================
        # - threshold: 0.15s (unchanged)
        # - flat_orientation: 2.0 (unchanged)
        # - upward: unchanged
        # - base_height_exp: 5.0 (unchanged)
        # - track_lin_vel: 2.0 (unchanged)
        # - ALL other rewards: unchanged
        # - NO reward inflation

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V31 CONFIG - MINIMAL WEIGHT INCREASE (CONSERVATIVE MIDDLE GROUND)")
        print("="*80)
        print("")
        print("❌ V30 USER REJECTION:")
        print("")
        print("   User: 'v30的参数太激进了，会导致reward虚高'")
        print("   Translation: 'V30 too aggressive, causes reward inflation'")
        print("")
        print("   User: '在v24的基础上稍加修改，让下半身动作更像人'")
        print("   Translation: 'Minimal modification based on V24,")
        print("                 make lower body motion more human-like'")
        print("")
        print("🔍 THE V24→V30 FAILURE TRAJECTORY:")
        print("")
        print("   V24: weight=4.0")
        print("   → Still small shuffle steps (not enough)")
        print("")
        print("   V28: weight=6.0 (50% increase)")
        print("   → Sideways walking (too aggressive, ratio 3:1)")
        print("")
        print("   V29: weight=6.0 + flat_orientation=5.0")
        print("   → Upper body bending (still too aggressive)")
        print("")
        print("   V30: ALL rewards increased")
        print("   → Reward inflation (user: '太激进了')")
        print("")
        print("   Pattern: Each attempt MORE aggressive than last")
        print("   Problem: We kept escalating instead of finding middle ground!")
        print("")
        print("💡 USER'S KEY INSIGHT:")
        print("")
        print("   '只需要稍加修改' (just need minimal modification)")
        print("")
        print("   This tells us:")
        print("   1. V24 is almost perfect (don't change much)")
        print("   2. Avoid reward inflation (single parameter)")
        print("   3. Be conservative (small incremental change)")
        print("")
        print("🎯 THE REWARD INFLATION PROBLEM:")
        print("")
        print("   V30 simultaneously increased:")
        print("   - feet_air_time: +1.0")
        print("   - flat_orientation: +2.0")
        print("   - upward: +~2.0")
        print("   - base_height_exp: +1.0")
        print("   - Total: +6.0 weight increase")
        print("")
        print("   Result: mean_reward artificially high")
        print("   - Misleading training curves")
        print("   - Can't compare across versions")
        print("   - Doesn't reflect real improvement")
        print("")
        print("   This is '虚高' (false high)!")
        print("")
        print("🔧 V31 SOLUTION - CONSERVATIVE MIDDLE GROUND:")
        print("")
        print("   Change EXACTLY ONE PARAMETER:")
        print("")
        print("   feet_air_time weight: 4.0 → 5.0")
        print("")
        print("   Why 5.0 (not 4.5, not 5.5, not 6.0)?")
        print("   ====================================")
        print("")
        print("   Known boundaries:")
        print("   - 4.0 (V24): not enough → small steps persist")
        print("   - 6.0 (V28): too much → sideways walking")
        print("   - Optimal: somewhere between 4.0 and 6.0")
        print("")
        print("   Why exactly 5.0:")
        print("   - Middle ground: (4.0 + 6.0) / 2 = 5.0")
        print("   - Conservative: 25% increase (not 50% like V28)")
        print("   - Safe margin from 6.0 exploit boundary")
        print("   - If not enough, try 5.5 next")
        print("   - If causes exploit, we know limit is 4.0-5.0")
        print("")
        print("   Expected effect (threshold=0.15, weight=5.0):")
        print("   - Tiny (0.15s): 0.0 (no reward)")
        print("   - Medium (0.25s): 0.5 (vs V24's 0.4, +25%)")
        print("   - Human (0.35s): 1.0 (vs V24's 0.8, +25%)")
        print("")
        print("   Reward comparison:")
        print("   - upward: ~4.5 (dominant)")
        print("   - base_heading: ~4.0 (dominant)")
        print("   - track_lin_vel: ~1.0 (medium)")
        print("   - feet_air_time: ~0.5-1.0 (NOW comparable!)")
        print("")
        print("   Ratio analysis:")
        print("   - V24: feet_air_time/flat_orientation = 4.0/2.0 = 2:1")
        print("   - V28: feet_air_time/flat_orientation = 6.0/2.0 = 3:1 (exploit!)")
        print("   - V31: feet_air_time/flat_orientation = 5.0/2.0 = 2.5:1")
        print("   → Less extreme than V28, should be safe")
        print("")
        print("📊 EXPECTED BEHAVIOR:")
        print("")
        print("   Current (V24):")
        print("   - feet_air_time effective reward: ~0.4")
        print("   - Robot: 'Gait improvement not worth the effort'")
        print("   - Result: small shuffle steps")
        print("")
        print("   Target (V31):")
        print("   - feet_air_time effective reward: ~0.5-1.0")
        print("   - Robot: 'Gait improvement now comparable to other rewards'")
        print("   - Result: try gradually longer strides")
        print("")
        print("   Should maintain ALL V24 stability:")
        print("   - upward: >4.3 (posture)")
        print("   - flat_orientation: >3.0 (no tilting)")
        print("   - base_height_exp: >3.5 (no squatting)")
        print("   - track_lin_vel: >0.4 (forward motion)")
        print("   - manipulation_success: >15%")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Maintain V24 stability: 95%")
        print("   Avoid sideways walking: 85%")
        print("   Gait improvement: 65%")
        print("   No reward inflation: 100% (single param)")
        print("   Overall success: 70%")
        print("")
        print("📝 IF V31 RESULTS:")
        print("")
        print("   If gait improves → SUCCESS! Use V31")
        print("   If still small steps → Try V32 with weight=5.5")
        print("   If sideways walking → Boundary is 4.0-5.0, try V32 with 4.5")
        print("   If other exploit → Need different approach")
        print("")
        print("   This establishes the safe parameter range!")
        print("="*80)
        print("")
