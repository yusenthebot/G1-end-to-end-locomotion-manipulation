# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V35 CONFIG - GRADUAL ALTERNATING FEET CONSTRAINT (MODERATE ADJUSTMENT)

USER FEEDBACK:
==============

User: "我觉得你的reward参数太激进了，一修改就是好几倍，我觉得要适度调参，不然的话reward虚高"
Translation: "I think your reward parameters are too aggressive, modifying by several times.
I think parameters should be adjusted moderately, otherwise reward will be inflated."

ULTRATHINK:
===========

User is ABSOLUTELY RIGHT. Let me reconsider:

V34 change: feet_contact_forces_balance 1.0 → 5.0 (5x increase)
This is TOO AGGRESSIVE and will cause reward inflation.

The right approach:
- Start from V24 base
- Make MINIMAL incremental changes
- Avoid reward inflation

V35 SOLUTION - MODERATE GRADUAL ADJUSTMENT:
============================================

Philosophy: "适度调参" (Moderate parameter adjustment)

Changes from V24:
1. feet_air_time: KEEP at 4.0 (V24 value)
2. feet_contact_forces_balance: 1.0 → 2.0 (only 2x, not 5x!)

That's it. Only doubling, not 5x increase.

Why 2.0 (not 5.0):
------------------

Known data points:
- V24/V33: weight=1.0 → balance=0.0002 (completely ignored)
- V34: weight=5.0 → TOO AGGRESSIVE (user said so)
- V35: weight=2.0 → moderate middle ground

Ratio analysis:
- feet_air_time: 4.0
- feet_contact_forces_balance: 2.0
- Ratio: 4.0/2.0 = 2:1
- This is BALANCED, not aggressive

Reward scale:
- V24 total weight changes: 0 (baseline)
- V34 total weight changes: +4.0 (1.0→5.0, aggressive)
- V35 total weight changes: +1.0 (1.0→2.0, moderate!)

This is MINIMAL CHANGE, will not cause reward inflation.

Expected Effect:
----------------

With weight=2.0:
- Alternating gait: balance ~0.4 → 0.4 * 2.0 = 0.8 reward
- Single-foot hopping: balance ~0.0 → 0.0 * 2.0 = 0.0 reward
- Difference: 0.8 penalty for hopping

This is NOTICEABLE but not DOMINANT:
- feet_air_time can give ~0.4-0.8 reward (moderate strides)
- feet_balance gives ~0.8 reward (alternating)
- They are comparable, robot must balance both

If 2.0 is not enough:
- Can try 3.0 next (still moderate)
- Gradual increase approach (不激进)

CONFIDENCE: 75% for preventing hopping, 95% for no reward inflation
"""

from isaaclab.utils import configclass

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V35(UnitreeG1NavManipFlatEnvCfg_V24):
    """V35 CONFIG - Gradual Alternating Feet Constraint (Moderate Adjustment).

    User feedback: V34 parameters too aggressive (1.0 → 5.0 is 5x).
    "适度调参，不然的话reward虚高" (Adjust moderately, avoid reward inflation).

    Solution: Make MINIMAL gradual change
    - feet_air_time: KEEP at 4.0 (V24 value)
    - feet_contact_forces_balance: 1.0 → 2.0 (only 2x, moderate!)

    Key Changes from V24:
    1. feet_air_time weight: KEEP at 4.0 (V24 value)
    2. feet_contact_forces_balance weight: 1.0 → 2.0 (2x only, not 5x)
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # KEEP feet_air_time AT V24'S 4.0
        # ===================================================================

        # V24's 4.0 is proven stable (no exploits)
        # Don't change what works
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 4.0  # KEEP V24's value

        # ===================================================================
        # MODERATE INCREASE: feet_contact_forces_balance
        # ===================================================================

        # V34: 1.0 → 5.0 (5x, TOO AGGRESSIVE)
        # V35: 1.0 → 2.0 (2x, MODERATE)
        #
        # User feedback: "适度调参" (adjust moderately)
        # - 2x is modest increase
        # - Not 5x which causes reward inflation
        # - Total weight change: only +1.0 (vs V34's +4.0)
        #
        # Why 2.0:
        # - Minimum meaningful increase (doubling)
        # - Ratio 4.0/2.0 = 2:1 (balanced)
        # - If not enough, can try 3.0 next (gradual)
        #
        # Expected effect:
        # - Alternating: 0.4 * 2.0 = 0.8 reward
        # - Hopping: 0.0 * 2.0 = 0.0 reward
        # - Difference: 0.8 (noticeable but not dominant)
        #
        # This encourages alternating without aggressive penalty
        if hasattr(self.rewards, 'feet_contact_forces_balance'):
            self.rewards.feet_contact_forces_balance.weight = 2.0  # From 1.0 (2x only)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V35 CONFIG - GRADUAL ALTERNATING FEET CONSTRAINT (MODERATE)")
        print("="*80)
        print("")
        print("💡 USER FEEDBACK - V34 TOO AGGRESSIVE:")
        print("")
        print("   User: '我觉得你的reward参数太激进了，一修改就是好几倍'")
        print("   Translation: 'Parameters too aggressive, modifying by several times'")
        print("")
        print("   User: '要适度调参，不然的话reward虚高'")
        print("   Translation: 'Adjust moderately, avoid reward inflation'")
        print("")
        print("   V34 change: 1.0 → 5.0 (5x increase) ← TOO MUCH")
        print("   User is CORRECT!")
        print("")
        print("🔧 V35 SOLUTION - MODERATE GRADUAL ADJUSTMENT:")
        print("")
        print("   Change 1: feet_air_time weight: KEEP at 4.0")
        print("   (V24 value, proven stable)")
        print("")
        print("   Change 2: feet_contact_forces_balance: 1.0 → 2.0")
        print("   (Only 2x, not 5x! MODERATE)")
        print("")
        print("   Why 2.0 (not 5.0)?")
        print("   ==================")
        print("")
        print("   Comparison:")
        print("   - V24: weight=1.0 (too weak, ignored)")
        print("   - V34: weight=5.0 (too aggressive, user rejected)")
        print("   - V35: weight=2.0 (moderate middle ground)")
        print("")
        print("   Reward scale impact:")
        print("   - V34: +4.0 total weight (1.0→5.0, aggressive)")
        print("   - V35: +1.0 total weight (1.0→2.0, minimal!)")
        print("   - This will NOT cause reward inflation")
        print("")
        print("   Ratio analysis:")
        print("   - feet_air_time: 4.0")
        print("   - feet_contact_forces_balance: 2.0")
        print("   - Ratio: 4.0/2.0 = 2:1 (balanced)")
        print("")
        print("📊 EXPECTED BEHAVIOR:")
        print("")
        print("   Reward calculation:")
        print("   - Alternating gait: balance ~0.4 → 0.4 * 2.0 = 0.8")
        print("   - Single-foot hopping: balance ~0.0 → 0.0 * 2.0 = 0.0")
        print("   - Difference: 0.8 penalty for hopping")
        print("")
        print("   This is NOTICEABLE but not DOMINANT:")
        print("   - feet_air_time: ~0.4-0.8 (moderate strides)")
        print("   - feet_balance: ~0.8 (alternating)")
        print("   - Comparable rewards, robot balances both")
        print("")
        print("   Current (V33 - hopping):")
        print("   - feet_air_time: 9.89 (exploding)")
        print("   - feet_balance: 0.0002 (ignored)")
        print("")
        print("   Target (V35 - alternating):")
        print("   - feet_air_time: 0.5-1.5 (moderate)")
        print("   - feet_balance: >0.3 (alternating!)")
        print("   - mean_reward: ~600-650 (no inflation)")
        print("")
        print("🎯 WHY THIS IS MODERATE (不激进):")
        print("")
        print("   1. Only ONE parameter increased")
        print("   2. Only DOUBLED (2x, not 5x)")
        print("   3. Total weight change: +1.0 (minimal)")
        print("   4. Ratio 2:1 is balanced")
        print("   5. Can increase gradually if needed (2.0→3.0→4.0)")
        print("")
        print("   This is GRADUAL INCREMENTAL approach")
        print("   NOT aggressive multi-fold increase")
        print("")
        print("🎯 CONFIDENCE:")
        print("   No reward inflation: 95%")
        print("   Prevent single-foot hopping: 65%")
        print("   Maintain V24 stability: 90%")
        print("   Gradual improvement: 70%")
        print("")
        print("📝 IF V35 RESULTS:")
        print("")
        print("   If balance improves (>0.3), no hopping:")
        print("   → SUCCESS! Moderate adjustment worked")
        print("")
        print("   If still hopping (balance <0.1):")
        print("   → Try V36 with weight=3.0 (gradual increase)")
        print("")
        print("   Gradual approach: 2.0 → 3.0 → 4.0 (if needed)")
        print("   NOT jumping to 5.0 immediately")
        print("="*80)
        print("")
