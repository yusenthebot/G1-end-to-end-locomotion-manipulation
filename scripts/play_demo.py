#!/usr/bin/env python
# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Script to play a demonstration with moving target for presentation video recording.

This script is designed for creating presentation videos with:
- Single robot (clean, focused view)
- Moving target (demonstrates dynamic tracking capability)
- Optimized camera positioning (closer view for better presentation)
- Video recording with customizable save path
- Simple mode (single static target in front)

Usage:
    # Basic demo with moving target
    python scripts/play_demo.py --task Manipulation-Isaac-NavManip-Unitree-G1-v24 --use_last_checkpoint

    # Simple mode: static target in front (basic walk-and-touch demo)
    python scripts/play_demo.py --task Manipulation-Isaac-NavManip-Unitree-G1-v24 --use_last_checkpoint --simple_mode

    # With video recording
    python scripts/play_demo.py --task Manipulation-Isaac-NavManip-Unitree-G1-v24 --use_last_checkpoint --enable_recording
"""

import argparse
import math
import sys
import os
from datetime import datetime
from pathlib import Path

# Add robot_lab to path
sys.path.append("C:/Users/Administrator/Desktop/RLP/robot_lab/source/robot_lab")

from isaaclab.app import AppLauncher

# Add argparse arguments
parser = argparse.ArgumentParser(description="Play demonstration with moving target for presentation.")
parser.add_argument("--task", type=str, default=None, required=True, help="Name of the task.")
parser.add_argument("--checkpoint", type=str, default=None, help="Path to model checkpoint.")
parser.add_argument("--use_last_checkpoint", action="store_true", help="Use the last saved model.")
parser.add_argument("--seed", type=int, default=None, help="Seed used for the environment")

# Demo mode configuration
parser.add_argument("--simple_mode", action="store_true",
                    help="Simple mode: single static target in front (basic walk-and-touch demo).")
parser.add_argument("--enable_moving_target", action="store_true", default=True,
                    help="Enable moving target (default: True, disabled in simple_mode).")

# Moving target configuration
parser.add_argument("--target_speed", type=float, default=0.3, help="Target movement speed (m/s).")
parser.add_argument("--target_pattern", type=str, default="circular",
                    choices=["circular", "linear", "figure8"],
                    help="Target movement pattern.")
parser.add_argument("--target_radius", type=float, default=1.5,
                    help="Radius for circular motion (meters).")

# Simple mode target configuration
parser.add_argument("--simple_target_distance", type=float, default=3.0,
                    help="Distance of target in front of robot in simple mode (meters).")
parser.add_argument("--simple_target_height", type=float, default=1.0,
                    help="Height of target in simple mode (meters).")

# Camera configuration
parser.add_argument("--camera_distance", type=float, default=2.5,
                    help="Camera distance from robot (meters).")
parser.add_argument("--camera_height", type=float, default=1.5,
                    help="Camera height above robot (meters).")
parser.add_argument("--camera_angle", type=float, default=45.0,
                    help="Camera viewing angle (degrees from behind robot).")

# Video recording configuration
parser.add_argument("--enable_recording", action="store_true",
                    help="Enable video recording.")
parser.add_argument("--video_path", type=str, default=r"C:\Users\Administrator\Videos\Captures",
                    help="Directory to save recorded videos.")
parser.add_argument("--video_fps", type=int, default=30,
                    help="Video recording frame rate (fps).")
parser.add_argument("--video_length", type=int, default=0,
                    help="Maximum video length in seconds (0 = unlimited).")

# Play duration configuration
parser.add_argument("--play_length", type=int, default=0,
                    help="Total play duration in seconds (0 = unlimited, run until manually stopped).")

# Append AppLauncher cli args
AppLauncher.add_app_launcher_args(parser)
args_cli = parser.parse_args()

# Handle simple mode: disable moving target
if args_cli.simple_mode:
    args_cli.enable_moving_target = False
    print(f"[INFO] Simple mode enabled: static target in front, no movement")

# Force single environment for clean demo
args_cli.num_envs = 1

# Launch omniverse app (never headless for demo)
if hasattr(args_cli, 'headless'):
    args_cli.headless = False

app_launcher = AppLauncher(args_cli)
simulation_app = app_launcher.app

"""Rest everything follows."""

import gymnasium as gym
import numpy as np
import os
import torch
import cv2

# Import Isaac Lab utilities
from isaaclab.utils.math import quat_from_euler_xyz

# Import RSL-RL components
from rsl_rl.runners import OnPolicyRunner
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper

# Import extensions to set up environment tasks
import manipulation  # noqa: F401


class MovingTargetController:
    """Controller for moving target in various patterns."""

    def __init__(self, pattern: str, speed: float, radius: float, device: str):
        self.pattern = pattern
        self.speed = speed
        self.radius = radius
        self.device = device
        self.time = 0.0
        self.center = None  # Will be initialized when first target is set

    def update(self, env, dt: float):
        """Update target position based on pattern."""
        self.time += dt

        # Get command manager
        cmd_manager = env.unwrapped.command_manager
        nav_target = cmd_manager.get_term("nav_target")

        # Initialize center on first call
        if self.center is None:
            self.center = nav_target.ee_target_world[0, :3].clone()
            print(f"[INFO] Target movement initialized at center: {self.center.cpu().numpy()}")
            print(f"[INFO] Pattern: {self.pattern}, Speed: {self.speed} m/s, Radius: {self.radius} m")

        # Calculate new position based on pattern
        if self.pattern == "circular":
            # Circular motion in XY plane
            angle = self.speed * self.time / self.radius
            new_x = self.center[0] + self.radius * torch.cos(torch.tensor(angle, device=self.device))
            new_y = self.center[1] + self.radius * torch.sin(torch.tensor(angle, device=self.device))
            new_z = self.center[2]  # Keep height constant

        elif self.pattern == "linear":
            # Linear back-and-forth motion
            distance = self.speed * self.time
            direction = 1.0 if (int(distance / (2 * self.radius)) % 2 == 0) else -1.0
            offset = (distance % (2 * self.radius)) * direction
            new_x = self.center[0] + offset
            new_y = self.center[1]
            new_z = self.center[2]

        elif self.pattern == "figure8":
            # Figure-8 pattern (Lissajous curve)
            angle = self.speed * self.time / self.radius
            new_x = self.center[0] + self.radius * torch.sin(torch.tensor(angle, device=self.device))
            new_y = self.center[1] + self.radius * torch.sin(torch.tensor(2 * angle, device=self.device)) / 2
            new_z = self.center[2]

        else:
            # Default: stationary
            return

        # Update target position
        nav_target.ee_target_world[0, 0] = new_x
        nav_target.ee_target_world[0, 1] = new_y
        nav_target.ee_target_world[0, 2] = new_z

        # Update base target to match (for navigation commands)
        nav_target._compute_base_targets(torch.tensor([0], device=self.device))


class CameraController:
    """Controller for presentation-optimized camera positioning."""

    def __init__(self, distance: float, height: float, angle_deg: float):
        self.distance = distance
        self.height = height
        self.angle_rad = math.radians(angle_deg)
        self.smooth_positions = []
        self.smooth_window = 30  # Smaller window for more responsive camera

    def update(self, env):
        """Update camera position to follow robot."""
        robot = env.unwrapped.scene["robot"]
        robot_pos = robot.data.root_pos_w[0]
        robot_quat = robot.data.root_quat_w[0]

        # Get robot's forward direction
        from isaaclab.utils.math import quat_rotate_inverse
        forward_world = torch.tensor([1.0, 0.0, 0.0], device=robot_pos.device)
        forward_robot = quat_rotate_inverse(robot_quat.unsqueeze(0), forward_world.unsqueeze(0)).squeeze(0)

        # Camera offset: behind and to the side at specified angle
        camera_offset_x = -self.distance * math.cos(self.angle_rad)
        camera_offset_y = -self.distance * math.sin(self.angle_rad)
        camera_offset = torch.tensor(
            [camera_offset_x, camera_offset_y, self.height],
            device=robot_pos.device
        )

        # Transform offset to world coordinates
        from isaaclab.utils.math import quat_rotate
        camera_offset_world = quat_rotate(robot_quat.unsqueeze(0), camera_offset.unsqueeze(0)).squeeze(0)
        camera_pos = robot_pos + camera_offset_world

        # Smooth camera movement
        self.smooth_positions.append(camera_pos)
        if len(self.smooth_positions) > self.smooth_window:
            self.smooth_positions.pop(0)
        smooth_camera_pos = torch.mean(torch.stack(self.smooth_positions), dim=0)

        # Calculate lookat point (slightly in front of robot, elevated to see manipulation)
        lookat_offset = torch.tensor([0.5, 0.0, 0.8], device=robot_pos.device)
        lookat_offset_world = quat_rotate(robot_quat.unsqueeze(0), lookat_offset.unsqueeze(0)).squeeze(0)
        lookat_pos = robot_pos + lookat_offset_world

        # Update viewport camera
        env.unwrapped.viewport_camera_controller.set_view_env_index(env_index=0)
        env.unwrapped.viewport_camera_controller.update_view_location(
            eye=smooth_camera_pos.cpu().numpy(),
            lookat=lookat_pos.cpu().numpy()
        )


class SimpleTargetController:
    """Controller for simple mode: single static target in front of robot."""

    def __init__(self, distance: float, height: float, device: str):
        self.distance = distance
        self.height = height
        self.device = device
        self.initialized = False

    def initialize(self, env):
        """Initialize target position directly in front of robot (called once)."""
        if self.initialized:
            return

        # Get robot initial position and orientation
        robot = env.unwrapped.scene["robot"]
        robot_pos = robot.data.root_pos_w[0]
        robot_quat = robot.data.root_quat_w[0]

        # Calculate target position: straight ahead at specified distance
        from isaaclab.utils.math import quat_rotate
        forward_offset = torch.tensor([self.distance, 0.0, 0.0], device=self.device)
        forward_offset_world = quat_rotate(robot_quat.unsqueeze(0), forward_offset.unsqueeze(0)).squeeze(0)
        target_pos = robot_pos + forward_offset_world
        target_pos[2] = self.height  # Set absolute height

        # Set target in command manager
        cmd_manager = env.unwrapped.command_manager
        nav_target = cmd_manager.get_term("nav_target")

        # Update target position
        nav_target.ee_target_world[0, 0] = target_pos[0]
        nav_target.ee_target_world[0, 1] = target_pos[1]
        nav_target.ee_target_world[0, 2] = target_pos[2]

        # Keep default orientation (facing robot)
        # nav_target.ee_target_world[0, 3:] is already set

        # Update base target
        nav_target._compute_base_targets(torch.tensor([0], device=self.device))

        self.initialized = True
        print(f"[INFO] Simple mode: target set at {target_pos.cpu().numpy()}")
        print(f"[INFO] Distance: {self.distance}m, Height: {self.height}m")


class VideoRecorder:
    """Video recorder for capturing simulation frames."""

    def __init__(self, save_path: str, fps: int = 30, max_length: int = 0):
        self.save_path = Path(save_path)
        self.fps = fps
        self.max_length = max_length
        self.max_frames = max_length * fps if max_length > 0 else float('inf')

        # Create save directory
        self.save_path.mkdir(parents=True, exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.video_filename = self.save_path / f"g1_demo_{timestamp}.mp4"

        # Video writer (will be initialized on first frame)
        self.writer = None
        self.frame_count = 0
        self.recording = True

        print(f"[INFO] Video recording enabled")
        print(f"[INFO] Save path: {self.video_filename}")
        print(f"[INFO] FPS: {self.fps}, Max length: {self.max_length}s ({self.max_frames} frames)")

    def record_frame(self, simulation_app):
        """Capture and record current frame from viewport."""
        if not self.recording:
            return

        if self.frame_count >= self.max_frames:
            self.stop()
            return

        try:
            # Method 1: Try using omni.kit.capture
            try:
                import omni.kit.capture.viewport as capture

                # Capture to temporary file
                temp_file = self.save_path / f"temp_frame_{self.frame_count:06d}.png"

                # Synchronous capture
                capture.capture_next_frame_to_file(str(temp_file))

                # Wait a tiny bit for file to be written
                import time
                time.sleep(0.01)

                # Read the captured image
                if temp_file.exists():
                    frame = cv2.imread(str(temp_file))

                    if frame is not None:
                        height, width = frame.shape[:2]

                        # Initialize writer on first frame
                        if self.writer is None:
                            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                            self.writer = cv2.VideoWriter(
                                str(self.video_filename),
                                fourcc,
                                self.fps,
                                (width, height)
                            )
                            print(f"[INFO] Video writer initialized: {width}x{height} @ {self.fps}fps")

                        # Write frame
                        self.writer.write(frame)
                        self.frame_count += 1

                        # Clean up temp file
                        temp_file.unlink()

                        # Progress update every 5 seconds
                        if self.frame_count % (self.fps * 5) == 0:
                            elapsed = self.frame_count / self.fps
                            print(f"[INFO] Recording: {elapsed:.1f}s ({self.frame_count} frames)")

                        return

            except Exception as e1:
                # Try Method 2: Direct viewport buffer access
                try:
                    import omni.kit.viewport.utility as vp_utils

                    viewport = vp_utils.get_active_viewport()
                    if viewport:
                        # Get viewport texture
                        viewport_texture = viewport.get_texture()
                        if viewport_texture:
                            # Read pixels
                            import warp as wp
                            from omni.kit.viewport.utility import get_viewport_texture_data

                            data = get_viewport_texture_data(viewport)
                            if data and len(data) > 0:
                                width, height = viewport.get_texture_resolution()

                                # Convert to numpy array
                                frame = np.frombuffer(data, dtype=np.uint8)
                                expected_size = width * height * 4

                                if len(frame) >= expected_size:
                                    frame = frame[:expected_size].reshape((height, width, 4))
                                    frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
                                    frame = cv2.flip(frame, 0)

                                    # Initialize writer on first frame
                                    if self.writer is None:
                                        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                                        self.writer = cv2.VideoWriter(
                                            str(self.video_filename),
                                            fourcc,
                                            self.fps,
                                            (width, height)
                                        )
                                        print(f"[INFO] Video writer initialized: {width}x{height} @ {self.fps}fps")

                                    self.writer.write(frame)
                                    self.frame_count += 1

                                    # Progress update
                                    if self.frame_count % (self.fps * 5) == 0:
                                        elapsed = self.frame_count / self.fps
                                        print(f"[INFO] Recording: {elapsed:.1f}s ({self.frame_count} frames)")

                                    return

                except Exception as e2:
                    pass

        except Exception as e:
            # Only print errors after first 30 frames (give time for viewport to initialize)
            if self.frame_count > 30:
                print(f"[WARNING] Failed to capture frame {self.frame_count}: {e}")

    def stop(self):
        """Stop recording and save video."""
        if not self.recording:
            return

        self.recording = False

        if self.writer is not None:
            self.writer.release()
            total_time = self.frame_count / self.fps
            print(f"\n[INFO] Video recording stopped")
            print(f"[INFO] Total frames: {self.frame_count}, Duration: {total_time:.1f}s")
            print(f"[INFO] Saved to: {self.video_filename}")
        else:
            print(f"[WARNING] No frames recorded")

    def __del__(self):
        """Ensure video is saved on cleanup."""
        if self.recording and self.writer is not None:
            self.stop()


def main():
    """Play demonstration with moving target and optimized camera."""

    # Parse configuration
    env_cfg_entry_point = gym.spec(args_cli.task).kwargs["env_cfg_entry_point"]
    rsl_rl_cfg_entry_point = gym.spec(args_cli.task).kwargs["rsl_rl_cfg_entry_point"]

    # Load configurations
    if isinstance(env_cfg_entry_point, str):
        parts = env_cfg_entry_point.split(":")
        module_path = parts[0]
        class_name = parts[1]

        import importlib
        module = importlib.import_module(module_path)
        env_cfg_class = getattr(module, class_name)
        env_cfg = env_cfg_class()
    else:
        env_cfg = env_cfg_entry_point()

    if isinstance(rsl_rl_cfg_entry_point, str):
        parts = rsl_rl_cfg_entry_point.split(":")
        module_path = parts[0]
        class_name = parts[1]

        import importlib
        module = importlib.import_module(module_path)
        agent_cfg_class = getattr(module, class_name)
        agent_cfg = agent_cfg_class()
    else:
        agent_cfg = rsl_rl_cfg_entry_point()

    # Override configurations for demo
    env_cfg.scene.num_envs = 1  # Single robot for clean demo
    if args_cli.seed is not None:
        agent_cfg.seed = args_cli.seed

    # Enable visualization
    if hasattr(env_cfg.commands, 'nav_target'):
        env_cfg.commands.nav_target.debug_vis = True

    # Set device
    agent_cfg.device = args_cli.device if hasattr(args_cli, 'device') and args_cli.device else (
        "cuda:0" if torch.cuda.is_available() else "cpu"
    )

    # Create environment
    print(f"\n{'='*80}")
    print(f"DEMO MODE - PRESENTATION VIDEO RECORDING")
    print(f"{'='*80}")
    print(f"[INFO] Task: {args_cli.task}")
    print(f"[INFO] Single robot mode (num_envs=1)")

    if args_cli.simple_mode:
        print(f"[INFO] Mode: SIMPLE (static target in front)")
        print(f"[INFO] Target: {args_cli.simple_target_distance}m ahead, {args_cli.simple_target_height}m height")
    else:
        print(f"[INFO] Mode: DYNAMIC TRACKING (moving target)")
        print(f"[INFO] Moving target: {args_cli.target_pattern} pattern at {args_cli.target_speed} m/s")

    print(f"[INFO] Camera: {args_cli.camera_distance}m away, {args_cli.camera_height}m height, {args_cli.camera_angle}° angle")

    if args_cli.enable_recording:
        print(f"[INFO] Video recording: ENABLED")
        print(f"[INFO] Save path: {args_cli.video_path}")
    else:
        print(f"[INFO] Video recording: DISABLED")

    print(f"{'='*80}\n")

    env = gym.make(args_cli.task, cfg=env_cfg)

    # Wrap environment for rsl-rl
    print(f"[INFO] Wrapping environment for RSL-RL...")
    env = RslRlVecEnvWrapper(env)

    # Create runner from rsl-rl
    print(f"[INFO] Creating RSL-RL runner...")
    runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)

    # Load checkpoint
    if args_cli.checkpoint is not None:
        checkpoint_path = args_cli.checkpoint
    elif args_cli.use_last_checkpoint:
        # Find last checkpoint in the experiment directory
        log_root = os.path.join("logs", "rsl_rl", agent_cfg.experiment_name)
        if os.path.exists(log_root):
            runs = [d for d in os.listdir(log_root) if os.path.isdir(os.path.join(log_root, d))]
            if runs:
                latest_run = sorted(runs)[-1]
                checkpoint_dir = os.path.join(log_root, latest_run)
                model_files = [f for f in os.listdir(checkpoint_dir) if f.startswith("model_") and f.endswith(".pt")]
                if model_files:
                    latest_model = sorted(model_files)[-1]
                    checkpoint_path = os.path.join(checkpoint_dir, latest_model)
                    print(f"[INFO] Using latest checkpoint: {checkpoint_path}")
                else:
                    raise FileNotFoundError(f"No model checkpoints found in {checkpoint_dir}")
            else:
                raise FileNotFoundError(f"No run directories found in {log_root}")
        else:
            raise FileNotFoundError(f"Log directory not found: {log_root}")
    else:
        raise ValueError("Please specify --checkpoint or use --use_last_checkpoint")

    print(f"[INFO] Loading model checkpoint from: {checkpoint_path}")
    runner.load(checkpoint_path)

    # Get inference policy
    policy = runner.get_inference_policy(device=env.unwrapped.device)

    # Initialize controllers based on mode
    if args_cli.simple_mode:
        # Simple mode: static target in front
        target_controller = SimpleTargetController(
            distance=args_cli.simple_target_distance,
            height=args_cli.simple_target_height,
            device=env.unwrapped.device
        )
    elif args_cli.enable_moving_target:
        # Dynamic mode: moving target
        target_controller = MovingTargetController(
            pattern=args_cli.target_pattern,
            speed=args_cli.target_speed,
            radius=args_cli.target_radius,
            device=env.unwrapped.device
        )
    else:
        target_controller = None  # No target movement

    camera_controller = CameraController(
        distance=args_cli.camera_distance,
        height=args_cli.camera_height,
        angle_deg=args_cli.camera_angle
    )

    # Initialize video recorder if enabled
    video_recorder = None
    if args_cli.enable_recording:
        video_recorder = VideoRecorder(
            save_path=args_cli.video_path,
            fps=args_cli.video_fps,
            max_length=args_cli.video_length
        )

    print(f"\n[INFO] Starting demonstration...")
    if args_cli.play_length > 0:
        print(f"[INFO] Will automatically stop after {args_cli.play_length} seconds")
    else:
        print(f"[INFO] Press ESC or close window to stop")
    print()

    # Run inference
    obs = env.get_observations()
    dt = env.unwrapped.step_dt

    # Track play duration using real wall-clock time
    import time
    start_time = time.time()
    play_max_time = args_cli.play_length if args_cli.play_length > 0 else float('inf')
    last_progress_print = 0

    # Flag for simple mode initialization (do once after first reset)
    simple_mode_initialized = False

    try:
        with torch.inference_mode():
            while simulation_app.is_running():
                # Check elapsed wall-clock time
                elapsed_time = time.time() - start_time

                # Stop if we've reached play_length
                if elapsed_time >= play_max_time:
                    print(f"\n[INFO] Reached play_length limit ({play_max_time}s), stopping...")
                    break

                # Initialize simple mode target (once, after environment is ready)
                if args_cli.simple_mode and not simple_mode_initialized:
                    target_controller.initialize(env)
                    simple_mode_initialized = True

                # Update target position (if moving target enabled)
                if target_controller and not args_cli.simple_mode:
                    target_controller.update(env, dt)

                # Update camera position
                camera_controller.update(env)

                # Record frame if video recording enabled
                if video_recorder:
                    video_recorder.record_frame(simulation_app)

                # Get actions from policy
                actions = policy(obs)

                # Step environment
                obs, _, _, _ = env.step(actions)

                # Progress update for long plays (every 10 seconds)
                if args_cli.play_length > 0 and elapsed_time - last_progress_print >= 10:
                    remaining = play_max_time - elapsed_time
                    print(f"[INFO] Play progress: {elapsed_time:.1f}s / {play_max_time:.1f}s (remaining: {remaining:.1f}s)")
                    last_progress_print = elapsed_time

    except KeyboardInterrupt:
        print(f"\n[INFO] Interrupted by user")
    finally:
        # Calculate final elapsed time
        final_elapsed = time.time() - start_time

        # Stop video recording if enabled
        if video_recorder:
            print(f"[INFO] Stopping video recording...")
            video_recorder.stop()

        # Close the simulator
        env.close()

        if final_elapsed >= play_max_time:
            print(f"\n[INFO] Demonstration completed after {final_elapsed:.1f} seconds (reached play_length limit)")
        else:
            print(f"\n[INFO] Demonstration ended after {final_elapsed:.1f} seconds")


if __name__ == "__main__":
    # Run the main function
    main()
    # Close sim app
    simulation_app.close()
