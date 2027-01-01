#!/usr/bin/env python3

filename = "havencc.cpp"

with open(filename, 'r') as f:
    lines = f.readlines()

print("Removing forward declarations...")

new_lines = []
skip_next = False

for i, line in enumerate(lines):
    # Skip the forward declarations
    if '    int parse_if_statement();' in line and ' {' not in line:
        print(f"  Removing forward declaration at line {i+1}")
        continue
    if '    int parse_while_statement();' in line and ' {' not in line:
        print(f"  Removing forward declaration at line {i+1}")
        continue
    if '    // Forward declarations' in line:
        print(f"  Removing comment at line {i+1}")
        continue
    
    new_lines.append(line)

with open(filename, 'w') as f:
    f.writelines(new_lines)

print("\n✅ Forward declarations removed!")
print("\nNow compile:")
print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
