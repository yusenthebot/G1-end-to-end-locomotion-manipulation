# Unitree G1 Navigation and Manipulation

A reinforcement learning project for training the Unitree G1 humanoid robot to perform navigation and manipulation tasks using Isaac Lab 2.3+.

> **Quick Start**: See [QUICK_START.md](QUICK_START.md) for simple commands to play the pre-trained policy or train from scratch.

## Overview

This project trains a Unitree G1 humanoid robot to:
1. **Navigate** to a target location with stable, human-like gait
2. **Extend its arm** to reach toward an object
3. **Touch the target** with its end effector
4. **Stand still** after successful contact

The training uses PPO (Proximal Policy Optimization) with carefully designed reward functions and a two-phase learning framework that decouples locomotion and manipulation objectives.

## Key Features

- ✅ **Two-Phase Decoupled Reward Framework**: Separates locomotion and manipulation to avoid conflicts
- ✅ **Distance-Gated Rewards**: Dynamically enables/disables rewards based on proximity to target
- ✅ **Contact-Based Success**: Requires actual physical touch, not just proximity
- ✅ **Curriculum Learning**: Progressive difficulty increase through configurable parameters
- ✅ **21 Iterative Improvements**: Documented evolution from v0 to v21

## Installation

### Prerequisites

- [Isaac Lab 2.3+](https://github.com/isaac-sim/IsaacLab)
- Python 3.10+
- NVIDIA GPU with CUDA support
- Windows (tested) or Linux

### Setup

1. **Install Isaac Lab** following the [official documentation](https://isaac-sim.github.io/IsaacLab/main/source/setup/installation.html)

2. **Clone this repository**:
   ```bash
   cd <your-workspace>
   git clone <your-repo-url> manipulation
   ```

3. **Install the manipulation package**:
   ```bash
   cd manipulation
   pip install -e .
   ```

4. **Verify installation**:
   ```bash
   cd <IsaacLab-directory>
   ./isaaclab.sh -p <path-to-manipulation>/scripts/train.py --help
   ```

## Quick Start

### Training

**Quick test** (64 environments, 100 iterations, ~5 minutes):
```bash
cd <IsaacLab-directory>
./isaaclab.sh -p <path-to-manipulation>/scripts/train.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v21 \
    --num_envs 64 \
    --max_iterations 100
```

**Full training** (2048 environments, 2000 iterations, ~2-3 hours):
```bash
./isaaclab.sh -p <path-to-manipulation>/scripts/train.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v21 \
    --num_envs 2048 \
    --max_iterations 2000 \
    --headless
```

### Evaluation

**Play trained policy** (loads latest checkpoint):
```bash
./isaaclab.sh -p <path-to-manipulation>/scripts/play.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v21 \
    --num_envs 4 \
    --use_last_checkpoint
```

**Play specific checkpoint**:
```bash
./isaaclab.sh -p <path-to-manipulation>/scripts/play.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v21 \
    --num_envs 4 \
    --checkpoint logs/rsl_rl/g1_nav_manip/<timestamp>/model_1999.pt
```

### Monitoring

**TensorBoard** (view training progress):
```bash
cd <IsaacLab-directory>
tensorboard --logdir logs/rsl_rl/g1_nav_manip
```

Open browser to `http://localhost:6006`

## Environment Versions

### Recommended Version: **v35** ✅

Latest configuration with moderate parameter tuning:
- ✅ Gradual parameter adjustment (2x not 5x increase)
- ✅ Prevents reward inflation
- ✅ Addresses single-foot hopping exploit from v33
- ✅ Based on stable v24 baseline
- ⚠️ Currently testing

**Key Parameters**:
- `feet_contact_forces_balance`: 1.0 → 2.0 (moderate 2x increase)
- `feet_air_time`: 4.0 (stable from v24)
- Total weight change: +1.0 (vs v34's aggressive +4.0)

### Version Evolution Summary

| Version | Key Innovation | Status |
|---------|---------------|--------|
| **v35** | Moderate parameter tuning (2x not 5x) | ✅ **RECOMMENDED** |
| v34 | Aggressive 5x parameter increase | ❌ Rejected (too aggressive) |
| v33 | Binary search approach (2.5 weight) | ⚠️ Has single-foot hopping exploit |
| v24 | Stable baseline ("almost perfect") | ✅ Reference baseline |
| v20-v23 | Two-phase framework experiments | ⚠️ Various trade-offs |
| v15-v19 | Gait vs manipulation optimization | ⚠️ Trade-off problems |
| v5-v14 | Early feature development | 📚 Learning phase |
| v0-v4 | Foundation and configuration fixes | 🔧 Setup phase |

See [CHANGELOG.md](CHANGELOG.md) for complete version history and [COMMANDS.md](COMMANDS.md) for training commands.

## Project Structure

```
manipulation/
├── manipulation/                   # Main package
│   ├── config/
│   │   └── g1/
│   │       ├── __init__.py        # Environment registration
│   │       ├── agents/            # PPO configuration
│   │       │   └── rsl_rl_ppo_cfg.py
│   │       ├── flat_navmanip_env_cfg_v*.py  # Env configs (v0-v21)
│   │       └── rough_env_cfg.py   # Rough terrain (future)
│   ├── mdp/                        # MDP components
│   │   ├── commands.py            # Navigation target generation
│   │   ├── observations.py        # Observation functions
│   │   ├── rewards.py             # Reward functions
│   │   └── terminations.py        # Termination conditions
│   ├── assets/                     # Robot assets
│   │   └── robots/
│   │       └── unitree_g1/        # Robot configuration
│   └── nav_manip_env_cfg.py       # Base environment
├── scripts/
│   ├── train.py                   # Training script
│   └── play.py                    # Evaluation script
├── README.md                       # This file
├── COMMANDS.md                     # Command reference
├── setup.py                        # Package installation
└── .gitignore                      # Git ignore rules
```

## Configuration

### Key Parameters

**Environment** (`flat_navmanip_env_cfg_v21.py`):
- `num_envs`: Number of parallel environments (default: 2048)
- `episode_length_s`: Maximum episode duration (default: 50s)
- `decimation`: Control frequency reduction (default: 10)

**Rewards** (key weights):
| Reward | Weight | Purpose |
|--------|--------|---------|
| `reach_target_pos` | 12.0 | Exponential reward for EE approaching target |
| `contact_success` | 15.0 | Bonus for actual physical contact (NEW in v21) |
| `base_heading` | 6.0 | Reward for facing target |
| `feet_air_time` | 0.5 | Gated reward for proper gait (disabled near target) |
| `base_stability` | 1.0 | Gentle stability during manipulation |
| `upward` | 1.5 | Maintain upright posture |

**Curriculum**:
- `target_radius_range`: Distance range for target spawning (5.0-10.0m)
- `gate_distance`: Distance threshold for manipulation activation (0.75m)
- `position_tolerance`: Navigation completion threshold (0.3m)

## Reward Design Philosophy

### Two-Phase Framework (v20+)

The key innovation that solved the 19-version trade-off problem:

**Phase 1: Navigation** (distance > 0.5m)
- **Active**: Locomotion rewards (velocity tracking, gait, heading)
- **Inactive**: Manipulation rewards (gated by distance)
- **Goal**: Walk to target with stable, human-like gait

**Phase 2: Manipulation** (distance < 0.5m)
- **Active**: Manipulation rewards (reaching, contact, stability)
- **Inactive**: Stepping rewards (feet_air_time gated off)
- **Goal**: Extend arm and touch target while standing still

### Key Design Principles

1. **Distance-Based Gating**: Rewards activate/deactivate based on proximity to prevent conflicts
2. **Contact Prioritization**: Touching (reward: ~27.0) >> Approaching (reward: ~8.0)
3. **Decoupled Objectives**: Separates locomotion from manipulation to avoid reward interference
4. **Soft Transitions**: Uses exponential functions for smooth reward gradients

## Training Tips

### Quick Testing
- Use `--num_envs 64` and `--max_iterations 100` for rapid iteration (~5 min)
- Test new configurations without `--headless` to visualize behavior
- Check TensorBoard after 100 iterations for early signs of issues

### Production Training
- Use `--num_envs 2048+` for sample efficiency
- Always use `--headless` for faster training (no rendering overhead)
- Monitor TensorBoard regularly to catch issues early
- Training typically converges around 1500-2000 iterations

### Debugging
Monitor these key metrics:
- `illegal_contact`: Should be <20% (lower is better)
- `reach_target_pos`: Should be >2.0 (higher means closer approach)
- `contact_success`: Should be >1.0 for v21 (actual touching)
- `manipulation_success`: Should be >20% (episode success rate)
- `distance_to_nav_target`: Average distance to target (lower is better)

## Results

### V21 Performance (2000 iterations)

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| `reach_target_pos` | 2.09 | >2.0 | ✅ |
| `manipulation_success` | 22.14% | >20% | ✅ |
| `illegal_contact` | 16.41% | <20% | ✅ |
| `contact_success` | 1.23 | >1.0 | ✅ |
| `base_heading` | 4.64 | >4.0 | ✅ |
| `upward` | 4.81 | >4.5 | ✅ |

### Comparison with Previous Versions

| Version | Gait Quality | Manipulation | Touch | Overall |
|---------|--------------|--------------|-------|---------|
| v21 | ✅ Good (16% falls) | ✅ Works (2.09) | ✅ Yes (1.23) | ✅✅✅ |
| v20 | ✅ Good | ✅ Works (2.09) | ❌ No (0.0) | ✅✅❌ |
| v19 | ✅ Great (7% falls) | ❌ Failed (0.18) | ❌ No | ✅❌❌ |
| v18 | ⚠️ Medium (23% falls) | ⚠️ Medium (3.59) | ❌ No | ⚠️⚠️❌ |
| v16 | ✅ Excellent (4.5% falls) | ❌ Failed (0.49) | ❌ No | ✅❌❌ |
| v15 | ⚠️ Medium (12% falls) | ✅ Works (7.64) | ❌ No | ⚠️✅❌ |

**v21 is the first version to achieve all three objectives simultaneously!**

## Known Issues & Limitations

1. **Base-to-target distance remains large** (~2.5m): This is expected behavior. The robot's EE reaches the EE target while the base is still far. Navigation completion is based on EE success, not base position convergence.

2. **Occasional stepping near target**: The feet_air_time gating may not fully suppress stepping in all scenarios. Future work could implement stricter velocity constraints.

3. **Episode length variability**: Some episodes terminate quickly (manipulation_success), others reach timeout. This is expected during learning and reflects the exploration-exploitation trade-off.

4. **Sim-to-real gap**: This project is simulation-only. Real-world deployment would require domain randomization, system identification, and careful tuning.

## Development History

This project evolved through 21 versions over multiple iterations:

### Major Milestones

- **v0-v4**: Early experiments, fixed configuration issues
- **v5-v12**: Navigation learning, gait optimization
- **v13-v15**: Added manipulation, fixed upper body posture
- **v16-v19**: Gait vs manipulation trade-off problem identified
- **v20**: Framework redesign with two-phase decoupling (breakthrough!)
- **v21**: Contact incentivization + gated stepping (current best)

### Key Insights

1. **Reward coupling is a fundamental problem**: Cannot be solved by weight tuning alone
2. **Phase separation is essential**: Locomotion and manipulation need sequential optimization
3. **Contact requires strong incentive**: 3x weight increase needed to overcome "easy path" exploit
4. **Distance gating is powerful**: Cleanly separates conflicting objectives

See version-specific config files for detailed technical analysis and ULTRATHINK reasoning.

## Future Work

- [ ] Rough terrain navigation
- [ ] Dynamic object tracking
- [ ] Bimanual manipulation
- [ ] Obstacle avoidance
- [ ] Vision-based target detection
- [ ] Sim-to-real transfer experiments

## Citation

If you use this work in your research, please cite:

```bibtex
@misc{g1_navmanip_2025,
  title={Unitree G1 Navigation and Manipulation with Isaac Lab},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/manipulation}
}
```

## License

Apache-2.0 License. See [LICENSE](LICENSE) for details.

## Acknowledgments

- [Isaac Lab](https://github.com/isaac-sim/IsaacLab) for the simulation framework
- [Unitree Robotics](https://www.unitree.com/) for the G1 humanoid robot
- [RSL-RL](https://github.com/leggedrobotics/rsl_rl) for the PPO implementation

## Contact

For questions or issues, please open a GitHub issue.
