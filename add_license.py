#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Add license constant at the top after includes
old_includes = """#include <map>

enum class TokenKind {"""

new_includes = """#include <map>

const char* HAVEN_LICENSE = R"(
Haven Programming Language Compiler
Copyright 2024 Haven Contributors

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
)";

enum class TokenKind {"""

content = content.replace(old_includes, new_includes)

# Add --version and --license flag handling in main()
old_main_start = """int main(int argc, char* argv[]) {
    if (argc < 2) { std::cerr << "Usage: ./havencc <source.hvn>\\n"; return 1; }
    std::string filename = argv[1];"""

new_main_start = """int main(int argc, char* argv[]) {
    if (argc < 2) { std::cerr << "Usage: ./havencc <source.hvn>\\n"; return 1; }
    
    std::string arg1 = argv[1];
    if (arg1 == "--version" || arg1 == "-v") {
        std::cout << "Haven Compiler v0.1.0 (Phase 7)\\n";
        std::cout << "Licensed under Apache License 2.0\\n";
        return 0;
    }
    if (arg1 == "--license") {
        std::cout << HAVEN_LICENSE;
        return 0;
    }
    
    std::string filename = argv[1];"""

content = content.replace(old_main_start, new_main_start)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added license enforcement to compiler")
