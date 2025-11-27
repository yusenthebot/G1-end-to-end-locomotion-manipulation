# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V26 CONFIG - CONSERVATIVE GAIT IMPROVEMENT (FIX V25 LEG FLAILING)

USER FEEDBACK (V25 Training ~2000 iters):
==========================================

❌ V25 COMPLETE FAILURE - LOWER BODY OUT OF CONTROL:
-----------------------------------------------------

User: "下半身几乎失控，动作幅度非常大，我怀疑是你调整的参数过于激进了。
现在下半身大幅度快速抽动。想办法修复，参数不要那么激进"

Translation: "Lower body almost out of control, motion amplitude very large,
I suspect your parameter adjustments were too aggressive. Now lower body
is flailing rapidly with large amplitude. Fix it, don't be so aggressive
with parameters."

Data (iter 1997/2000):
- leg_joint_vel: 32.5789 ❌❌❌ COMPLETELY OUT OF CONTROL!
  * Expected: ~3-5 rad/s (human-like)
  * Actual: 32+ rad/s (violent flailing!)
  * Robot learned to flail legs to maximize reward
- flat_orientation: 0.2976 ❌ (collapsed from V24's >3.0)
- track_lin_vel: 0.0975 ❌ (robot barely moving forward)
- base_height_exp: 2.4150 ⚠️ (degraded from V24's ~3.5)
- mean_reward: 1785.92 (artificially high due to leg_joint_vel exploit)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

The Fatal Flaw in V25:
----------------------

leg_joint_vel reward design was FUNDAMENTALLY BROKEN:

```python
leg_joint_vel = RewTerm(
    func=manip_mdp.leg_joint_vel,  # Returns mean(|joint_vel|)
    weight=1.5,                     # Linear scaling, NO UPPER LIMIT!
)
```

Why it failed:
1. Reward = mean(|joint_vel|) * weight
2. No saturation, no upper bound
3. Robot discovers: "flail legs as fast as possible!"
4. Joint velocities: 20-30 rad/s (10x human speeds!)
5. Reward: 30+ just from leg_joint_vel alone
6. This DOMINATES all other rewards combined
7. Result: Classic reward hacking exploit

The cascade failure:
1. Robot flails legs violently → huge leg_joint_vel reward
2. Sacrifices stability → flat_orientation collapses
3. Sacrifices navigation → track_lin_vel collapses
4. Sacrifices base height → base_height_exp degrades
5. But total reward increases! → policy converges to exploit

Lesson Learned:
---------------

NEVER use unbounded linear rewards for high-variance metrics like velocity!
Always use:
- Exponential rewards with saturation (exp(-|x-target|/std))
- Or bounded linear rewards (min(x, max_threshold))
- Or penalize excessive values

V26 SOLUTION - CONSERVATIVE BACK TO BASICS:
============================================

Philosophy: "Return to V24 baseline, make MINIMAL conservative changes"

Decision: REMOVE leg_joint_vel entirely
- Too dangerous without proper saturation
- Linear reward on velocity = invitation to exploit
- Not worth the risk

Instead, use more conservative approach:
1. Slightly lower feet_air_time threshold (0.15→0.13, not 0.10!)
2. Keep feet_air_time weight=4.0 (not 5.0!)
3. Keep track_lin_vel weight=2.0 (not 1.5!)
4. Restore all V24 stability

Why this is safe:
- feet_air_time has natural saturation (air time can't exceed step period)
- threshold=0.13s is VERY conservative (only 13% reduction from V24)
- All other parameters identical to proven-stable V24

V26 CHANGES FROM V24:
=====================

ONLY ONE CHANGE:
1. feet_air_time threshold: 0.15s → 0.13s (13% reduction)

That's it. No other changes.

Rationale:
----------

V24 user feedback: "几乎完美，各方面都和人很像了，但就是每一步都很小"
(Almost perfect, all aspects human-like, but each step very small)

The problem is NOT lack of incentive (V25 proved too much incentive is bad)
The problem is the reward gradient might still be slightly too coarse

Solution:
- Lower threshold by just 0.02s (15% → 13%)
- This creates slightly more gradient for small improvements
- But keeps everything else stable and proven

Expected effect:
- Current tiny steps (~0.12s): (0.12-0.13) → 0.0 (at boundary)
- Small improvement (0.15s): (0.15-0.13) * 4.0 = 0.08
- Medium steps (0.20s): (0.20-0.13) * 4.0 = 0.28
- Good steps (0.25s): (0.25-0.13) * 4.0 = 0.48
- Human-like (0.30s): (0.30-0.13) * 4.0 = 0.68

This is MUCH more conservative than V25 but still provides gradient.

If V26 doesn't improve enough, we can:
- Try threshold=0.12s (even more conservative)
- Or add PROPERLY DESIGNED leg_joint_vel with exp() saturation
- But only after confirming V26 stability

CONFIDENCE: 95% for stability, 60% for meaningful stride improvement
"""

from isaaclab.utils import configclass

from manipulation.config.g1.flat_navmanip_env_cfg_v24 import UnitreeG1NavManipFlatEnvCfg_V24


@configclass
class UnitreeG1NavManipFlatEnvCfg_V26(UnitreeG1NavManipFlatEnvCfg_V24):
    """V26 CONFIG - Conservative Gait Improvement (Fix V25 Leg Flailing).

    User feedback: V25 caused complete lower body failure with violent leg flailing.
    leg_joint_vel reward (weight=1.5) was too aggressive and caused reward hacking.

    Root cause:
    1. leg_joint_vel is unbounded linear reward on velocity
    2. Robot learned to flail legs at 30+ rad/s to maximize reward
    3. Sacrificed all stability, navigation, and posture control
    4. Classic reward hacking exploit

    Solution:
    1. REMOVE leg_joint_vel entirely (too dangerous)
    2. Return to V24 baseline (proven stable)
    3. Make MINIMAL conservative change:
       - feet_air_time threshold: 0.15s → 0.13s (only 13% reduction)
    4. Keep all other V24 parameters unchanged

    Key Changes from V24:
    1. feet_air_time threshold: 0.15 → 0.13 (ONLY change)
    """

    def __post_init__(self):
        # Call V24 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # SINGLE CONSERVATIVE FIX: SLIGHTLY LOWER feet_air_time THRESHOLD
        # ===================================================================

        # V24: threshold=0.15s
        # V26: threshold=0.13s (only 13% reduction - very conservative!)
        #
        # Why so conservative?
        # - V25 proved that aggressive changes are dangerous
        # - V24 was "almost perfect" according to user
        # - Small incremental changes are safer
        #
        # This creates slightly more reward gradient:
        # - Tiny (0.12s): (0.12-0.13) * 4.0 = 0.0 (at boundary)
        # - Small (0.15s): (0.15-0.13) * 4.0 = 0.08
        # - Medium (0.20s): (0.20-0.13) * 4.0 = 0.28
        # - Good (0.25s): (0.25-0.13) * 4.0 = 0.48
        # - Human (0.30s): (0.30-0.13) * 4.0 = 0.68
        #
        # Effect should be:
        # - Slightly more incentive for longer strides
        # - But not enough to destabilize the policy
        # - Gradual improvement over V24
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.params["threshold"] = 0.13  # From 0.15 (13% reduction)

        # NOTE: All other parameters remain identical to V24
        # - feet_air_time weight: 4.0 (NOT changed to 5.0)
        # - track_lin_vel weight: 2.0 (NOT changed to 1.5)
        # - NO leg_joint_vel (removed entirely)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V26 CONFIG - CONSERVATIVE GAIT IMPROVEMENT (FIX V25 LEG FLAILING)")
        print("="*80)
        print("")
        print("❌ V25 COMPLETE FAILURE:")
        print("")
        print("   User: '下半身几乎失控，动作幅度非常大，参数过于激进'")
        print("   Translation: 'Lower body out of control, too aggressive'")
        print("")
        print("   Data showed:")
        print("   - leg_joint_vel: 32.5789 ❌ (violent flailing!)")
        print("     * Expected: ~3-5 rad/s")
        print("     * Actual: 32+ rad/s (10x too high!)")
        print("   - flat_orientation: 0.2976 ❌ (collapsed)")
        print("   - track_lin_vel: 0.0975 ❌ (barely moving)")
        print("   - Robot learned reward hacking: flail legs for reward")
        print("")
        print("🔍 ROOT CAUSE:")
        print("")
        print("   leg_joint_vel design was FUNDAMENTALLY BROKEN:")
        print("   - Linear reward on velocity with NO upper bound")
        print("   - Robot discovered: 'flail legs as fast as possible!'")
        print("   - 30+ rad/s flailing → 30+ reward (dominates everything)")
        print("   - Classic reward hacking exploit")
        print("")
        print("   Lesson: NEVER use unbounded linear rewards on velocity!")
        print("")
        print("🔧 V26 SOLUTION - BACK TO BASICS:")
        print("")
        print("   Decision: REMOVE leg_joint_vel entirely")
        print("   - Too dangerous without proper saturation")
        print("   - Not worth the risk")
        print("")
        print("   Return to V24 baseline + ONE minimal change:")
        print("")
        print("   feet_air_time threshold: 0.15s → 0.13s")
        print("   - Only 13% reduction (VERY conservative)")
        print("   - Creates slightly more reward gradient")
        print("   - All other V24 parameters UNCHANGED")
        print("")
        print("   Why this is safe:")
        print("   - V24 was 'almost perfect' (user feedback)")
        print("   - feet_air_time has natural saturation (bounded by step period)")
        print("   - threshold=0.13s still quite high (conservative)")
        print("   - Minimal change = minimal risk")
        print("")
        print("📊 EXPECTED EFFECT:")
        print("")
        print("   New reward gradient (threshold=0.13, weight=4.0):")
        print("   - Tiny (0.12s): 0.0 * 4.0 = 0.0")
        print("   - Small (0.15s): 0.02 * 4.0 = 0.08")
        print("   - Medium (0.20s): 0.07 * 4.0 = 0.28")
        print("   - Good (0.25s): 0.12 * 4.0 = 0.48")
        print("   - Human (0.30s): 0.17 * 4.0 = 0.68")
        print("")
        print("   Compared to V24 (threshold=0.15, weight=4.0):")
        print("   - Small (0.15s): 0.0 → 0.08 (new gradient!)")
        print("   - Medium (0.20s): 0.20 → 0.28 (+40%)")
        print("   - Human (0.30s): 0.60 → 0.68 (+13%)")
        print("")
        print("   Expected behavior:")
        print("   - Slight improvement in stride length over V24")
        print("   - Maintain all V24 stability")
        print("   - Maintain V24 posture quality")
        print("   - NO violent flailing")
        print("   - NO lower body control loss")
        print("")
        print("🎯 MONITORING METRICS:")
        print("")
        print("   Compare V26 → V24:")
        print("   - feet_air_time: should slightly increase")
        print("   - leg_joint_vel: should be ABSENT (removed)")
        print("   - flat_orientation: MUST maintain >3.0")
        print("   - track_lin_vel: MUST maintain >0.4")
        print("   - base_height_exp: MUST maintain >3.5")
        print("   - upward: MUST maintain >4.3")
        print("")
        print("   Safety checks:")
        print("   - If any metric degrades significantly → ABORT")
        print("   - V24 is our proven baseline")
        print("   - Any regression = failure")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Maintain V24 stability: 95%")
        print("   Meaningful stride improvement: 60%")
        print("   No lower body flailing: 99%")
        print("   Overall safety: 95%")
        print("")
        print("📝 NEXT STEPS IF V26 DOESN'T IMPROVE ENOUGH:")
        print("")
        print("   Option 1: Even smaller threshold reduction (0.13 → 0.12)")
        print("   Option 2: Add leg_joint_vel with PROPER saturation:")
        print("      - Use exp(-|vel-target|/std) instead of linear")
        print("      - Set target velocity ~2.0 rad/s")
        print("      - Weight 0.3-0.5 (much smaller)")
        print("   Option 3: Accept V24 as 'good enough'")
        print("")
        print("   But first: let V26 train and confirm it's safe!")
        print("="*80)
        print("")
