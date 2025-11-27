# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Unitree G1 navigation and manipulation environment registration."""

import gymnasium as gym

from . import agents

##
# Register Gym environments.
##

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v0",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg:UnitreeG1NavManipFlatEnvCfg",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v2",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v2:UnitreeG1NavManipFlatEnvCfg_V2",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v3",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v3:UnitreeG1NavManipFlatEnvCfg_V3",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v4",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v4:UnitreeG1NavManipFlatEnvCfg_V4",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v5",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v5:UnitreeG1NavManipFlatEnvCfg_V5",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v6",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v6:UnitreeG1NavManipFlatEnvCfg_V6",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v7",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v7:UnitreeG1NavManipFlatEnvCfg_V7",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v8",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v8:UnitreeG1NavManipFlatEnvCfg_V8",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v9",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v9:UnitreeG1NavManipFlatEnvCfg_V9",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v10",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v10:UnitreeG1NavManipFlatEnvCfg_V10",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v11",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v11:UnitreeG1NavManipFlatEnvCfg_V11",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v12",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v12:UnitreeG1NavManipFlatEnvCfg_V12",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v13",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v13:UnitreeG1NavManipFlatEnvCfg_V13",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v14",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v14:UnitreeG1NavManipFlatEnvCfg_V14",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v15",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v15:UnitreeG1NavManipFlatEnvCfg_V15",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v16",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v16:UnitreeG1NavManipFlatEnvCfg_V16",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v17",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v17:UnitreeG1NavManipFlatEnvCfg_V17",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v18",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v18:UnitreeG1NavManipFlatEnvCfg_V18",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v19",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v19:UnitreeG1NavManipFlatEnvCfg_V19",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v20",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v20:UnitreeG1NavManipFlatEnvCfg_V20",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v21",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v21:UnitreeG1NavManipFlatEnvCfg_V21",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v22",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v22:UnitreeG1NavManipFlatEnvCfg_V22",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v23",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v23:UnitreeG1NavManipFlatEnvCfg_V23",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v24",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v24:UnitreeG1NavManipFlatEnvCfg_V24",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v25",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v25:UnitreeG1NavManipFlatEnvCfg_V25",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v26",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v26:UnitreeG1NavManipFlatEnvCfg_V26",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v27",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v27:UnitreeG1NavManipFlatEnvCfg_V27",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v28",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v28:UnitreeG1NavManipFlatEnvCfg_V28",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v29",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v29:UnitreeG1NavManipFlatEnvCfg_V29",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v30",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v30:UnitreeG1NavManipFlatEnvCfg_V30",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v31",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v31:UnitreeG1NavManipFlatEnvCfg_V31",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v32",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v32:UnitreeG1NavManipFlatEnvCfg_V32",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v33",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v33:UnitreeG1NavManipFlatEnvCfg_V33",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v34",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v34:UnitreeG1NavManipFlatEnvCfg_V34",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)

gym.register(
    id="Manipulation-Isaac-NavManip-Unitree-G1-v35",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": "manipulation.config.g1.flat_navmanip_env_cfg_v35:UnitreeG1NavManipFlatEnvCfg_V35",
        "rsl_rl_cfg_entry_point": "manipulation.config.g1.agents.rsl_rl_ppo_cfg:G1NavManipPPORunnerCfg",
    },
)
