# Commands Reference

V5: 目前表现最好,稳定可走，可伸手，但是侧身
V6: 相比V5无明显提升
V7: 步态提升，无法面对object，斜着走，但是不伸手，无manipulation
V8：会面对object了，会伸手了，但是不够彻底
V9: 会伸手，但是一开始就伸手了
V10: 好一些了，但是依然小碎步，不面对object走，动作有点抽象
V13:会面对object，会快走到再伸手，但是上半身后仰，还需要调整
V14: 上半身还是后仰，其他都不错
V15: 基本完成。步态还需要优化，目前还是有小碎步，到终点不停下，有稍微提早抬手
V16: 步态提升，但是伸手效果下降
V17: 步态退化，但是会伸手触摸object
V18: 步态提升，但是身体还是有些后仰，触摸objective之后不停止
V19: [失败] 步态修复(7.22%碰撞)，但是manipulation完全失效(reach: 0.18)，velocity penalty太强
V20: [部分成功] 双阶段解耦框架。步态和伸手都解决(reach: 2.09, success: 22.14%)，但不会真正触摸(contact: 0.0)，还会原地踏步
V21: [测试中] 激励真正触摸：contact_success weight 5.0→15.0, 收紧success阈值到0.08m, feet_air_time距离gate停止踏步。但只能训练到2000次
V22: 基本成功，只是在接近objective的时候身体姿态有一些后仰
V23: 姿态和手部已经完成，但是步态是小碎步
V24: [几乎成功]最好的一版本，正面面对objective，类人的姿态，可以触摸objective，稍微有点小碎步
V25: 尝试调整成人类步态，参数过于激进，下半身抽象
V31: 在V24的基础上调整了步态，还需要提升
V35: good


All commands for training, testing, and evaluation.

## Training Commands

### Quick Training (Development)
```powershell
# Use the quick start script
cd C:\Users\Administrator\Desktop\RLP\manipulation
.\run_flat_train.ps1
```

### Small-Scale Training (Testing)
```powershell
cd D:\projects\IsaacLab

# 64 environments, 100 iterations (for quick testing)
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 64 --max_iterations 100

# 64 environments, 1000 iterations (verify curriculum works)
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 64 --max_iterations 1000 --headless
```

### Full-Scale Training (Production)
```powershell
cd D:\projects\IsaacLab

# 4096 environments, 5000 iterations (full training)
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py `
      --task Manipulation-Isaac-NavManip-Unitree-G1-v2 `
      --num_envs 1024 `
      --max_iterations 5000 `
      --headless

.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py `
    --task Manipulation-Isaac-NavManip-Unitree-G1-v22 `
    --num_envs 2048 `
    --max_iterations 2000 `
    --headless

# Resume from latest checkpoint
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py `
      --task Manipulation-Isaac-NavManip-Unitree-G1-v15 `
      --num_envs 2048 `
      --max_iterations 8000 `
      --resume `
      --headless

# Resume from checkpoint
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4096 --max_iterations 8000 --headless --resume
```

### Training with Custom Seed
```powershell
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4096 --max_iterations 5000 --seed 42 --headless
```

## Evaluation Commands

### Play Latest Checkpoint
```powershell
cd D:\projects\IsaacLab

# 4 environments (smooth visualization)
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4 --use-last-checkpoint

# 16 environments (more robots)
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play.py `
    --task Manipulation-Isaac-NavManip-Unitree-G1-v0 `
    --num_envs 16 `
    --use_last_checkpoint

#point straight to the newest pt
cd D:\projects\IsaacLab
     .\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play.py `
         --task Manipulation-Isaac-NavManip-Unitree-G1-v24 `
         --num_envs 4 `
         --checkpoint "logs\rsl_rl\g1_nav_manip\2025-11-24_17-24-34_v24_best\model_1999.pt"

cd D:\projects\IsaacLab
     .\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play.py `
         --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
         --num_envs 4 `
         --checkpoint "logs\rsl_rl\g1_nav_manip\2025-11-25_13-42-26_v35_good\model_1999.pt"
```
cd D:\projects\IsaacLab
     .\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play.py `
         --task Manipulation-Isaac-NavManip-Unitree-G1-v12 `
         --num_envs 4 `
         --use_last_checkpoint


### Play demo
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
      --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
      --use_last_checkpoint

 #### For presentation (circular motion, optimal camera):
  .\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
      --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
      --use_last_checkpoint `
      --target_pattern circular `
      --target_speed 1.2 `
      --target_radius 5.0 `
      --camera_distance 8.0 `
      --camera_height 3 `
      --camera_angle 30

#### Dramatic figure-8 pattern (target follows Lissajous curve pattern) (from far)
  .\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
      --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
      --use_last_checkpoint `
      --target_pattern figure8 `
      --target_speed 1.2 `
      --camera_distance 8 `
      --camera_height 3 `
      --video_fps 60 `
      --enable_recording `
      --video_path "D:\Recordings" `
      --video_length 60 `
      --play_length 60 `
      --camera_angle 30

#### Recarding params
  .\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
      --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
      --use_last_checkpoint `
      --simple_mode `
      --enable_recording `
      --video_path "D:\Recordings" `
      --video_fps 60 `
      --video_length 30

### Play Specific Checkpoint
```powershell
cd D:\projects\IsaacLab

.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4 --checkpoint logs/rsl_rl/g1_nav_manip/2025-11-20_23-44-56/model_999.pt
```

## Monitoring Commands

### TensorBoard
```powershell
cd D:\projects\IsaacLab

# View training progress
tensorboard --logdir logs/rsl_rl/g1_nav_manip
```

### Check Latest Training Results
```powershell
# List all training runs
ls D:\projects\IsaacLab\logs\rsl_rl\g1_nav_manip

# View latest checkpoint
ls D:\projects\IsaacLab\logs\rsl_rl\g1_nav_manip\<latest_run>
```

## Useful Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--task` | Environment name | Required | `Manipulation-Isaac-NavManip-Unitree-G1-v0` |
| `--num_envs` | Number of parallel environments | 4096 | `64`, `4096` |
| `--max_iterations` | Training iterations | 5000 | `1000`, `5000` |
| `--headless` | Run without GUI (faster) | False | Add flag for headless |
| `--seed` | Random seed | Random | `42` |
| `--resume` | Resume from checkpoint | False | Add flag to resume |
| `--checkpoint` | Specific checkpoint path | None | `logs/.../model_999.pt` |
| `--use-last-checkpoint` | Auto-load latest checkpoint | False | Add flag for play |

## Training Time Estimates

| Configuration | Estimated Time |
|---------------|----------------|
| 64 envs × 100 iters | ~3 minutes |
| 64 envs × 1000 iters | ~30 minutes |
| 4096 envs × 5000 iters | ~10-15 hours (RTX 4090) |
| 4096 envs × 5000 iters | ~15-20 hours (RTX 3090) |

## Common Workflows

### Development Workflow
```powershell
# 1. Quick test (3 minutes)
.\isaaclab.bat -p ...\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 64 --max_iterations 100

# 2. Verify curriculum (30 minutes)
.\isaaclab.bat -p ...\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 64 --max_iterations 1000 --headless

# 3. Test policy
.\isaaclab.bat -p ...\play.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4 --use-last-checkpoint
```

### Production Training
```powershell
# 1. Start full training (overnight)
.\isaaclab.bat -p ...\train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4096 --max_iterations 5000 --headless

# 2. Monitor with TensorBoard (in another terminal)
tensorboard --logdir logs/rsl_rl/g1_nav_manip

# 3. Evaluate result
.\isaaclab.bat -p ...\play.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 16 --use-last-checkpoint
```

## Notes

- Always use `--headless` for long training runs (much faster)
- Use fewer environments (64) for development/testing
- Use more environments (4096) for final training
- Checkpoints are saved every 100 iterations
- Latest training run is in `logs/rsl_rl/g1_nav_manip/<timestamp>`

