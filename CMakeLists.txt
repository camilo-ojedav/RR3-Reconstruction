cmake_minimum_required(VERSION 3.21)
project(RR3Reconstruction VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

option(RR3_BUILD_TESTS "Compilar pruebas" ON)

add_library(rr3_core STATIC src/core/Reader.cpp)
target_include_directories(rr3_core PUBLIC include)
if(MSVC)
  target_compile_options(rr3_core PRIVATE /W4 /permissive-)
else()
  target_compile_options(rr3_core PRIVATE -Wall -Wextra -Wpedantic)
endif()

if(RR3_BUILD_TESTS)
  enable_testing()
  add_executable(rr3_core_tests tests/unit/test_core.cpp)
  target_link_libraries(rr3_core_tests PRIVATE rr3_core)
  add_test(NAME rr3_core COMMAND rr3_core_tests)
endif()
