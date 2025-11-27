# Quick Start Guide

Get started with Unitree G1 Navigation and Manipulation in 2 simple steps.

## Prerequisites

- Isaac Lab 2.3+ installed ([Installation Guide](https://isaac-sim.github.io/IsaacLab/main/source/setup/installation.html))
- This repository cloned to your workspace

## 1. Play Pre-trained Policy

Run the pre-trained policy to see the robot in action:

```bash
cd <IsaacLab-directory>

# Windows
.\isaaclab.bat -p <path-to-manipulation>\scripts\play.py ^
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 ^
    --num_envs 4 ^
    --checkpoint <path-to-manipulation>\policy\model_1999\model_1999.pt

# Linux
./isaaclab.sh -p <path-to-manipulation>/scripts/play.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 \
    --num_envs 4 \
    --checkpoint <path-to-manipulation>/policy/model_1999/model_1999.pt
```

**What you'll see**:
- 4 parallel G1 robots
- Each robot navigates to a target location
- Demonstrates stable bipedal locomotion

## 2. Train Your Own Policy

Train a new policy from scratch:

```bash
cd <IsaacLab-directory>

# Windows
.\isaaclab.bat -p <path-to-manipulation>\scripts\train.py ^
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 ^
    --num_envs 2048 ^
    --max_iterations 2000 ^
    --headless

# Linux
./isaaclab.sh -p <path-to-manipulation>/scripts/train.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 \
    --num_envs 2048 \
    --max_iterations 2000 \
    --headless
```

**Training time**: ~2-3 hours on GPU

**Checkpoints saved to**: `logs/rsl_rl/g1_nav_manip/<timestamp>/`

## 3. Demo Mode (Optional)

Run a presentation-ready demo with moving target:

```bash
cd <IsaacLab-directory>

# Windows
.\isaaclab.bat -p <path-to-manipulation>\scripts\play_demo.py ^
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 ^
    --checkpoint <path-to-manipulation>\policy\model_1999\model_1999.pt ^
    --simple_mode ^
    --play_length 60

# Linux
./isaaclab.sh -p <path-to-manipulation>/scripts/play_demo.py \
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 \
    --checkpoint <path-to-manipulation>/policy/model_1999/model_1999.pt \
    --simple_mode \
    --play_length 60
```

**Demo features**:
- Auto-stops after 60 seconds
- Closer camera angle
- Static or moving target options

See [VIDEO_RECORDING_GUIDE.md](VIDEO_RECORDING_GUIDE.md) for recording instructions.

---

## Next Steps

- **Explore versions**: See [CHANGELOG.md](CHANGELOG.md) for all version history
- **Customize training**: See [COMMANDS.md](COMMANDS.md) for advanced options
- **Understand design**: See [README.md](README.md) for detailed documentation

## Common Issues

**Issue**: `ModuleNotFoundError: No module named 'manipulation'`
```bash
cd <path-to-manipulation>
pip install -e .
```

**Issue**: Policy file not found
- Make sure to use absolute path or correct relative path to `policy/model_1999/model_1999.pt`
- Check that the file exists: `ls policy/model_1999/model_1999.pt` (Linux) or `dir policy\model_1999\model_1999.pt` (Windows)

**Issue**: GPU out of memory
- Reduce `--num_envs` (try 1024 or 512)
- Use `--headless` flag for training

## Support

For questions or issues, see:
- [README.md](README.md) - Full documentation
- [Isaac Lab GitHub](https://github.com/isaac-sim/IsaacLab) - Isaac Lab issues
- Project GitHub Issues - This project's issues
