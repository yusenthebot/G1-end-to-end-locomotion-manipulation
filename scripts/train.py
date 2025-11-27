#!/usr/bin/env python
# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Script to train navigation and manipulation policy with RSL-RL."""

"""
Usage:
    python scripts/train.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --num_envs 4096 --headless
"""

import argparse
import sys

# Add robot_lab to path
sys.path.append("C:/Users/Administrator/Desktop/RLP/robot_lab/source/robot_lab")

from isaaclab.app import AppLauncher

# Add argparse arguments
parser = argparse.ArgumentParser(description="Train navigation and manipulation policy with RSL-RL.")
parser.add_argument("--video", action="store_true", default=False, help="Record videos during training.")
parser.add_argument("--video_length", type=int, default=200, help="Length of the recorded video (in steps).")
parser.add_argument("--video_interval", type=int, default=2000, help="Interval between video recordings (in steps).")
parser.add_argument("--num_envs", type=int, default=None, help="Number of environments to simulate.")
parser.add_argument("--task", type=str, default=None, help="Name of the task.")
parser.add_argument("--seed", type=int, default=None, help="Seed used for the environment")
parser.add_argument("--max_iterations", type=int, default=None, help="RL Policy training iterations.")

# Manually add RSL-RL arguments (to avoid importing isaaclab_rl before AppLauncher)
parser.add_argument("--logger", type=str, default="tensorboard", help="Logger to use (tensorboard, wandb, neptune).")
parser.add_argument("--log_root_dir", type=str, default=None, help="Root directory for logs.")
parser.add_argument("--run_name", type=str, default=None, help="Name of the run.")
parser.add_argument("--resume", action="store_true", default=False, help="Resume training from checkpoint.")
parser.add_argument("--load_run", type=str, default=None, help="Path to checkpoint directory to load.")
parser.add_argument("--checkpoint", type=str, default=None, help="Path to model checkpoint file.")

# Append AppLauncher cli args
AppLauncher.add_app_launcher_args(parser)
args_cli = parser.parse_args()

# Launch omniverse app
app_launcher = AppLauncher(args_cli)
simulation_app = app_launcher.app

"""Rest everything follows."""

import gymnasium as gym
import os
import torch
from datetime import datetime

# NOW we can import isaaclab_rl and rsl_rl (after AppLauncher)
from rsl_rl.runners import OnPolicyRunner
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper

# Import extensions to set up environment tasks
import manipulation  # noqa: F401


def main():
    """Train with RSL-RL agent."""
    # Parse configuration
    env_cfg_entry_point = gym.spec(args_cli.task).kwargs["env_cfg_entry_point"]
    rsl_rl_cfg_entry_point = gym.spec(args_cli.task).kwargs["rsl_rl_cfg_entry_point"]

    # Load configurations
    if isinstance(env_cfg_entry_point, str):
        # Use eval to get the class from string
        parts = env_cfg_entry_point.split(":")
        module_path = parts[0]
        class_name = parts[1]

        # Import module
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

    # Override configurations with CLI arguments
    if args_cli.num_envs is not None:
        env_cfg.scene.num_envs = args_cli.num_envs
    if args_cli.seed is not None:
        agent_cfg.seed = args_cli.seed

    # Set device
    agent_cfg.device = args_cli.device if hasattr(args_cli, 'device') and args_cli.device else ("cuda:0" if torch.cuda.is_available() else "cpu")

    # Max iterations
    if args_cli.max_iterations is not None:
        agent_cfg.max_iterations = args_cli.max_iterations

    # Logger
    if args_cli.logger:
        agent_cfg.logger = args_cli.logger

    # Specify directory for logging experiments
    log_root_path = os.path.join("logs", "rsl_rl", agent_cfg.experiment_name)
    log_root_path = os.path.abspath(log_root_path)
    print(f"[INFO] Logging experiment in directory: {log_root_path}")

    # Specify directory for logging runs: {time-stamp}_{run_name}
    log_dir = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if agent_cfg.run_name:
        log_dir += f"_{agent_cfg.run_name}"
    log_dir = os.path.join(log_root_path, log_dir)

    # Override with CLI argument if provided
    if args_cli.log_root_dir:
        log_dir = args_cli.log_root_dir

    # Create environment
    print(f"[INFO] Creating environment: {args_cli.task}")
    env = gym.make(args_cli.task, cfg=env_cfg)

    # Wrap environment for rsl-rl
    print(f"[INFO] Wrapping environment for RSL-RL...")
    env = RslRlVecEnvWrapper(env)

    # Create runner from rsl-rl
    print(f"[INFO] Creating RSL-RL runner...")
    runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)

    # Load checkpoint if resuming
    if args_cli.resume and args_cli.load_run:
        print(f"[INFO] Resuming from checkpoint: {args_cli.load_run}")
        runner.load(args_cli.load_run)
    elif args_cli.checkpoint:
        print(f"[INFO] Loading checkpoint: {args_cli.checkpoint}")
        runner.load(args_cli.checkpoint)

    # Write git state to logs
    runner.add_git_repo_to_log(__file__)

    # Run training
    print(f"[INFO] Starting training for {agent_cfg.max_iterations} iterations...")
    runner.learn(num_learning_iterations=agent_cfg.max_iterations, init_at_random_ep_len=True)

    print("[INFO] Training complete!")

    # Close the simulator
    env.close()


if __name__ == "__main__":
    # Run the main function
    main()
    # Close sim app
    simulation_app.close()
