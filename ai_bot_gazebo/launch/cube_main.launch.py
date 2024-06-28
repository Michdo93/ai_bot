import os
from ament_index_python.packages import (get_package_prefix, get_package_share_directory)
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, 
                            LogInfo, RegisterEventHandler, TimerAction)
from launch.substitutions import (Command, PathJoinSubstitution, LaunchConfiguration)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import (OnProcessStart, OnProcessExit)
from launch_ros.descriptions import ParameterValue
from launch_ros.actions import Node
import xacro

# ROS2 Launch System will look for this function definition #
def generate_launch_description():

    # Get Package Description and Directory #
    robot_description = "ai_bot_description"
    robot_description = "cube_robot_description"
    robot_directory = get_package_share_directory(robot_description)
    world_description = "ai_bot_gazebo"
    world_directory = get_package_share_directory(world_description)

    # Set the Path to World Models and Robot Mesh Models for Loading in Gazebo Simulator #
    # NOTE: Do this BEFORE launching Gazebo Simulator #
    gazebo_path_env_var = "GAZEBO_MODEL_PATH"
    robot_meshes_path = os.path.split(robot_directory)[0]
    world_models_path = os.path.join(world_directory, "models")
    resource_paths = [robot_directory, world_directory,
                      robot_meshes_path, world_models_path]
    if gazebo_path_env_var in os.environ:
        for resource_path in resource_paths:
            os.environ[gazebo_path_env_var] += (":" + resource_path)
    else:
        os.environ[gazebo_path_env_var] = (":".join(resource_paths))

    # Load Gazebo World SDF from Cube Robot Gazebo Package #
    world_file = "empty.world"
    world_path = os.path.join(world_directory, "worlds", world_file)

    # Declare Gazebo Simulator Launch #
    gazebo_ros_pkg = get_package_share_directory("gazebo_ros")
    gazebo_launch_args = {"world": world_path,
                          "verbose": "false",
                          "pause": "false",}
    gazebo_ros_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([gazebo_ros_pkg, "launch", "gazebo.launch.py"])),
            launch_arguments=gazebo_launch_args.items(),
    )

    # Load Robot Description File #
    robot_desc_file = "cube_robot.urdf.xacro"
    robot_desc_path = os.path.join(robot_directory, "xacro", robot_desc_file)
    robot_desc_data = xacro.process_file(robot_desc_path).toxml()

    # Robot State Publisher (RSP) #
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher_node",
        output="screen",
        emulate_tty=True,
        parameters=[{"use_sim_time": True, "robot_description": robot_desc_data}]
    )

    # Declare Robot Spawn Launch Arguments #
    declare_spawn_model_name = DeclareLaunchArgument("model_name", default_value="box_bot_1",
                                                     description="Model Spawn Name")
    declare_spawn_x = DeclareLaunchArgument("x", default_value="0.000",
                                            description="Model Spawn X Axis Value")
    declare_spawn_y = DeclareLaunchArgument("y", default_value="0.0",
                                            description="Model Spawn Y Axis Value")
    declare_spawn_z = DeclareLaunchArgument("z", default_value="0.10",
                                            description="Model Spawn Z Axis Value")

    # Spawn Robot on Gazebo #
    gz_spawn_entity = Node(package="gazebo_ros", 
                           executable="spawn_entity.py", 
                           name="spawn_cube_robot",
                           output="screen", emulate_tty=True, 
                           arguments=["-entity", "box_bot_1",
                                      "-x", LaunchConfiguration("x"), 
                                      "-y", LaunchConfiguration("y"), 
                                      "-z", LaunchConfiguration("z"),
                                      "-R", "0.0", "-P", "0.0", "-Y", "0.0",
                                      "-topic", "robot_description"])

   

    # Create and Return the Launch Description Object #
    return LaunchDescription(
        [
            # launch arguments
            declare_spawn_model_name,
            declare_spawn_x,
            declare_spawn_y,
            declare_spawn_z,

            # launch ros2 nodes
            gazebo_ros_node, # launch gazebo first
            robot_state_publisher_node, # launch rsp along with gazebo
            RegisterEventHandler(
                event_handler=OnProcessStart(
                    target_action=robot_state_publisher_node,
                    on_start=[
                        TimerAction(
                            period=7.50, # wait for gazebo to get ready
                            actions=[gz_spawn_entity],
                        )
                    ]
                )
            ),
            
        ]
    )

# End of Code
