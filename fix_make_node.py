#!/usr/bin/env python3
"""
Direct fix for make_node function
"""

import sys

def fix_make_node():
    filename = "havencc.cpp"
    
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    print("Fixing make_node function...")
    
    # Find the make_node function and replace it line by line
    new_lines = []
    in_make_node = False
    skip_until_close = False
    
    for i, line in enumerate(lines):
        if 'int make_node(NodeKind kind' in line:
            # Start of make_node function
            in_make_node = True
            new_lines.append('int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, \n')
            new_lines.append('              bool is_view = false, bool is_mutable_view = false) {\n')
            new_lines.append('    ASTNode node;\n')
            new_lines.append('    node.kind = kind;\n')
            new_lines.append('    node.value = value;\n')
            new_lines.append('    node.children = children;\n')
            new_lines.append('    node.is_view = is_view;\n')
            new_lines.append('    node.is_mutable_view = is_mutable_view;\n')
            new_lines.append('    g_ast.push_back(node);\n')
            new_lines.append('    return static_cast<int>(g_ast.size()) - 1;\n')
            new_lines.append('}\n')
            skip_until_close = True
            continue
        
        if skip_until_close:
            # Skip lines until we find the closing brace of the function
            if line.strip() == '}':
                skip_until_close = False
            continue
        
        new_lines.append(line)
    
    with open(filename, 'w') as f:
        f.writelines(new_lines)
    
    print("✓ Fixed make_node function")
    print("\nNow compile:")
    print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")

if __name__ == "__main__":
    fix_make_node()
