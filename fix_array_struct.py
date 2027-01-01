#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    lines = f.readlines()

print("Fixing ASTNode struct...")

# Find ASTNode struct and add element_type field
new_lines = []
for i, line in enumerate(lines):
    new_lines.append(line)
    if 'int branch_split = 0;' in line:
        # Check if next line already has element_type
        if i + 1 < len(lines) and 'element_type' not in lines[i + 1]:
            new_lines.append('    std::string element_type = "Int";\n')
            print("✓ Added element_type to ASTNode")

with open("havencc.cpp", "w") as f:
    f.writelines(new_lines)
