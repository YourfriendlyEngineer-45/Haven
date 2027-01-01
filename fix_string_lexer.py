#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Fix: increment pos_ before calling read_string()
old_string_check = """            if (c == '"') { tokens.push_back(read_string()); continue; }"""

new_string_check = """            if (c == '"') { pos_++; tokens.push_back(read_string()); continue; }"""

content = content.replace(old_string_check, new_string_check)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Fixed string lexer to skip opening quote")
