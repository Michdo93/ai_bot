#! /usr/bin/env bash

# We remove a folder that otherwise gives issues in ROS2 launches
sudo rm -r /home/user/.ros

# We set up the environment for ROS2
. /usr/share/gazebo/setup.sh
. /home/simulations/ros2_sims_ws/install/setup.bash
export GAZEBO_RESOURCE_PATH=/home/user/ros2_ws/src/ai_bot/ai_bot_gazebo:/home/user/ros2_ws/src/ai_bot/ai_bot_description:${GAZEBO_RESOURCE_PATH}
export GAZEBO_MODEL_PATH=/home/user/ros2_ws/src/ai_bot/ai_bot_gazebo/models:${GAZEBO_MODEL_PATH}
ros2 launch ai_bot_gazebo main_p1.launch.xml