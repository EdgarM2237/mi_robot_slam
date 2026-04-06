import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg_path = get_package_share_directory('mi_robot_slam')

    # 1. Robot State Publisher
    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(pkg_path, 'launch', 'display.launch.py')]),
        launch_arguments={'use_sim_time': 'true'}.items()
    )

    # 2. Gazebo Sim
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'
        )]),
        launch_arguments={'gz_args': '-r empty.sdf'}.items() # -r para que inicie corriendo
    )

    # 3. Spawn del robot
    spawn = Node(package='ros_gz_sim', executable='create',
                 arguments=['-topic', 'robot_description', '-name', 'mi_robot'],
                 output='screen')

    # 4. El Puente (Bridge)
    # ... (imports anteriores)
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '--ros-args',
            '-p', f'config_file:={os.path.join(pkg_path, "config", "bridge_params.yaml")}'
        ],
        output='screen'
    )

    # El secreto para que funcione la odometría y el SLAM
    use_sim_time = {'use_sim_time': True}

    return LaunchDescription([rsp, gazebo, spawn, bridge])
