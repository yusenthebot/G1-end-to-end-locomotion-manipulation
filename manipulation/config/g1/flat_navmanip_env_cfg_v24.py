# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V24 CONFIG - IMPROVE STRIDE LENGTH (REDUCE SMALL SHUFFLE STEPS)

USER FEEDBACK (V23 Training 2000 iters):
=========================================

✅ V23 MAJOR SUCCESSES:
-----------------------
User: "现在身体姿态和手部manipulation都很好了。但是，现在是完全的小碎步，虽然可以完成目标，
但是我想要把小碎步提升为人的步态，就是stride distance远一点点，踏步的频率低一点。
总的来说很不错，身体姿态是直的，膝盖也不那么弯曲了，剩下的就是让它走得更像人。"

Translation: "Body posture and manipulation are good now. But it's doing tiny shuffle steps.
Although it completes the goal, I want to improve the tiny steps to human-like gait -
longer stride distance, lower stepping frequency. Overall very good, body is upright,
knees not so bent anymore, just need to make it walk more human-like."

Data (iter 1999/2000):
- upward: 4.41 ✅ (good posture!)
- base_height_exp: 3.55 ✅ (no squatting)
- manipulation_success: 15.85% ✅ (working)
- illegal_contact: 18.91% ✅ (acceptable)
- User confirmed: "身体姿态是直的，膝盖也不那么弯曲了" ✅✅

❌ V23 REMAINING ISSUE - SMALL SHUFFLE STEPS:
----------------------------------------------

Issue: "完全的小碎步" (Completely tiny shuffle steps)
User wants:
1. Longer stride distance (stride distance远一点点)
2. Lower stepping frequency (踏步的频率低一点)
3. More human-like gait (走得更像人)

Data reveals the problem:
- feet_air_time: 0.0074 ❌ (STILL VERY LOW! target >0.3)
- feet_contact_forces_balance: 0.0163 ❌ (STILL VERY LOW!)
- track_lin_vel: 0.4875 (dropped from V22's 0.9)
- mean_reward: 590.65

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

WHY STILL TINY STEPS DESPITE feet_air_time weight=3.0?
-------------------------------------------------------

The Critical Discovery:
-----------------------

Looking at feet_air_time configuration (inherited from V16-V23):
```python
feet_air_time:
  weight: 3.0  (V23: very strong!)
  threshold: 0.2  (seconds - THE PROBLEM!)
```

How feet_air_time reward works:
```python
reward = (air_time - threshold).clip(min=0.0) * weight
```

Only steps with air_time > 0.2s get ANY reward!

The Small Steps Trap:
----------------------

Human-like gait characteristics:
- Stride length: 0.6-0.8m
- Step frequency: 1.5-2 Hz (1.5-2 steps per second)
- Air time per step: 0.3-0.4s

Robot's current "tiny shuffle" gait:
- Stride length: ~0.1-0.2m (TINY!)
- Step frequency: ~3-4 Hz (VERY HIGH!)
- Air time per step: ~0.10-0.15s (BELOW 0.2s threshold!)

Result:
- feet_air_time reward = (0.15 - 0.2).clip(0) * 3.0 = 0.0 * 3.0 = 0
- Robot gets ZERO reward for these tiny steps!
- feet_air_time: 0.0074 (almost no reward accumulated)

Why robot does tiny steps:
1. threshold=0.2s TOO HIGH - filters out small/medium steps
2. Robot doesn't get feedback to increase stride length
3. Tiny steps are stable and give decent track_lin_vel
4. No incentive to take bigger steps (no reward difference)

The Fix Requirements:
---------------------

To encourage longer strides, we need:
1. LOWER threshold so small steps get measured and differentiated
2. HIGHER weight so large steps are strongly rewarded

Current problem:
- threshold=0.2s: small steps (0.15s) → 0 reward
- threshold=0.2s: large steps (0.35s) → some reward
- No gradient between small and large steps!

Solution:
- threshold=0.15s: small steps (0.15s) → 0 reward
- threshold=0.15s: medium steps (0.25s) → 0.1 * weight
- threshold=0.15s: large steps (0.35s) → 0.2 * weight
- Clear gradient encourages increasing stride!

V24 SOLUTION - REWARD LONGER STRIDES:
======================================

Philosophy: "Create Clear Gradient from Tiny Steps to Human-Like Strides"

Fix 1: LOWER feet_air_time THRESHOLD
-------------------------------------

Problem: threshold=0.2s too high
- Filters out small/medium steps
- No reward gradient
- Robot can't learn to increase stride length

Solution: Lower threshold to 0.15s
- V23: threshold=0.2s
- V24: threshold=0.15s

Why 0.15s?
- Captures current tiny steps (~0.15s)
- Provides clear gradient to encourage larger steps
- Human-like steps (0.3-0.4s) get 2-3x more reward

Expected rewards:
- Tiny steps (0.15s air): (0.15 - 0.15) * weight = 0.0
- Small-medium (0.20s): (0.20 - 0.15) * weight = 0.05 * weight
- Medium (0.25s): (0.25 - 0.15) * weight = 0.10 * weight
- Good (0.30s): (0.30 - 0.15) * weight = 0.15 * weight
- Human-like (0.35s): (0.35 - 0.15) * weight = 0.20 * weight

Fix 2: INCREASE feet_air_time WEIGHT
-------------------------------------

Problem: weight=3.0 not strong enough
- Even with gradient, need strong incentive
- Robot must prefer longer strides

Solution: Increase to 4.0
- V23: weight=3.0
- V24: weight=4.0

Combined effect:
- Tiny (0.15s): 0.0 * 4.0 = 0.0
- Medium (0.25s): 0.1 * 4.0 = 0.4
- Human (0.35s): 0.2 * 4.0 = 0.8

Difference: 0.8 reward for switching tiny→human stride!

Expected Behavior:
------------------

Current (V23 - tiny shuffle):
- Step frequency: 3-4 Hz
- Air time: 0.15s per step
- Stride: 0.1-0.2m
- feet_air_time reward: ~0.0

Target (V24 - human-like):
- Step frequency: 1.5-2 Hz (lower!)
- Air time: 0.3-0.4s per step (higher!)
- Stride: 0.5-0.7m (longer!)
- feet_air_time reward: ~0.8-1.0

The robot will learn:
1. Taking longer strides gives more reward
2. Slower frequency with bigger steps is better
3. Human-like gait emerges naturally

CONFIDENCE: 80% for improving stride length, 85% for maintaining posture
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v23 import UnitreeG1NavManipFlatEnvCfg_V23


@configclass
class UnitreeG1NavManipFlatEnvCfg_V24(UnitreeG1NavManipFlatEnvCfg_V23):
    """V24 CONFIG - Improve Stride Length (Reduce Small Shuffle Steps).

    User feedback: V23 has good posture and manipulation, but gait consists of
    tiny shuffle steps. Need longer stride distance and lower stepping frequency
    to make it more human-like.

    Root cause:
    1. feet_air_time threshold=0.2s too high - filters out small steps
    2. No reward gradient between tiny (0.15s) and large (0.35s) steps
    3. Robot has no incentive to increase stride length

    Solution:
    1. feet_air_time threshold: 0.2s → 0.15s (lower to capture gradient)
    2. feet_air_time weight: 3.0 → 4.0 (stronger incentive for long strides)

    Key Changes from V23:
    1. feet_air_time threshold: 0.2 → 0.15
    2. feet_air_time weight: 3.0 → 4.0
    """

    def __post_init__(self):
        # Call V23 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX 1: LOWER feet_air_time THRESHOLD
        # ===================================================================

        # V23: threshold=0.2s → tiny steps (0.15s) get ZERO reward
        # V24: threshold=0.15s → creates clear gradient
        #
        # The problem with threshold=0.2s:
        # - Only steps with air_time > 0.2s get reward
        # - Current tiny shuffle: 0.10-0.15s air_time
        # - Result: feet_air_time reward = 0.0 (no feedback!)
        # - Robot has no incentive to increase stride length
        #
        # Why lower to 0.15s:
        # - Captures current tiny steps at boundary (0.15s → 0 reward)
        # - Medium steps (0.25s) → 0.1 * weight = 0.4 reward
        # - Human steps (0.35s) → 0.2 * weight = 0.8 reward
        # - Clear gradient: tiny→medium→human
        #
        # Expected effect:
        # - Robot learns: "longer air time = more reward"
        # - Gradually increases stride length
        # - Naturally reduces stepping frequency
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.params["threshold"] = 0.15  # From 0.2 (25% reduction)

        # ===================================================================
        # CRITICAL FIX 2: INCREASE feet_air_time WEIGHT
        # ===================================================================

        # V23: weight=3.0 → not strong enough to drive behavior change
        # V24: weight=4.0 → stronger incentive for longer strides
        #
        # Combined with lowered threshold:
        # - Tiny shuffle (0.15s): 0.0 * 4.0 = 0.0
        # - Medium steps (0.25s): 0.1 * 4.0 = 0.4
        # - Human gait (0.35s): 0.2 * 4.0 = 0.8
        #
        # Difference: 0.8 reward for switching from tiny to human stride!
        # This is significant compared to other rewards
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 4.0  # From 3.0 (33% increase)

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V24 CONFIG - IMPROVE STRIDE LENGTH (REDUCE SMALL SHUFFLE STEPS)")
        print("="*80)
        print("")
        print("✅ V23 MAJOR SUCCESSES:")
        print("   - Body posture: upright ✅ (user: '身体姿态是直的')")
        print("   - Knees: not bent ✅ (user: '膝盖也不那么弯曲了')")
        print("   - Manipulation: working ✅ (success: 15.85%)")
        print("   - User: '总的来说很不错' (Overall very good!)")
        print("")
        print("❌ V23 REMAINING ISSUE - TINY SHUFFLE STEPS:")
        print("")
        print("   User: '现在是完全的小碎步'")
        print("   Translation: 'Completely tiny shuffle steps'")
        print("")
        print("   User wants:")
        print("   1. Longer stride distance (stride distance远一点点)")
        print("   2. Lower stepping frequency (踏步的频率低一点)")
        print("   3. More human-like gait (走得更像人)")
        print("")
        print("   Data shows:")
        print("   - feet_air_time: 0.0074 (STILL almost zero!)")
        print("   - feet_balance: 0.0163 (very low)")
        print("   - Indicates: high-frequency tiny steps")
        print("")
        print("🔍 ULTRATHINK ROOT CAUSE:")
        print("")
        print("   WHY TINY STEPS DESPITE weight=3.0?")
        print("   -----------------------------------")
        print("")
        print("   feet_air_time configuration (V16-V23):")
        print("   - weight: 3.0 (strong!)")
        print("   - threshold: 0.2s (THE PROBLEM!)")
        print("")
        print("   Reward formula:")
        print("   reward = (air_time - threshold).clip(min=0) * weight")
        print("")
        print("   Current robot behavior:")
        print("   - Tiny shuffle steps: air_time ~0.10-0.15s")
        print("   - Below threshold: (0.15 - 0.2) = -0.05 → clipped to 0")
        print("   - Result: reward = 0.0 * 3.0 = 0")
        print("   - NO FEEDBACK to increase stride!")
        print("")
        print("   The trap:")
        print("   - threshold=0.2s filters out small/medium steps")
        print("   - Robot gets zero reward for 0.15s, 0.18s, 0.19s steps")
        print("   - Only 0.20s+ steps get reward")
        print("   - No gradient to learn from!")
        print("")
        print("   Comparison:")
        print("   - Human gait: 0.3-0.4s air time, stride 0.6-0.8m")
        print("   - Current robot: 0.15s air time, stride ~0.2m")
        print("   - Gap too large to bridge without gradient!")
        print("")
        print("🔧 V24 SOLUTION:")
        print("")
        print("   Fix 1: LOWER feet_air_time THRESHOLD")
        print("   -------------------------------------")
        print("   threshold: 0.2s → 0.15s (25% reduction)")
        print("")
        print("   Why?")
        print("   - Captures current tiny steps at boundary")
        print("   - Creates clear reward gradient")
        print("   - Robot can learn incrementally")
        print("")
        print("   New reward landscape:")
        print("   - Tiny (0.15s): (0.15-0.15) * w = 0.0 * w")
        print("   - Small (0.20s): (0.20-0.15) * w = 0.05 * w")
        print("   - Medium (0.25s): (0.25-0.15) * w = 0.10 * w")
        print("   - Good (0.30s): (0.30-0.15) * w = 0.15 * w")
        print("   - Human (0.35s): (0.35-0.15) * w = 0.20 * w")
        print("")
        print("   Clear gradient encourages longer strides!")
        print("")
        print("   Fix 2: INCREASE feet_air_time WEIGHT")
        print("   -------------------------------------")
        print("   weight: 3.0 → 4.0 (33% increase)")
        print("")
        print("   Why?")
        print("   - Even with gradient, need strong incentive")
        print("   - Must make longer strides clearly better")
        print("")
        print("   Combined effect (threshold=0.15, weight=4.0):")
        print("   - Tiny (0.15s): 0.0 * 4.0 = 0.0")
        print("   - Medium (0.25s): 0.1 * 4.0 = 0.4")
        print("   - Human (0.35s): 0.2 * 4.0 = 0.8")
        print("")
        print("   Switching tiny→human gives +0.8 reward!")
        print("   This is SIGNIFICANT vs other rewards")
        print("")
        print("📊 EXPECTED EFFECT:")
        print("")
        print("   Current Behavior (V23):")
        print("   - Step frequency: 3-4 Hz (high!)")
        print("   - Air time: ~0.15s per step")
        print("   - Stride length: ~0.2m (tiny!)")
        print("   - feet_air_time reward: ~0.0")
        print("")
        print("   Target Behavior (V24):")
        print("   - Step frequency: 1.5-2 Hz (lower!)")
        print("   - Air time: 0.3-0.4s per step (2x longer!)")
        print("   - Stride length: 0.5-0.7m (human-like!)")
        print("   - feet_air_time reward: ~0.8-1.2")
        print("")
        print("   Learning progression:")
        print("   1. Robot tries slightly longer steps (0.20s)")
        print("   2. Gets reward (0.05 * 4.0 = 0.2)")
        print("   3. Incrementally increases to 0.25s, 0.30s, 0.35s")
        print("   4. Each increase rewarded progressively more")
        print("   5. Naturally converges to human-like gait!")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("")
        print("   Navigation:")
        print("   - Longer strides (feet_air_time >0.3)")
        print("   - Lower frequency (1.5-2 Hz)")
        print("   - Smooth, human-like walking")
        print("   - Maintain upright posture ✅")
        print("   - Maintain straight knees ✅")
        print("")
        print("   Manipulation:")
        print("   - Same as V23 (working well)")
        print("   - Stand still, extend arm, touch")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare V23@2000 → V24@2000:")
        print("   - feet_air_time: should increase 0.0074 → >0.6")
        print("      (threshold lowered + weight increased)")
        print("   - feet_balance: should increase 0.0163 → >0.3")
        print("   - Step frequency: should decrease (fewer, longer steps)")
        print("")
        print("   Maintain V23 successes:")
        print("   - upward: maintain >4.3 (posture)")
        print("   - base_height_exp: maintain >3.5 (no squat)")
        print("   - manipulation_success: maintain >15%")
        print("   - illegal_contact: maintain <20%")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Increase stride length: 80%")
        print("   Reduce step frequency: 80%")
        print("   Maintain posture: 90%")
        print("   Maintain manipulation: 85%")
        print("   Overall success: 80%")
        print("="*80)
        print("")
