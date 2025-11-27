#!/usr/bin/env python
# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Script to play a checkpoint of a trained policy."""

"""
Usage:
    python scripts/play.py --task Manipulation-Isaac-NavManip-Unitree-G1-v0 --use_last_checkpoint --num_envs 16
"""

import argparse
import sys

# Add robot_lab to path
sys.path.append("C:/Users/Administrator/Desktop/RLP/robot_lab/source/robot_lab")

from isaaclab.app import AppLauncher

# Add argparse arguments
parser = argparse.ArgumentParser(description="Play a checkpoint of a trained policy.")
# Note: --cpu, --device, --headless, etc. are added automatically by AppLauncher.add_app_launcher_args()
parser.add_argument("--num_envs", type=int, default=None, help="Number of environments to simulate.")
parser.add_argument("--task", type=str, default=None, help="Name of the task.")
parser.add_argument("--seed", type=int, default=None, help="Seed used for the environment")
parser.add_argument("--checkpoint", type=str, default=None, help="Path to model checkpoint.")
parser.add_argument("--use_last_checkpoint", action="store_true", help="When no checkpoint provided, use the last saved model.")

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

# NOW we can import isaaclab_rl and rsl_rl (after AppLauncher)
from rsl_rl.runners import OnPolicyRunner
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper

# Import extensions to set up environment tasks
import manipulation  # noqa: F401


def main():
    """Play with RSL-RL agent."""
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

    # Override configurations with CLI arguments
    if args_cli.num_envs is not None:
        env_cfg.scene.num_envs = args_cli.num_envs
    if args_cli.seed is not None:
        agent_cfg.seed = args_cli.seed

    # Set device
    agent_cfg.device = args_cli.device if hasattr(args_cli, 'device') and args_cli.device else ("cuda:0" if torch.cuda.is_available() else "cpu")

    # Create environment
    print(f"[INFO] Creating environment: {args_cli.task}")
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
            # Find the latest run directory
            runs = [d for d in os.listdir(log_root) if os.path.isdir(os.path.join(log_root, d))]
            if runs:
                latest_run = sorted(runs)[-1]
                checkpoint_dir = os.path.join(log_root, latest_run)
                # Find model checkpoint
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

    print("[INFO] Starting evaluation...")

    # Run inference
    obs = env.get_observations()
    with torch.inference_mode():
        while simulation_app.is_running():
            # Get actions from policy
            actions = policy(obs)
            # Step environment
            obs, _, _, _ = env.step(actions)

    # Close the simulator
    env.close()


if __name__ == "__main__":
    # Run the main function
    main()
    # Close sim app
    simulation_app.close()
