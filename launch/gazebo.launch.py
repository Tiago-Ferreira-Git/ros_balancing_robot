from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, Command

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    ros_gz_sim_pkg_path = get_package_share_directory('ros_gz_sim')
    description_pkg = FindPackageShare('full_assembly_description')

    gz_launch_path = PathJoinSubstitution([
        ros_gz_sim_pkg_path,
        'launch',
        'gz_sim.launch.py'
    ])

    xacro_file = PathJoinSubstitution([
        description_pkg,
        'urdf',
        'full_assembly.xacro'
    ])

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str
    )

    return LaunchDescription([

        SetEnvironmentVariable(
            'GZ_SIM_RESOURCE_PATH',
            PathJoinSubstitution([description_pkg, 'meshes'])
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gz_launch_path),
            launch_arguments={
                'gz_args': 'empty.sdf'
            }.items(),
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
            output='screen'
        ),

        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-topic', 'robot_description',
                '-name', 'full_assembly',
                '-z', '0.05'
            ],
            output='screen'
        )
    ])