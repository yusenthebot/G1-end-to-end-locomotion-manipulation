# Video Recording Guide for G1 Demo

Due to Isaac Sim viewport recording API limitations, use the following methods to record demonstration videos:

## Method 1: Screen Recording Software (Recommended)

### Windows Built-in Tool - Xbox Game Bar

1. **Launch Demo**:
```powershell
cd D:\projects\IsaacLab

.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
    --use_last_checkpoint `
    --simple_mode `
    --play_length 60
```

2. **Start Recording**:
   - Press `Win + G` to open Xbox Game Bar
   - Click the record button (or press `Win + Alt + R`)
   - Video automatically saves to: `C:\Users\Administrator\Videos\Captures`

3. **Stop Recording**:
   - Demo will automatically stop after 60 seconds
   - Or press `Win + Alt + R` to manually stop recording

### Advantages:
- Reliable, won't fail
- High quality recording
- Automatically saves to specified directory
- Can record entire window including UI

## Method 2: OBS Studio (Professional Recording)

1. **Download and Install**: https://obsproject.com/

2. **Configure OBS**:
   - Add "Window Capture" source
   - Select Isaac Sim window
   - Set output path to `D:\Recordings`

3. **Start Recording**:
   - Click "Start Recording" in OBS
   - Run play_demo.py
   - Stop recording after demo ends

### Advantages:
- Professional-grade control
- Customizable resolution and bitrate
- Supports overlays and post-processing

## Method 3: NVIDIA ShadowPlay (If you have NVIDIA GPU)

1. **Enable**:
   - Open GeForce Experience
   - Alt + Z to open overlay
   - Enable Instant Replay

2. **Record**:
   - Alt + F9 to start/stop manual recording
   - Or Alt + F10 to save last 5 minutes

3. **Save Location**:
   - Default: `C:\Users\Administrator\Videos`
   - Can be customized in settings

## Demo Command Reference

### Simple Mode (Static Target)
```powershell
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
    --use_last_checkpoint `
    --simple_mode `
    --play_length 60 `
    --simple_target_distance 3.0 `
    --camera_distance 2.5 `
    --camera_height 1.5
```

### Dynamic Tracking Mode (Moving Target)
```powershell
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
    --use_last_checkpoint `
    --target_pattern figure8 `
    --target_speed 0.4 `
    --play_length 90 `
    --camera_distance 3.0 `
    --camera_height 2.0 `
    --camera_angle 45
```

### Quick Test (30 seconds)
```powershell
.\isaaclab.bat -p C:\Users\Administrator\Desktop\RLP\manipulation\scripts\play_demo.py `
    --task Manipulation-Isaac-NavManip-Unitree-G1-v35 `
    --use_last_checkpoint `
    --simple_mode `
    --play_length 30
```

## Presentation Tips

### Best Camera Settings:
- **Close-up**: `--camera_distance 2.0 --camera_height 1.2 --camera_angle 30`
- **Panoramic view**: `--camera_distance 4.0 --camera_height 2.5 --camera_angle 45`
- **Top-down view**: `--camera_distance 3.0 --camera_height 3.5 --camera_angle 60`

### Target Movement Patterns:
- **circular**: Circular motion, demonstrates continuous tracking
- **figure8**: Figure-8 motion, demonstrates complex path tracking
- **linear**: Linear back-and-forth, demonstrates simple tracking

### Recording Checklist:
1. ✅ Close unnecessary windows and notifications
2. ✅ Set appropriate window size (recommended 1920x1080)
3. ✅ Ensure lighting and scene are clearly visible
4. ✅ Test with 30-second run to ensure satisfactory results
5. ✅ Record full demonstration
6. ✅ Check saved video file

## Troubleshooting

### Issue: Demo doesn't stop automatically
- **Cause**: play_length parameter not working
- **Solution**: Manually press ESC to stop, or use screen recorder to stop manually

### Issue: Poor video quality
- **Solution**:
  - Increase recording resolution
  - Use OBS with higher bitrate settings
  - Ensure viewport window is large enough

### Issue: Recording stutters
- **Solution**:
  - Reduce recording framerate to 30fps
  - Close unnecessary programs
  - Use SSD for storing recorded files

## Important Notes

⚠️ **Built-in Recording Feature Temporarily Unavailable**
- Isaac Sim viewport API has limitations in current environment
- Recommend using external screen recording software
- play_demo.py's `--enable_recording` parameter may not work
- But `--play_length` auto-stop feature works correctly

✅ **Recommended Workflow**:
1. Use `--play_length` to set demonstration duration
2. Use Xbox Game Bar or OBS to record screen
3. Demo will automatically stop, ensuring complete recording

## Support

For further assistance, see:
- Isaac Sim Documentation: https://docs.omniverse.nvidia.com/isaacsim/
- Isaac Lab GitHub: https://github.com/isaac-sim/IsaacLab
