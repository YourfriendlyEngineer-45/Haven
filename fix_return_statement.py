#!/usr/bin/env python3
"""
Fix missing ReturnStatement case in print_ast_node switch
"""

import sys
import os

def fix_return_statement():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Fixing missing ReturnStatement case...")
    
    # Find the switch statement and add the missing case
    old_switch = """        case NodeKind::PrintStatement: kind_str = "PrintStatement"; break;
        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;"""
    
    new_switch = """        case NodeKind::PrintStatement: kind_str = "PrintStatement"; break;
        case NodeKind::ReturnStatement: kind_str = "ReturnStatement"; break;
        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;"""
    
    content = content.replace(old_switch, new_switch)
    print("✓ Added ReturnStatement case to switch")
    
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ Fix applied!")
    print("\nRecompile:")
    print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")

if __name__ == "__main__":
    fix_return_statement()
