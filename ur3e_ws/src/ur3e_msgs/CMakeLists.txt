cmake_minimum_required(VERSION 3.8)
project(ur3e_msgs)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(builtin_interfaces REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/HandState.msg"
  "msg/AnomalyEvent.msg"
  "msg/RecoveryProposal.msg"
  "msg/SafetyState.msg"
  "msg/MetricEvent.msg"
  "srv/VerifyRecovery.srv"
  "srv/ExperimentControl.srv"
  DEPENDENCIES builtin_interfaces
)

ament_export_dependencies(rosidl_default_runtime)
ament_export_dependencies(builtin_interfaces)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  find_package(ament_cmake_pytest REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
  ament_add_pytest_test(test_message_types test/test_message_types.py
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    TIMEOUT 60
  )
endif()

ament_package()
