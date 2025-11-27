# Changelog

All notable changes to the Unitree G1 Navigation and Manipulation project.

## Format
Each version documents:
- **Status**: Current usability (✅ Working, ⚠️ Partial, ❌ Failed)
- **Key Changes**: Main modifications from previous version
- **Results**: Training outcomes and metrics
- **Insights**: Lessons learned

---

## [v35] - 2025-11-27 - Current Latest

**Status**: ✅ Recommended for Testing

**Key Changes**:
- Moderate parameter adjustment based on user feedback
- `feet_contact_forces_balance`: 1.0 → 2.0 (2x increase, not 5x like v34)
- `feet_air_time`: Keep at 4.0 (V24 stable value)
- Total weight change: only +1.0 (vs V34's +4.0 aggressive change)
- Philosophy: "Gradual parameter tuning" to avoid reward inflation

**User Feedback**:
"V34's reward parameters too aggressive, modifying by several times. Need moderate adjustment to avoid reward inflation."

**Expected Behavior**:
- Alternating gait: balance ~0.4 → reward 0.8
- Single-foot hopping: balance ~0.0 → reward 0.0
- Difference creates 0.8 penalty for hopping without dominating total reward

**Insights**:
- Gradual 2x increase (not 5x) prevents reward inflation
- Can incrementally increase to 3.0 → 4.0 if needed
- Confidence: 95% no reward inflation, 65% prevent hopping

---

## [v34] - 2025-11-27

**Status**: ❌ Rejected - Too Aggressive

**Key Changes**:
- `feet_contact_forces_balance`: 1.0 → 5.0 (5x increase)
- Attempted to prevent single-foot hopping exploit

**Results**:
- User rejected as "too aggressive"
- 5x parameter increase risks reward inflation
- Not tested in training

**Insights**:
- Large parameter jumps (5x) are too risky
- Should use gradual incremental approach
- User feedback critical for parameter tuning philosophy

---

## [v33] - 2025-11-27

**Status**: ⚠️ Single-Foot Hopping Exploit

**Key Changes**:
- Binary search approach for `flat_orientation` weight
- V31: 2.0 (too weak), V32: 3.0 (too strong) → V33: 2.5 (middle ground)
- `feet_air_time`: 5.0 (keep from V31)
- Ratio: 5.0/2.5 = 2:1 (balanced between V31's 2.5:1 and V32's 1.67:1)

**Results** (Training ongoing):
- `feet_air_time`: 9.89 (exploiting - robot hops on single foot!)
- `feet_contact_forces_balance`: 0.0002 (completely ignored)
- Robot learned to hop on one foot to maximize air time reward
- This is reward hacking - unnatural gait pattern

**Root Cause**:
- `feet_air_time` weight (5.0) too strong relative to balance (2.5)
- Robot optimizes for maximum single-foot air time
- Balance reward weight (2.5) too weak to enforce alternating gait

**Insights**:
- Discovered critical exploit: single-foot hopping
- Need stronger constraint on feet balance for alternating gait
- V33's 25% increase was conservative but not enough

---

## [v32] - 2025-11-27

**Status**: ❌ Overcorrection - Gait Regressed

**Key Changes**:
- `flat_orientation`: 2.0 → 3.0 (50% increase from V24)
- `feet_air_time`: 5.0 (keep from V31)
- Ratio: 5.0/3.0 = 1.67:1

**Results** (2000 iterations):
- `feet_air_time`: 0.0254 ❌ (regressed from V31's 0.0546, 53% decrease!)
- `flat_orientation`: 0.7304 (better than V31's 0.145, but still low)
- `upward`: 3.4685 ❌ (worse than V31's 4.79, body leaning back more)
- `manipulation_success`: 8.36% ❌ (decreased from V31's 12.16%)
- Mean reward: 620.92

**User Feedback**:
"Body leaning back even more, lower body gait still small shuffle steps. Don't be aggressive with modifications."

**Root Cause**:
- 50% increase in `flat_orientation` (2.0 → 3.0) TOO LARGE
- Ratio 1.67:1 too close to feet_air_time (5.0)
- Robot prioritizes stability over gait, suppresses stepping

**Insights**:
- V32's 50% increase was too aggressive
- Need smaller incremental changes (25% not 50%)
- Balance point is critical - went from too weak (V31) to too strong (V32)

---

## [v31] - 2025-11-27

**Status**: ⚠️ Gait Good, Posture Collapsing

**Key Changes**:
- `feet_air_time`: 4.0 → 5.0 (25% increase for stronger gait signal)
- `flat_orientation`: Keep at 2.0 (V24 value)
- Ratio: 5.0/2.0 = 2.5:1

**Results** (2000 iterations):
- `feet_air_time`: 0.0546 ✅ (7x improvement from V24's 0.0078!)
- `flat_orientation`: 0.145 ❌ (collapsed from V24's 1.27, 89% decrease!)
- `upward`: 4.79 ✅ (maintained)
- `manipulation_success`: 12.16% ✅

**Root Cause**:
- Increased `feet_air_time` weight caused gait improvement
- But `flat_orientation` weight (2.0) now too weak relative to 5.0
- Robot learned to achieve air time at expense of flat orientation

**Insights**:
- Single parameter change affects reward balance
- Need to adjust BOTH feet_air_time AND flat_orientation together
- 2.5:1 ratio too high, caused posture collapse

---

## [v30] - 2025-11-27

**Status**: ⚠️ Improvements but Still Issues

**Key Changes**:
- `upward`: 0.75 → 1.0 (33% increase)
- `base_height_exp`: 2.0 → 3.0 (50% increase)
- Both strengthened to prevent body lean

**Results** (2000 iterations):
- `feet_air_time`: 0.0128 (improved from V24's 0.0078)
- `upward`: 4.24 (good vertical torso)
- `base_height_exp`: 3.46 (good height maintenance)
- `flat_orientation`: 0.89 (still showing slight body lean issues)
- `manipulation_success`: 9.93%

**Insights**:
- Upward and height rewards working as intended
- But flat_orientation still not strong enough
- Need different approach for orientation stability

---

## [v24] - 2025-11-26

**Status**: ✅ Baseline - "Almost Perfect"

**Description**: Considered the baseline "almost perfect" version. Stable locomotion and manipulation, used as reference for all subsequent improvements.

**Key Parameters**:
- `feet_air_time`: 4.0
- `flat_orientation`: 2.0
- `upward`: 0.75
- `base_height_exp`: 2.0
- `feet_contact_forces_balance`: 1.0

**Results** (2000 iterations):
- `feet_air_time`: 0.0078 (baseline for comparison)
- `flat_orientation`: 1.27 (stable)
- `upward`: 4.09 (good posture)
- `manipulation_success`: ~10-15%
- Mean reward: ~600-650 (stable baseline)

**Why Baseline**:
- All rewards balanced and stable
- No obvious exploits or failure modes
- Good locomotion + manipulation balance
- Used as reference point for incremental improvements

---

## [v20-v23] - 2025-11-26

**Status**: ⚠️ Experimental Iterations

**v21**: Two-phase framework + contact incentivization (15.0 weight)
- First version achieving all three objectives (gait, manipulation, touch)
- Episode success: 22.14%

**v20**: Two-phase decoupled reward framework
- Separated locomotion and manipulation phases
- Partial success (no actual touching)

**v19**: Post-contact velocity penalty
- Failed - killed manipulation capability

**Insights**:
- Two-phase separation was breakthrough
- Contact requires strong incentivization
- Distance gating prevents reward conflicts

---

## [v15-v19] - 2025-11-25

**Status**: ⚠️ Gait vs Manipulation Trade-off

**Key Problem**: 19 versions struggling with locomotion-manipulation trade-off

**v19**: Great gait (7% falls) but failed manipulation (0.18 reach)
**v18**: Medium gait (23% falls), medium manipulation (3.59 reach)
**v17**: Optimal gate distance (0.75m) but unstable (33% falls)
**v16**: Excellent gait (4.5% falls) but failed manipulation (0.49 reach)
**v15**: Medium gait (12% falls), good manipulation (7.64 reach)

**Insights**:
- Cannot solve trade-off with weight tuning alone
- Identified need for phase separation (led to v20 breakthrough)
- Reward coupling is fundamental problem

---

## [v5-v14] - 2025-11-22 to 2025-11-25

**Status**: 📚 Learning Phase

**v7**: Human-like approach design (sideways walking fix)
**v6**: Gait quality improvements (upward reward 1.0)
**v5**: Full task design (5-10m navigation + manipulation)

**Key Developments**:
- Added manipulation to navigation-only training
- Discovered sideways walking problem (arm extended during nav)
- Introduced upward reward for vertical torso
- Improved gait quality with stronger tracking weights

**Insights**:
- Manipulation rewards must be gated by distance
- Robot will exploit any available reward signal
- Separate navigation and manipulation reward phases needed

---

## [v0-v4] - 2025-11-20 to 2025-11-21

**Status**: 🔧 Foundation & Configuration Fixes

**v4**: FIXED - Isaac Lab Official G1_MINIMAL_CFG
- ✅ Switched from robot_lab URDF to Isaac Lab official config
- ✅ Fixed joint name mismatches (deviation penalties now active)
- ✅ Fixed episode termination timer carryover bug
- ✅ Disabled manipulation terminations for navigation-only training
- Ready for production training

**v3**: Play mode issues (robot falls from standstill)
- Over-relaxed penalties caused instability
- Robot configuration mismatch (URDF vs reward joint names)

**v2**: Reward hacking (continued from V1)
- Robot optimized wrong behaviors for high rewards

**v1**: Initial version - reward hacking
- Robot fell during play despite good training metrics
- 0% navigation completion

**v0**: Base configuration

**Critical Fixes**:
1. **Robot Configuration Consistency**: All components must use matching joint names
2. **Episode State Management**: Custom timers must reset between episodes
3. **Phase-Specific Terminations**: Disable manipulation terms during nav-only training
4. **Observation Space**: Must include `velocity_commands` for policy to see targets

**Insights**:
- Configuration consistency is critical for humanoid control
- Trust official configurations when both Isaac Lab and robot_lab agree
- Mobility through curriculum, not by reducing stability penalties
- Episode state management bugs cause mysterious immediate terminations

---

## Key Lessons Learned

### 1. Configuration Integrity
- Robot model (USD/URDF) must match reward function joint names
- Test with small batches first to catch mismatches early
- Verify joint deviation penalties are active from iteration 0

### 2. Parameter Tuning Philosophy
- Gradual incremental changes (2x not 5x)
- Binary search for optimal values (V31→V32→V33)
- Monitor for reward inflation and exploitation
- User feedback critical for tuning philosophy

### 3. Reward Design Principles
- Phase separation essential for conflicting objectives
- Distance-based gating prevents reward interference
- Contact requires strong incentivization (15.0 weight)
- Single parameter changes affect entire reward balance

### 4. Exploit Prevention
- Monitor for unnatural gaits (single-foot hopping)
- Balance rewards must enforce desired behavior patterns
- Strong incentives can cause unexpected optimizations

### 5. Humanoid-Specific Requirements
- Higher CoM → more sensitive to instability
- Action smoothness is CRITICAL (action_rate_l2: -0.005)
- Joint deviation penalties are safety nets (never reduce)
- Vertical velocity must be allowed (lin_vel_z disabled)

---

## Version Status Summary

| Version | Status | Key Feature | Main Issue |
|---------|--------|-------------|------------|
| v35 | ✅ Recommended | Moderate parameter tuning | Testing needed |
| v34 | ❌ Rejected | Aggressive 5x increase | Too aggressive |
| v33 | ⚠️ Has exploit | Binary search approach | Single-foot hopping |
| v32 | ❌ Failed | 50% flat_orientation increase | Gait regression |
| v31 | ⚠️ Partial | 25% feet_air_time increase | Posture collapse |
| v30 | ⚠️ Partial | Stronger upward/height | Flat orientation still low |
| v24 | ✅ Baseline | Almost perfect baseline | Reference point |
| v20-v23 | ⚠️ Experimental | Two-phase framework | Various trade-offs |
| v15-v19 | ⚠️ Trade-off | Gait vs manipulation | Cannot solve with weights |
| v5-v14 | 📚 Learning | Early improvements | Learning phase |
| v0-v4 | 🔧 Foundation | Configuration fixes | Setup issues |

---

## Recommended Usage

**For New Training**:
- Use **v35** for moderate approach to preventing hopping
- Use **v24** as stable baseline reference
- Monitor `feet_air_time` and `feet_contact_forces_balance` metrics

**For Research**:
- **v20-v21**: Two-phase framework examples
- **v31-v33**: Parameter tuning case study
- **v0-v4**: Configuration debugging examples

**For Understanding Evolution**:
- Read version configs in order to see design evolution
- Each version documents detailed ULTRATHINK analysis in comments
- COMMANDS.md provides quick reference for all versions
