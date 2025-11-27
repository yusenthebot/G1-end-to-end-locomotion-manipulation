# Copyright (c) 2024-2025
# SPDX-License-Identifier: Apache-2.0

"""Configuration for navigation and manipulation environment."""

from dataclasses import MISSING
import math

import isaaclab.sim as sim_utils
from isaaclab.assets import ArticulationCfg, AssetBaseCfg
from isaaclab.envs import ManagerBasedRLEnvCfg
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sensors import ContactSensorCfg, RayCasterCfg, patterns
from isaaclab.terrains import TerrainImporterCfg
from isaaclab.utils import configclass
from isaaclab.utils.assets import ISAAC_NUCLEUS_DIR, ISAACLAB_NUCLEUS_DIR
from isaaclab.utils.noise import AdditiveUniformNoiseCfg as Unoise

# Import MDP components
from isaaclab.envs import mdp
import manipulation.mdp as manip_mdp

# Import terrain config
from isaaclab.terrains.config.rough import ROUGH_TERRAINS_CFG


##
# Scene definition
##


@configclass
class NavManipSceneCfg(InteractiveSceneCfg):
    """Configuration for the navigation and manipulation scene."""

    # Ground terrain
    terrain = TerrainImporterCfg(
        prim_path="/World/ground",
        terrain_type="plane",
        terrain_generator=None,
        max_init_terrain_level=0,
        collision_group=-1,
        physics_material=sim_utils.RigidBodyMaterialCfg(
            friction_combine_mode="multiply",
            restitution_combine_mode="multiply",
            static_friction=1.0,
            dynamic_friction=1.0,
            restitution=0.0,
        ),
        visual_material=sim_utils.MdlFileCfg(
            mdl_path=f"{ISAACLAB_NUCLEUS_DIR}/Materials/TilesMarbleSpiderWhiteBrickBondHoned/TilesMarbleSpiderWhiteBrickBondHoned.mdl",
            project_uvw=True,
            texture_scale=(0.25, 0.25),
        ),
        debug_vis=False,
    )

    # Robot (to be replaced by specific robot config)
    robot: ArticulationCfg = MISSING

    # Sensors
    height_scanner = RayCasterCfg(
        prim_path="{ENV_REGEX_NS}/Robot/base",
        offset=RayCasterCfg.OffsetCfg(pos=(0.0, 0.0, 20.0)),
        ray_alignment="yaw",
        pattern_cfg=patterns.GridPatternCfg(resolution=0.1, size=[1.6, 1.0]),
        debug_vis=False,
        mesh_prim_paths=["/World/ground"],
    )

    contact_forces = ContactSensorCfg(
        prim_path="{ENV_REGEX_NS}/Robot/.*",
        history_length=3,
        track_air_time=True
    )

    # Lights
    sky_light = AssetBaseCfg(
        prim_path="/World/skyLight",
        spawn=sim_utils.DomeLightCfg(
            intensity=750.0,
            texture_file=f"{ISAAC_NUCLEUS_DIR}/Materials/Textures/Skies/PolyHaven/kloofendal_43d_clear_puresky_4k.hdr",
        ),
    )


##
# MDP settings
##


@configclass
class CommandsCfg:
    """Command specifications for navigation and manipulation."""

    nav_target = manip_mdp.NavigationTargetCommandCfg(
        asset_name="robot",
        resampling_time_range=(20.0, 20.0),
        target_radius_range=(5.0, 10.0),
        target_height_range=(0.8, 1.3),
        arm_reach_offset=0.45,
        kp_linear=1.0,
        kp_angular=2.0,
        max_linear_vel=0.8,
        max_angular_vel=1.0,
        position_tolerance=0.15,
        heading_tolerance=0.175,
        slowdown_distance=0.5,
        debug_vis=True,
    )


@configclass
class ActionsCfg:
    """Action specifications for the MDP."""

    joint_pos = mdp.JointPositionActionCfg(
        asset_name="robot",
        joint_names=[".*"],
        scale=0.5,
        use_default_offset=True,
        clip=None,
        preserve_order=True
    )


@configclass
class ObservationsCfg:
    """Observation specifications for the MDP."""

    @configclass
    class PolicyCfg(ObsGroup):
        """Observations for policy group."""

        # Target information
        target_ee_pos_b = ObsTerm(
            func=manip_mdp.target_ee_position_in_base_frame,
            clip=(-5.0, 5.0),
            scale=1.0,
        )
        target_ee_quat_b = ObsTerm(
            func=manip_mdp.target_ee_orientation_in_base_frame,
            clip=(-1.0, 1.0),
            scale=1.0,
        )
        distance_to_target = ObsTerm(
            func=manip_mdp.distance_to_ee_target,
            params={"ee_body_name": "right_rubber_hand"},
            clip=(0.0, 5.0),
            scale=1.0,
        )

        # End effector state
        ee_pos_b = ObsTerm(
            func=manip_mdp.ee_position_in_base_frame,
            params={"ee_body_name": "right_rubber_hand"},
            clip=(-5.0, 5.0),
            scale=1.0,
        )
        ee_quat_b = ObsTerm(
            func=manip_mdp.ee_orientation_in_base_frame,
            params={"ee_body_name": "right_rubber_hand"},
            clip=(-1.0, 1.0),
            scale=1.0,
        )
        ee_lin_vel = ObsTerm(
            func=manip_mdp.ee_linear_velocity,
            params={"ee_body_name": "right_rubber_hand"},
            noise=Unoise(n_min=-0.1, n_max=0.1),
            clip=(-10.0, 10.0),
            scale=1.0,
        )

        # Navigation state
        is_nav_complete = ObsTerm(
            func=manip_mdp.is_navigation_complete,
            clip=(0.0, 1.0),
            scale=1.0,
        )

        # Robot proprioception
        base_lin_vel = ObsTerm(
            func=mdp.base_lin_vel,
            noise=Unoise(n_min=-0.1, n_max=0.1),
            clip=(-10.0, 10.0),
            scale=2.0,
        )
        base_ang_vel = ObsTerm(
            func=mdp.base_ang_vel,
            noise=Unoise(n_min=-0.2, n_max=0.2),
            clip=(-10.0, 10.0),
            scale=0.25,
        )
        projected_gravity = ObsTerm(
            func=mdp.projected_gravity,
            noise=Unoise(n_min=-0.05, n_max=0.05),
            clip=(-1.0, 1.0),
            scale=1.0,
        )
        joint_pos = ObsTerm(
            func=mdp.joint_pos_rel,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*", preserve_order=True)},
            noise=Unoise(n_min=-0.01, n_max=0.01),
            clip=(-10.0, 10.0),
            scale=1.0,
        )
        joint_vel = ObsTerm(
            func=mdp.joint_vel_rel,
            params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*", preserve_order=True)},
            noise=Unoise(n_min=-1.5, n_max=1.5),
            clip=(-10.0, 10.0),
            scale=0.05,
        )
        actions = ObsTerm(
            func=mdp.last_action,
            clip=(-10.0, 10.0),
            scale=1.0,
        )

        # CRITICAL FIX: Add velocity commands observation
        # Without this, policy doesn't know what velocity to track!
        velocity_commands = ObsTerm(
            func=mdp.generated_commands,
            params={"command_name": "nav_target"},  # Must match command name!
            clip=(-10.0, 10.0),
            scale=1.0,
        )

        def __post_init__(self):
            self.enable_corruption = True
            self.concatenate_terms = True

    # Observation groups
    policy: PolicyCfg = PolicyCfg()


@configclass
class EventCfg:
    """Configuration for randomization events."""

    # Startup events
    randomize_com_positions = EventTerm(
        func=mdp.randomize_rigid_body_com,
        mode="startup",
        params={
            "asset_cfg": SceneEntityCfg("robot", body_names=".*"),
            "com_range": {"x": (-0.05, 0.05), "y": (-0.05, 0.05), "z": (-0.05, 0.05)},
        },
    )

    # Reset events - removed randomize_actuator_gains as it doesn't exist in IsaacLab

    randomize_reset_joints = EventTerm(
        func=mdp.reset_joints_by_scale,
        mode="reset",
        params={
            "position_range": (0.9, 1.1),
            "velocity_range": (0.0, 0.0),
        },
    )

    randomize_reset_base = EventTerm(
        func=mdp.reset_root_state_uniform,
        mode="reset",
        params={
            "pose_range": {"x": (-0.5, 0.5), "y": (-0.5, 0.5), "yaw": (-3.14, 3.14)},
            "velocity_range": {
                "x": (0.0, 0.0),
                "y": (0.0, 0.0),
                "z": (0.0, 0.0),
                "roll": (0.0, 0.0),
                "pitch": (0.0, 0.0),
                "yaw": (0.0, 0.0),
            },
        },
    )


@configclass
class RewardsCfg:
    """Reward terms for the MDP."""

    # Manipulation rewards (primary objectives)
    reach_target_pos = RewTerm(
        func=manip_mdp.reach_target_position_exp,
        weight=5.0,
        params={"std": 0.1, "ee_body_name": "right_rubber_hand"},
    )
    reach_target_ori = RewTerm(
        func=manip_mdp.reach_target_orientation_exp,
        weight=2.0,
        params={"std": 0.2, "ee_body_name": "right_rubber_hand"},
    )
    contact_success = RewTerm(
        func=manip_mdp.contact_success_bonus,
        weight=10.0,
        params={
            "distance_threshold": 0.05,
            "force_threshold": 0.5,
            "ee_body_name": "right_rubber_hand",
        },
    )

    # Navigation reward
    nav_vel_tracking = RewTerm(
        func=manip_mdp.navigation_velocity_tracking_exp,
        weight=3.0,
        params={"std": 0.5},
    )

    # Stability rewards
    base_stability = RewTerm(
        func=manip_mdp.base_stability_exp,
        weight=1.0,
        params={"std": 0.2},
    )
    flat_orientation = RewTerm(
        func=mdp.flat_orientation_l2,
        weight=-0.5,
    )

    # Penalties
    is_terminated = RewTerm(
        func=mdp.is_terminated,
        weight=-200.0,
    )
    joint_torques_l2 = RewTerm(
        func=manip_mdp.arm_joint_torque_penalty,
        weight=-1e-6,
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*_shoulder_.*|.*_elbow_.*|.*_wrist_.*")},
    )
    joint_acc_l2 = RewTerm(
        func=manip_mdp.arm_joint_acceleration_penalty,
        weight=-1e-7,
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*_shoulder_.*|.*_elbow_.*|.*_wrist_.*")},
    )
    action_rate_l2 = RewTerm(
        func=mdp.action_rate_l2,
        weight=-0.01,
    )
    ee_vel_penalty_near_target = RewTerm(
        func=manip_mdp.ee_velocity_penalty_near_target,
        weight=-0.5,
        params={"distance_threshold": 0.1, "ee_body_name": "right_rubber_hand"},
    )
    arm_joint_limits = RewTerm(
        func=manip_mdp.arm_joint_limits_penalty,
        weight=-1.0,
        params={
            "margin": 0.1,
            "asset_cfg": SceneEntityCfg("robot", joint_names=".*_shoulder_.*|.*_elbow_.*|.*_wrist_.*")
        },
    )


@configclass
class TerminationsCfg:
    """Termination terms for the MDP."""

    # Time out
    time_out = DoneTerm(func=mdp.time_out, time_out=True)

    # Base contact (falling)
    illegal_contact = DoneTerm(
        func=mdp.illegal_contact,
        params={
            "sensor_cfg": SceneEntityCfg("contact_forces", body_names="torso_link"),
            "threshold": 1.0
        },
    )

    # Success
    manipulation_success = DoneTerm(
        func=manip_mdp.manipulation_success,
        params={
            "distance_threshold": 0.05,
            "hold_time": 1.0,
            "ee_body_name": "right_rubber_hand",
        },
    )

    # Timeout during manipulation
    manipulation_timeout = DoneTerm(
        func=manip_mdp.manipulation_timeout,
        params={"timeout": 15.0},
    )

    # Out of reach
    target_out_of_reach = DoneTerm(
        func=manip_mdp.target_out_of_reach,
        params={
            "max_distance": 1.2,
            "ee_body_name": "right_rubber_hand",
        },
    )


##
# Environment configuration
##


@configclass
class NavManipEnvCfg(ManagerBasedRLEnvCfg):
    """Configuration for the navigation and manipulation environment."""

    # Scene settings
    scene: NavManipSceneCfg = NavManipSceneCfg(num_envs=4096, env_spacing=2.5)

    # Basic settings
    observations: ObservationsCfg = ObservationsCfg()
    actions: ActionsCfg = ActionsCfg()
    commands: CommandsCfg = CommandsCfg()

    # MDP settings
    rewards: RewardsCfg = RewardsCfg()
    terminations: TerminationsCfg = TerminationsCfg()
    events: EventCfg = EventCfg()

    def __post_init__(self):
        """Post initialization."""
        # General settings
        self.decimation = 4
        self.episode_length_s = 60.0

        # Simulation settings
        self.sim.dt = 0.005
        self.sim.render_interval = self.decimation
        self.sim.physics_material = self.scene.terrain.physics_material
        self.sim.physx.gpu_max_rigid_patch_count = 20 * 2**15  # 655,360 patches (for up to ~5000 envs)

        # Update sensor periods
        if self.scene.height_scanner is not None:
            self.scene.height_scanner.update_period = self.decimation * self.sim.dt
        if self.scene.contact_forces is not None:
            self.scene.contact_forces.update_period = self.sim.dt
