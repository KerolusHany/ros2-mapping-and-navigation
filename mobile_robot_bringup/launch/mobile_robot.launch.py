from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.conditions import IfCondition
from launch.substitutions import (
    Command,
    LaunchConfiguration,
    PathJoinSubstitution,
    FindExecutable
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    use_gui = LaunchConfiguration('gui')

    declare_gui = DeclareLaunchArgument(
        'gui',
        default_value='false',
        description='Start Gazebo GUI'
    )

    # ---------------- Paths ----------------
    urdf_file = PathJoinSubstitution([
        FindPackageShare('mobile_robot_description'),
        'urdf',
        'mobile_robot.urdf.xacro'
    ])

    world_file = PathJoinSubstitution([
        FindPackageShare('mobile_robot_description'),
        'worlds',
        'co.world'
    ])

    rviz_config = PathJoinSubstitution([
        FindPackageShare('mobile_robot_description'),
        'rviz',
        'nav2_default_view.rviz'
    ])

    # ---------------- Robot Description ----------------
    robot_description = ParameterValue(
        Command([
            FindExecutable(name='xacro'),
            ' ',
            urdf_file
        ]),
        value_type=str
    )

    # ---------------- Core Nodes ----------------
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    gzserver = ExecuteProcess(
        cmd=[
            FindExecutable(name='gzserver'),
            '--verbose',
            '-s', 'libgazebo_ros_init.so',
            '-s', 'libgazebo_ros_factory.so',
            world_file
        ],
        output='screen'
    )

    gzclient = ExecuteProcess(
        cmd=[FindExecutable(name='gzclient')],
        condition=IfCondition(use_gui),
        output='screen'
    )

    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'mobile_robot'
        ],
        output='screen'
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen'
    )

    # ---------------- Phase 2: Path Recorder ----------------
    path_recorder_node = Node(
        package='path_recorder',
        executable='path_recorder',
        name='path_recorder',
        output='screen',
        parameters=[{'use_sim_time': True}]
    )

    # ---------------- Turtlesim ----------------
    turtlesim_node = Node(
        package='turtlesim',
        executable='turtlesim_node',
        name='turtlesim',
        output='screen'
    )

    # ---------------- Phase 3: Turtlesim Replay ----------------
    turtlesim_replay_node = Node(
        package='turtlesim_replay',
        executable='turtlesim_replay',
        name='turtlesim_replay',
        output='screen'
    )

    # ---------------- Turtle Bridge ----------------
    turtle_bridge_node = Node(
        package='gazebo_turtle_bridge_pkg',
        executable='turtle_bridge_node',
        name='bridge',
        output='screen',
        parameters=[
            {'linear_scale': 2.0},
            {'angular_scale': 2.0},
            {'enable_bridge': True}
        ]
    )

    # ---------------- Launch Description ----------------
    return LaunchDescription([
        declare_gui,
        robot_state_publisher,
        gzserver,
        spawn_entity,
        rviz,
        path_recorder_node,                 # ✅ Phase 2 starts immediately
        turtlesim_node,
        turtle_bridge_node,
        TimerAction(period=5.0, actions=[gzclient]),
        TimerAction(period=15.0, actions=[turtlesim_replay_node])  # ✅ Phase 3 delayed
    ])
