# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""V15 CONFIG - STRENGTHEN TORSO JOINT CONSTRAINT

ROOT CAUSE ANALYSIS (V14 Training 2000 iters):
==============================================

V14 RESULTS:
------------
✅ flat_orientation: 0.5895 (improved from V13's 0.42)
✅ upward: 4.4890 (improved from V13's 1.34)
✅ distance: 0.999m (closer than V13's 1.48m)
✅ All V13 behaviors maintained

❌ REMAINING PROBLEM:
   User: "为什么上半身还是后仰？"

CRITICAL INSIGHT:
=================

G1 Robot Structure:
- base_link = "torso_link" (pelvis)
- torso_joint connects pelvis to upper body
- flat_orientation & upward constrain BASE (pelvis) orientation ✅
- But torso JOINT can still bend backward! ❌

Data Evidence:
--------------
V14 Reward Magnitudes:
- upward: 4.4890 (very strong!)
- base_heading: 4.8844 (very strong!)
- reach_target_pos: 5.6174 (very strong!)
- joint_deviation_torso: -0.0497 (90x weaker!) ❌

Physics:
--------
When robot extends arm forward:
1. Center of mass shifts forward
2. Pelvis (base) stays upright (upward & flat_orientation working)
3. Torso joint bends backward to compensate
4. joint_deviation_torso (-0.0497) too weak to prevent this

V15 SOLUTION:
=============

**Philosophy**: "Constrain Torso Joint to Prevent Backward Bend"

Key Change:
-----------
joint_deviation_torso: -0.1 → -0.5 (5x increase)

Effect:
-------
- Stronger penalty for torso joint deviation
- Prevents backward bend when arm extends
- Maintains V14's base orientation improvements
- Low risk: joint deviation is well-tested

Expected Behavior:
------------------
1. Pelvis stays upright (flat_orientation: 2.5, upward: 1.5) ✅
2. Torso joint stays straight (joint_deviation: -0.5) ✅
3. Overall upper body appears upright

CONFIDENCE: 85% this will fix backward lean
"""

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

import isaaclab.envs.mdp as isaaclab_mdp

from manipulation.config.g1.flat_navmanip_env_cfg_v14 import UnitreeG1NavManipFlatEnvCfg_V14


@configclass
class UnitreeG1NavManipFlatEnvCfg_V15(UnitreeG1NavManipFlatEnvCfg_V14):
    """V15 CONFIG - Strengthen Torso Joint Constraint.

    Root cause: V14's joint_deviation_torso (-0.0497) is 90x weaker than upward (4.49).
    Torso joint bends backward to compensate for arm extension.

    Key Changes from V14:
    1. joint_deviation_torso: -0.1 → -0.5 (5x increase - prevent backward bend)
    2. KEEP all V14 settings (flat_orientation: 2.5, upward: 1.5)
    """

    def __post_init__(self):
        # Call V14 post_init to inherit all settings
        super().__post_init__()

        # ===================================================================
        # CRITICAL FIX: STRENGTHEN TORSO JOINT CONSTRAINT
        # ===================================================================

        # V14: joint_deviation_torso = -0.0497 (too weak, 90x weaker than upward)
        # V15: Increase to -0.5 to prevent backward bend
        if hasattr(self.rewards, 'joint_deviation_torso'):
            self.rewards.joint_deviation_torso.weight = -0.5  # From -0.1 (5x increase)
        else:
            # If not exists, create it (inherit joint_names from V4/V5)
            self.rewards.joint_deviation_torso = RewTerm(
                func=isaaclab_mdp.joint_deviation_l1,
                weight=-0.5,
                params={"asset_cfg": SceneEntityCfg("robot", joint_names="torso_joint")},
            )

        # ===================================================================
        # PRINT CONFIGURATION SUMMARY
        # ===================================================================
        print("\n" + "="*80)
        print("V15 CONFIG - STRENGTHEN TORSO JOINT CONSTRAINT")
        print("="*80)
        print("")
        print("❌ V14 PROBLEM:")
        print("   User: '为什么上半身还是后仰？'")
        print("")
        print("🔍 ROOT CAUSE ANALYSIS:")
        print("")
        print("   V14 Reward Magnitudes:")
        print("   - upward: 4.4890 (very strong!)")
        print("   - base_heading: 4.8844 (very strong!)")
        print("   - reach_target_pos: 5.6174 (very strong!)")
        print("   - joint_deviation_torso: -0.0497 (90x weaker!) ❌")
        print("")
        print("   Key Insight:")
        print("   - flat_orientation & upward constrain BASE (pelvis) ✅")
        print("   - Torso JOINT can still bend backward ❌")
        print("   - When arm extends forward, torso bends back to balance")
        print("")
        print("🔧 V15 SOLUTION:")
        print("")
        print("   1. joint_deviation_torso: -0.1 → -0.5 (5x increase)")
        print("      - Prevent torso joint backward bend")
        print("      - Strong enough to resist arm extension torque")
        print("")
        print("   2. KEEP all V14 settings:")
        print("      - flat_orientation: 2.5 ✅")
        print("      - upward: 1.5 ✅")
        print("      - base_heading: 6.0 ✅")
        print("      - lateral_velocity: -1.5 ✅")
        print("      - reach_target_pos (gate_distance=1.0, ee_body_name) ✅")
        print("")
        print("🎯 EXPECTED BEHAVIOR:")
        print("   - Pelvis upright (flat_orientation + upward working)")
        print("   - Torso joint straight (joint_deviation: -0.5)")
        print("   - Overall upper body upright (no backward lean)")
        print("   - Maintain V13/V14 successes (face target, gate working)")
        print("")
        print("📊 MONITORING METRICS:")
        print("")
        print("   Compare to V14 (iter 2000):")
        print("   - joint_deviation_torso: should increase from -0.0497 to > -0.3")
        print("   - Visually: upper body should be more upright")
        print("   - Maintain: base_heading ~4.9, reach_target_pos ~5.6")
        print("   - Maintain: upward ~4.5, flat_orientation ~0.6")
        print("")
        print("⚠️  RISK ASSESSMENT:")
        print("   - Low risk: joint_deviation is well-tested reward")
        print("   - If -0.5 too strong (manipulation fails), try -0.3")
        print("   - V13 had torso_joint constraint and worked")
        print("")
        print("🎯 CONFIDENCE:")
        print("   Fix backward lean: 85%")
        print("   Maintain V14 successes: 90%")
        print("="*80)
        print("")
