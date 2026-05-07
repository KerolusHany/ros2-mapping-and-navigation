from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    TimerAction,
    IncludeLaunchDescription
)
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    # =======================
    # Launch Arguments
    # =======================
    use_gui = LaunchConfiguration('gui')
    enable_recording = LaunchConfiguration('record')
    enable_turtlesim = LaunchConfiguration('turtlesim')
    enable_replay = LaunchConfiguration('replay')

    map_file = LaunchConfiguration('map')
    nav2_params = LaunchConfiguration('nav2_params')

    declare_args = [
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('record', default_value='true'),
        DeclareLaunchArgument('turtlesim', default_value='true'),
        DeclareLaunchArgument('replay', default_value='true'),
        DeclareLaunchArgument(
            'map',
            default_value='/home/kerolus/Desktop/EL_fanan/ros2_content/projects/P3/Final_Project/co_map.yaml'
        ),
        DeclareLaunchArgument(
            'nav2_params',
            default_value=PathJoinSubstitution([
                FindPackageShare('mobile_robot_bringup'),
                'config',
                'nav2_params.yaml'
            ])
        )
    ]

    # =======================
    # Paths
    # =======================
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

    # =======================
    # Gazebo
    # =======================
    gzserver = ExecuteProcess(
        cmd=['gzserver', '--verbose', world_file],
        output='screen'
    )

    gzclient = ExecuteProcess(
        cmd=['gzclient'],
        condition=IfCondition(use_gui),
        output='screen'
    )

    # =======================
    # Robot Spawn + State Publisher
    # =======================
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'mobile_robot'],
        output='screen'
    )

    # =======================
    # RViz
    # =======================
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen'
    )

    # =======================
    # Nav2 Localization
    # =======================
    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('nav2_bringup'),
                'launch',
                'localization_launch.py'
            ])
        ),
        launch_arguments={
            'use_sim_time': 'True',
            'map': map_file
        }.items()
    )

    # =======================
    # Nav2 Navigation
    # =======================
    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('nav2_bringup'),
                'launch',
                'navigation_launch.py'
            ])
        ),
        launch_arguments={
            'use_sim_time': 'True',
            'params_file': nav2_params
        }.items()
    )

    # =======================
    # Phase 2 – Path Recorder
    # =======================
    path_recorder = Node(
        package='path_recorder',
        executable='path_recorder',
        name='path_recorder',
        output='screen',
        condition=IfCondition(enable_recording),
        parameters=[{'use_sim_time': True}]
    )

    # =======================
    # Turtlesim
    # =======================
    turtlesim = Node(
        package='turtlesim',
        executable='turtlesim_node',
        condition=IfCondition(enable_turtlesim),
        output='screen'
    )

    # =======================
    # Phase 3 – Replay
    # =======================
    turtlesim_replay = Node(
        package='turtlesim_replay',
        executable='turtlesim_replay',
        condition=IfCondition(enable_replay),
        output='screen'
    )

    # =======================
    # Launch Description
    # =======================
    return LaunchDescription(
        declare_args + [
            gzserver,
            TimerAction(period=2.0, actions=[gzclient]),
            robot_state_publisher,
            spawn_robot,
            rviz,

            # Nav2 after robot spawn
            TimerAction(period=5.0, actions=[localization]),
            TimerAction(period=8.0, actions=[navigation]),

            # Optional nodes
            path_recorder,
            TimerAction(period=10.0, actions=[turtlesim]),
            TimerAction(period=15.0, actions=[turtlesim_replay]),
        ]
    )
