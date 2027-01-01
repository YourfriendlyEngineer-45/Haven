#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    lines = f.readlines()

print("Removing duplicate bracket cases...")

new_lines = []
bracket_count = 0
skip_next = False

for i, line in enumerate(lines):
    if skip_next:
        skip_next = False
        continue
    
    if "case '[':" in line and "LBracket" in line:
        bracket_count += 1
        if bracket_count > 1:
            print(f"  Removing duplicate '[' case at line {i+1}")
            # Skip this line and the next (for ']')
            skip_next = True
            continue
    
    new_lines.append(line)

with open("havencc.cpp", "w") as f:
    f.writelines(new_lines)

print("✅ Duplicates removed")
