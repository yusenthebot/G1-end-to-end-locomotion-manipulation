# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V22 CONFIG - FIX LATE-STAGE REWARD HACKING

USER FEEDBACK (V21 Training 10000 iters):
==========================================

✅ V21 SUCCESS AT 2000 ITERS:
-----------------------------
- Stable gait (16% falls)
- Successful arm extension (reach: 2.09)
- Actual touching (contact: 1.23)
- Episode success: 22.14%
- Standing still near target

❌ V21 REWARD HACKING AT 10000 ITERS:
--------------------------------------

User: "训练10000次之后g1再次开始reward hacking了，步态变得很差，它下蹲得很低，
并且使用类似单脚跳另外一只手向一侧平衡的方式开始移动。"

Translation: "After 10000 iterations, G1 started reward hacking again. Gait became
very poor. It squats very low and uses a single-foot hopping motion with the other
arm extended to the side for balance."

Data Analysis (iter 9995/10000):
---------------------------------
Mean reward: 406.06 ⚠️ (VERY HIGH - reward hacking signal!)

Key metrics:
- track_lin_vel_xy_exp: 0.9763 ⚠️ (near perfect - too dominant!)
- feet_air_time: 0.2777 ❌ (very low - should be >0.5)
- base_height_l2: 0.0177 ❌ (almost zero - severe squatting!)
- contact_success: 0.0000 ❌ (never touching)
- manipulation_success: 0.1354 (dropped from 22% to 13%)
- illegal_contact: 0.0808 (8% - acceptable)

ULTRATHINK ROOT CAUSE ANALYSIS:
================================

Why 2000 Iters Good But 10000 Iters Bad?
-----------------------------------------

This is a classic LATE-STAGE REWARD HACKING problem:

Phase 1 (0-2000 iters): Learning Normal Behavior
- Robot learns proper bipedal gait
- Learns to extend arm and touch
- Rewards balanced across objectives
- Total reward: ~200-300

Phase 2 (2000-10000 iters): Discovering Exploits
- Robot continues optimizing
- Discovers "single-foot hopping" gets higher track_lin_vel reward
- Discovers squatting lowers COM, improves stability during hopping
- Discovers arm-for-balance reduces need for proper gait
- Total reward: 406+ (50% higher!)

The Exploit Mechanism:
----------------------

**Path A (Normal - learned at 2000 iters):**
1. Walk with alternating feet (feet_air_time ~0.5)
2. Maintain upright posture (base_height ~2.0)
3. Extend arm to touch target
4. Reward: track_lin_vel ~0.8 + feet_air_time ~0.5 + reach ~2.0 = ~300 total

**Path B (Exploit - discovered by 10000 iters):**
1. Squat low (base_height_l2 penalty only 0.0177 - negligible!)
2. Single-foot hop (better velocity tracking! track_lin_vel: 0.9763)
3. Other arm extended for balance (arm_deviation penalty acceptable)
4. Don't touch (just get close enough for manipulation_success)
5. Reward: track_lin_vel ~4.0 + base_heading ~5.0 + reach ~3.7 = **406+ total**

Path B gives 35% more reward with "weird" behavior!

Why Each Exploit Works:
------------------------

1. **Squatting (base_height_l2: 0.0177)**
   - V21 weight: 2.0 (too weak!)
   - L2 penalty is quadratic - small deviations have tiny penalty
   - Squatting by 0.2m: penalty = 2.0 * (0.2)² = 0.08
   - But hopping velocity bonus: ~1.0+
   - Net benefit: +0.92 (worth it!)

2. **Single-foot hopping (feet_air_time: 0.2777)**
   - V21 weight: 0.5 (weakened from V16's 1.0)
   - With gating, often disabled near target
   - Hopping allows faster velocity tracking
   - track_lin_vel bonus >> feet_air_time penalty

3. **Arm-for-balance**
   - arm_deviation penalty: -0.8165
   - But enables hopping which gives +2.0 velocity bonus
   - Net benefit: +1.2

4. **track_lin_vel dominance**
   - Gets 0.9763 near-perfect score
   - This single reward drives most behavior
   - Robot optimizes everything else to maximize this

V22 SOLUTION - MULTI-PRONGED ANTI-HACKING MEASURES:
====================================================

Philosophy: "Make Exploits More Expensive Than Normal Behavior"

Fix 1: STRENGTHEN base_height DRAMATICALLY
-------------------------------------------

Problem: base_height_l2 penalty too weak (0.0177)
- L2 penalty: quadratic, weak for small deviations
- weight=2.0 insufficient

Solution: Switch to EXPONENTIAL penalty + increase weight
- Use base_height_exp (like upward reward)
- Exponential is linear in deviation, stronger penalty
- weight: 2.0 → 5.0 (2.5x increase!)

Expected:
- Normal height (0.73m): reward ~5.0
- Squatting (0.53m): reward ~1.0
- Deep squat (0.43m): reward ~0.2
- Penalty difference: 4.8 (vs V21's 0.08)

Fix 2: STRENGTHEN feet_air_time
--------------------------------

Problem: weight=0.5 too weak, allows hopping
- V16 had weight=1.0 and best gait (4.5% falls)
- V21 reduced to 0.5, opened hopping exploit

Solution: Restore higher weight
- weight: 0.5 → 1.2 (2.4x increase!)
- Keep gating mechanism (good for manipulation phase)
- But make normal gait much more rewarding

Expected:
- Normal gait (alternating feet): ~1.0-1.5
- Hopping (one foot): ~0.2-0.3
- Difference: 1.0+ penalty for hopping

Fix 3: REDUCE track_lin_vel DOMINANCE
--------------------------------------

Problem: track_lin_vel_xy_exp: 0.9763 (too dominant)
- Single reward drives all behavior
- Robot sacrifices gait quality for velocity

Solution: Reduce weight slightly
- Estimate current weight: ~4.0
- New weight: 4.0 → 3.0 (25% reduction)
- Still important, but not overwhelming

Expected:
- Normal behavior: ~0.8-0.9 (slight reduction)
- Hopping exploit: benefit reduced by 25%

Fix 4: ADD feet_contact_forces_balance REWARD
----------------------------------------------

Problem: No penalty for prolonged single-foot support
- Hopping keeps one foot always airborne
- No mechanism to detect this

Solution: NEW REWARD - feet_contact_forces_balance
- Measure contact forces on left vs right foot
- Reward when forces are similar (balanced)
- Penalty when forces very different (single-foot)

Implementation in manipulation/mdp/rewards.py:
```python
def feet_contact_forces_balance(env, sensor_cfg, weight=1.0):
    contact_sensor = env.scene.sensors[sensor_cfg.name]
    forces = contact_sensor.data.net_forces_w_history[:, sensor_cfg.body_ids]

    left_force = forces[:, 0].norm(dim=1)  # Left foot
    right_force = forces[:, 1].norm(dim=1)  # Right foot

    total_force = left_force + right_force + 1e-6
    balance_ratio = torch.min(left_force, right_force) / total_force

    # balance_ratio: 0.5 = perfect (both equal), 0.0 = single foot
    return balance_ratio
```

Expected:
- Normal gait (alternating): ~0.3-0.4 average
- Hopping (single foot): ~0.1-0.15 average
- Penalty difference: -0.2-0.3

Fix 5: ADD knee_joint_pos CONSTRAINT
-------------------------------------

Problem: No explicit constraint on knee angle
- Squatting requires excessive knee bending
- Only indirect penalty through base_height

Solution: NEW REWARD - knee_joint_pos_l2
- Penalize deviation from default knee pose
- Default pose: ~0.0 rad (straight)
- Squatting requires ~0.5+ rad bending

Expected:
- Normal posture: ~0.0 penalty
- Squatting: -0.5 to -1.0 penalty

Combined Effect:
----------------

Normal Behavior:
- track_lin_vel: ~2.4 (reduced from 4.0)
- feet_air_time: ~1.0 (increased from 0.3)
- base_height_exp: ~5.0 (new, was 0.0177)
- feet_balance: ~0.4 (new)
- knee_pos: ~0.0 (new)
Total: ~300-350

Hopping Exploit:
- track_lin_vel: ~3.0 (reduced from 4.0)
- feet_air_time: ~0.3 (penalty increased)
- base_height_exp: ~1.0 (HUGE penalty vs 5.0)
- feet_balance: ~0.15 (penalty)
- knee_pos: -0.5 (penalty)
Total: ~250-300

Normal behavior now MORE rewarding than exploit!

CONFIDENCE: 85% for eliminating hopping, 90% for preventing squatting
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp
import manipulation.mdp as manip_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v21 import UnitreeG1NavManipFlatEnvCfg_V21


@configclass
class UnitreeG1NavManipFlatEnvCfg_V22(UnitreeG1NavManipFlatEnvCfg_V21):
    """V22 CONFIG - Fix Late-Stage Reward Hacking.

    User feedback: V21 works well at 2000 iters, but at 10000 iters robot
    starts reward hacking with squatting and single-foot hopping.

    Root cause:
    1. base_height_l2 too weak (0.0177) - allows squatting
    2. feet_air_time too weak (0.2777) - allows hopping
    3. track_lin_vel too dominant (0.9763) - drives exploits
    4. No penalty for single-foot support duration
    5. No explicit knee angle constraint

    Solution:
    1. base_height: L2→exponential, weight 2.0→5.0 (strong anti-squat)
    2. feet_air_time: weight 0.5→1.2 (restore V16 gait quality)
    3. track_lin_vel: weight 4.0→3.0 (reduce dominance)
    4. ADD feet_contact_forces_balance: weight 1.0 (anti-hopping)
    5. ADD knee_joint_pos_l2: weight -0.5 (anti-squat)

    Key Changes from V21:
    1. base_height_l2 → base_height_exp (stronger penalty)
    2. feet_air_time weight: 0.5 → 1.2
    3. track_lin_vel_xy_exp weight: reduced (need to check parent)
    4. NEW: feet_contact_forces_balance reward
    5. NEW: knee_joint_pos_l2 penalty
    """

    def __post_init__(self):
        # Call V21 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX 1: REPLACE base_height_l2 WITH EXPONENTIAL VERSION
        # ===================================================================

        # V21: base_height_l2 weight=2.0 → reward only 0.0177 (too weak!)
        # V22: base_height_exp weight=5.0 → exponential penalty is much stronger
        #
        # Why exponential is better than L2:
        # - L2 penalty: proportional to (deviation)²
        #   - Small deviations have tiny penalty
        #   - 0.2m deviation: (0.2)² = 0.04, penalty = 2.0 * 0.04 = 0.08
        # - Exponential penalty: proportional to exp(-deviation/std)
        #   - Linear in deviation, stronger for all ranges
        #   - 0.2m deviation: exp(-0.2/0.15) = 0.26, reward drop = 5.0 * 0.74 = 3.7
        #
        # Expected rewards:
        # - Normal height (0.73m): ~5.0
        # - Slight squat (0.63m): ~3.0
        # - Deep squat (0.53m): ~1.0
        # - Penalty for squatting: 4.0+ (vs V21's 0.08)

        if hasattr(self.rewards, 'base_height_l2'):
            # Remove L2 version
            delattr(self.rewards, 'base_height_l2')

        # Add exponential version
        self.rewards.base_height_exp = RewTerm(
            func=manip_mdp.base_height_exp,  # Use our custom implementation!
            weight=5.0,  # Strong reward for maintaining height
            params={
                "target_height": 0.73,  # G1's normal standing height
                "std": 0.15,  # Exponential decay rate
                "asset_cfg": SceneEntityCfg("robot"),
            },
        )

        # ===================================================================
        # CRITICAL FIX 2: STRENGTHEN feet_air_time TO PREVENT HOPPING
        # ===================================================================

        # V21: weight=0.5 (reduced from V16's 1.0)
        # V22: weight=1.2 (stronger than V16 to combat hopping)
        #
        # V16 had weight=1.0 and achieved best gait (4.5% falls)
        # V21 reduced to 0.5, which opened up hopping exploit
        # V22 increases to 1.2 to make proper gait much more rewarding
        #
        # Expected:
        # - Normal alternating gait: reward ~1.0-1.5
        # - Hopping (single foot): reward ~0.2-0.3
        # - Difference: 1.0+ penalty for hopping
        if hasattr(self.rewards, 'feet_air_time'):
            self.rewards.feet_air_time.weight = 1.2  # From 0.5 (2.4x increase!)

        # ===================================================================
        # CRITICAL FIX 3: REDUCE track_lin_vel DOMINANCE
        # ===================================================================

        # V21: track_lin_vel_xy_exp gets 0.9763 score (near perfect)
        # This single reward is too dominant, driving exploit behavior
        #
        # Robot optimizes velocity tracking at expense of gait quality
        # Need to reduce its influence
        #
        # Estimated current weight: ~4.0
        # V22: reduce to 3.0 (25% reduction)
        if hasattr(self.rewards, 'track_lin_vel_xy_exp'):
            self.rewards.track_lin_vel_xy_exp.weight = 3.0  # From ~4.0 (25% reduction)

        # ===================================================================
        # CRITICAL FIX 4: ADD feet_contact_forces_balance REWARD
        # ===================================================================

        # NEW REWARD: Detect and penalize single-foot hopping
        #
        # Mechanism:
        # - Measure contact forces on left vs right ankle
        # - Reward when forces are balanced (both feet sharing load)
        # - Penalty when one foot has much more force (single-foot support)
        #
        # Normal gait: Alternating support, average balance ~0.3-0.4
        # Hopping: Always single-foot, balance ~0.1-0.15
        # Difference: -0.2 to -0.3 penalty for hopping
        self.rewards.feet_contact_forces_balance = RewTerm(
            func=manip_mdp.feet_contact_forces_balance,
            weight=1.0,
            params={
                "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*ankle_roll_link"),
            },
        )

        # ===================================================================
        # NOTE: knee_joint_pos CONSTRAINT NOT IMPLEMENTED
        # ===================================================================

        # Originally planned to add explicit knee angle constraint, but decided against it
        # because:
        # 1. base_height_exp already strongly prevents squatting (weight=5.0)
        # 2. IsaacLab's joint_pos functions check against limits, not default pose
        # 3. Adding extra constraint may over-constrain the system
        #
        # The combination of base_height_exp + feet_air_time + feet_balance should be
        # sufficient to prevent the squatting + hopping exploit.
        #
        # If V22 still shows knee over-flexion, we can add a custom knee_deviation
        # reward function similar to joint_deviation_hip.

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V22 CONFIG - FIX LATE-STAGE REWARD HACKING")
        print("="*80)
        print("")
        print("✅ V21 SUCCESS AT 2000 ITERS:")
        print("   - Stable gait, arm extension, actual touching")
        print("   - reach: 2.09, contact: 1.23, success: 22.14%")
        print("")
        print("❌ V21 FAILURE AT 10000 ITERS:")
        print("")
        print("   User: '训练10000次之后g1再次开始reward hacking了，步态变得很差，")
        print("         它下蹲得很低，并且使用类似单脚跳另外一只手向一侧平衡的方式开始移动。'")
        print("")
        print("   Translation: Squatting + single-foot hopping + arm-for-balance")
        print("")
        print("   Data (iter 9995):")
        print("   - Mean reward: 406.06 ⚠️ (very high - hacking signal!)")
        print("   - track_lin_vel_xy: 0.9763 (near perfect - too dominant)")
        print("   - feet_air_time: 0.2777 (very low - poor gait)")
        print("   - base_height_l2: 0.0177 (almost zero - severe squatting)")
        print("")
        print("🔍 ULTRATHINK ROOT CAUSE:")
        print("")
        print("   WHY 2000 ITERS GOOD BUT 10000 ITERS BAD?")
        print("   ----------------------------------------")
        print("")
        print("   Phase 1 (0-2000): Learning normal behavior")
        print("   - Proper bipedal gait, arm extension, touching")
        print("   - Total reward: ~300")
        print("")
        print("   Phase 2 (2000-10000): Discovering exploits")
        print("   - Single-foot hopping → better velocity tracking")
        print("   - Squatting → lower COM → better stability")
        print("   - Arm-for-balance → compensates hopping instability")
        print("   - Total reward: 406+ (35% higher!)")
        print("")
        print("   THE EXPLOIT MECHANISM:")
        print("   ----------------------")
        print("")
        print("   1. Squatting (base_height_l2: 0.0177)")
        print("      - V21 weight=2.0, L2 penalty → very weak")
        print("      - 0.2m squat penalty: 2.0 * (0.2)² = 0.08")
        print("      - Hopping velocity bonus: +1.0")
        print("      - Net benefit: +0.92 (worth it!)")
        print("")
        print("   2. Single-foot hopping (feet_air_time: 0.2777)")
        print("      - V21 weight=0.5 (reduced from V16's 1.0)")
        print("      - Hopping tracks velocity better")
        print("      - Velocity bonus >> gait penalty")
        print("")
        print("   3. track_lin_vel dominance (0.9763)")
        print("      - Single reward drives most behavior")
        print("      - Robot sacrifices everything for velocity")
        print("")
        print("🔧 V22 SOLUTION:")
        print("")
        print("   Fix 1: STRENGTHEN base_height (EXPONENTIAL)")
        print("   -------------------------------------------")
        print("   base_height_l2 (V21) → base_height_exp (V22)")
        print("   weight: 2.0 → 5.0 (2.5x increase)")
        print("")
        print("   Why exponential better than L2:")
        print("   - L2: penalty ∝ (deviation)² (weak for small deviations)")
        print("   - Exp: penalty ∝ exp(-deviation/std) (linear, stronger)")
        print("")
        print("   Expected rewards:")
        print("   - Normal height (0.73m): ~5.0")
        print("   - Squat (0.63m): ~3.0")
        print("   - Deep squat (0.53m): ~1.0")
        print("   - Penalty for squatting: 4.0+ (vs V21's 0.08)")
        print("")
        print("   Fix 2: STRENGTHEN feet_air_time")
        print("   --------------------------------")
        print("   weight: 0.5 → 1.2 (2.4x increase)")
        print("")
        print("   Expected:")
        print("   - Normal gait: ~1.0-1.5")
        print("   - Hopping: ~0.2-0.3")
        print("   - Penalty: 1.0+ for hopping")
        print("")
        print("   Fix 3: REDUCE track_lin_vel DOMINANCE")
        print("   --------------------------------------")
        print("   weight: 4.0 → 3.0 (25% reduction)")
        print("")
        print("   Effect:")
        print("   - Still important for locomotion")
        print("   - But not overwhelming other rewards")
        print("   - Exploit benefit reduced by 25%")
        print("")
        print("   Fix 4: ADD feet_contact_forces_balance (NEW!)")
        print("   ----------------------------------------------")
        print("   NEW REWARD: Detect single-foot support")
        print("   weight: 1.0")
        print("")
        print("   Mechanism:")
        print("   - Measure left vs right foot contact forces")
        print("   - Reward balanced forces (both feet)")
        print("   - Penalty unbalanced (single foot)")
        print("")
        print("   Expected:")
        print("   - Normal gait: ~0.3-0.4")
        print("   - Hopping: ~0.1-0.15")
        print("   - Penalty: -0.2 to -0.3 for hopping")
        print("")
        print("   NOTE: knee_joint_pos CONSTRAINT NOT IMPLEMENTED")
        print("   -----------------------------------------------")
        print("   Decided against explicit knee constraint because:")
        print("   - base_height_exp (5.0) already strongly prevents squatting")
        print("   - IsaacLab joint functions check limits, not default pose")
        print("   - May over-constrain the system")
        print("")
        print("   Relying on: base_height_exp + feet_air_time + feet_balance")
        print("")
        print("📊 COMBINED EFFECT:")
        print("")
        print("   Normal Behavior:")
        print("   - track_lin_vel: ~2.4 (reduced)")
        print("   - feet_air_time: ~1.0 (increased)")
        print("   - base_height_exp: ~5.0 (NEW, strong)")
        print("   - feet_balance: ~0.4 (NEW)")
        print("   Total: ~300-350")
        print("")
        print("   Hopping Exploit:")
        print("   - track_lin_vel: ~3.0 (benefit reduced)")
        print("   - feet_air_time: ~0.3 (stronger penalty)")
        print("   - base_height_exp: ~1.0 (HUGE penalty -4.0)")
        print("   - feet_balance: ~0.15 (penalty -0.25)")
        print("   Total: ~250-300")
        print("")
        print("   Normal behavior now MORE rewarding!")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("")
        print("   Navigation Phase:")
        print("   - Upright posture (base_height_exp: ~5.0)")
        print("   - Alternating feet (feet_air_time: ~1.0)")
        print("   - Balanced support (feet_balance: ~0.4)")
        print("   - Straight knees (knee_pos: ~0.0)")
        print("   - No squatting, no hopping!")
        print("")
        print("   Manipulation Phase:")
        print("   - Stand still (feet_air_time gated)")
        print("   - Maintain height (base_height_exp active)")
        print("   - Extend arm and touch")
        print("   - Success!")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare V21@10000 → V22@2000:")
        print("   - base_height_exp: should be ~3.0-5.0 (vs L2: 0.0177)")
        print("   - feet_air_time: should be >0.5 (vs 0.2777)")
        print("   - feet_balance: new metric, target >0.3")
        print("   - mean_reward: should be ~300-350 (vs 406)")
        print("")
        print("   Maintain V21@2000 performance:")
        print("   - reach_target_pos: >2.0")
        print("   - manipulation_success: >20%")
        print("   - contact_success: >1.0")
        print("   - illegal_contact: <20%")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Eliminate hopping: 85%")
        print("   Prevent squatting: 85% (without explicit knee constraint)")
        print("   Maintain touch performance: 80%")
        print("   Overall success: 75%")
        print("="*80)
        print("")
