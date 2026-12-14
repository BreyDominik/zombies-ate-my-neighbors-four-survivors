cmake_minimum_required(VERSION 3.20)

project(zamn_four_survivors_core VERSION 0.1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_library(player_manager STATIC
  src/player_manager.c
)

target_include_directories(player_manager
  PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/src
)

add_library(input_frame STATIC
  src/input_frame.c
)

target_include_directories(input_frame PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_link_libraries(input_frame PUBLIC player_manager)

add_executable(input_frame_tests tests/input_frame_tests.c)
target_link_libraries(input_frame_tests PRIVATE input_frame)

add_library(camera_mode STATIC src/camera_mode.c)
target_include_directories(camera_mode PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_link_libraries(camera_mode PUBLIC m)

add_executable(camera_mode_tests tests/camera_mode_tests.c)
target_link_libraries(camera_mode_tests PRIVATE camera_mode)

add_executable(player_manager_tests
  tests/player_manager_tests.c
)

target_link_libraries(player_manager_tests
  PRIVATE
    player_manager
)

if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(player_manager PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(player_manager_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(input_frame PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(input_frame_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(camera_mode PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(camera_mode_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()

enable_testing()
add_test(NAME player_manager_tests COMMAND player_manager_tests)
add_test(NAME input_frame_tests COMMAND input_frame_tests)
add_test(NAME camera_mode_tests COMMAND camera_mode_tests)
