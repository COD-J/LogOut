cmake_minimum_required(VERSION 3.10)
project(AutoLogOut)

set(CMAKE_CXX_STANDARD 17)

# Add the executable
add_executable(AutoLogOut src/main.cpp)

# Link against Windows libraries
if(WIN32)
    target_link_libraries(AutoLogOut user32 kernel32 shell32)
endif()
