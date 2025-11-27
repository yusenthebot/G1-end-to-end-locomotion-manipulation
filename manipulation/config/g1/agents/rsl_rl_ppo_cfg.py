# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""RSL-RL PPO configuration for G1 navigation and manipulation."""

from isaaclab.utils import configclass

import sys
sys.path.append("C:/Users/Administrator/Desktop/RLP/robot_lab/source/robot_lab")
from isaaclab_rl.rsl_rl import RslRlOnPolicyRunnerCfg, RslRlPpoActorCriticCfg, RslRlPpoAlgorithmCfg


@configclass
class G1NavManipPPORunnerCfg(RslRlOnPolicyRunnerCfg):
    """Configuration for PPO runner for G1 navigation and manipulation."""

    num_steps_per_env = 24
    max_iterations = 5000
    save_interval = 100
    experiment_name = "g1_nav_manip"

    # Policy network
    policy = RslRlPpoActorCriticCfg(
        init_noise_std=1.0,
        actor_obs_normalization=False,
        critic_obs_normalization=False,
        actor_hidden_dims=[512, 256, 128],
        critic_hidden_dims=[512, 256, 128],
        activation="elu",
    )

    # PPO algorithm
    algorithm = RslRlPpoAlgorithmCfg(
        value_loss_coef=1.0,
        use_clipped_value_loss=True,
        clip_param=0.2,
        entropy_coef=0.008,
        num_learning_epochs=5,
        num_mini_batches=4,
        learning_rate=1.0e-3,
        schedule="adaptive",
        gamma=0.99,
        lam=0.95,
        desired_kl=0.01,
        max_grad_norm=1.0,
    )
