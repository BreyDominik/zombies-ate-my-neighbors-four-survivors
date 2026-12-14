cmake_minimum_required(VERSION 3.20)

project(zamn_four_survivors_player_manager VERSION 0.1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_library(player_manager STATIC
  src/player_manager.c
)
target_include_directories(player_manager PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)

add_library(player_state STATIC
  src/player_state.c
)
target_include_directories(player_state PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)

add_library(player_gameplay_state STATIC
  src/player_gameplay_state.c
)
target_include_directories(player_gameplay_state PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)

add_executable(player_manager_tests tests/player_manager_tests.c)
target_link_libraries(player_manager_tests PRIVATE player_manager)

add_executable(player_state_tests tests/player_state_tests.c)
target_link_libraries(player_state_tests PRIVATE player_manager player_state)

add_executable(player_gameplay_state_tests tests/player_gameplay_state_tests.c)
target_link_libraries(player_gameplay_state_tests PRIVATE player_manager player_gameplay_state)

if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(player_manager PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(player_manager_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(player_state PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(player_state_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(player_gameplay_state PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(player_gameplay_state_tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()

enable_testing()
add_test(NAME player_manager_tests COMMAND player_manager_tests)
add_test(NAME player_state_tests COMMAND player_state_tests)
add_test(NAME player_gameplay_state_tests COMMAND player_gameplay_state_tests)
