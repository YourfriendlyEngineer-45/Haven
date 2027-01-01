#!/usr/bin/env python3
"""
Fix Phase 3 compilation errors
"""

import sys
import os

def fix_havencc():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Fixing havencc.cpp...")
    
    # Fix 1: Add #include <map>
    if '#include <map>' not in content:
        content = content.replace(
            '#include <fstream>',
            '#include <fstream>\n#include <map>'
        )
        print("✓ Added #include <map>")
    
    # Fix 2: Remove duplicate CapabilityTracker (keep only the first one)
    # Find all occurrences of "enum class BorrowState"
    borrow_state_count = content.count('enum class BorrowState')
    
    if borrow_state_count > 1:
        print(f"Found {borrow_state_count} definitions of BorrowState, removing duplicates...")
        
        # Find the first complete CapabilityTracker class
        first_enum_pos = content.find('enum class BorrowState')
        first_class_start = content.find('class CapabilityTracker', first_enum_pos)
        
        # Find the end of the first class (next "// ===" comment after the class)
        first_class_end = content.find('// ============================================================================', first_class_start + 100)
        
        # Extract the first complete class
        first_class = content[first_enum_pos:first_class_end]
        
        # Remove everything from first_enum_pos to the start of GLASS BOX PRINTER
        glass_box_marker = '// ============================================================================\n// 5. GLASS BOX PRINTER'
        glass_box_pos = content.find(glass_box_marker)
        
        if glass_box_pos != -1:
            # Remove duplicate code
            content = content[:first_enum_pos] + first_class + '\n' + content[glass_box_pos:]
            print("✓ Removed duplicate CapabilityTracker class")
    
    # Fix 3: Fix make_node to actually use the parameters
    old_make_node = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false) {
    g_ast.push_back({kind, value, children, is_mutable_view, is_view});
    return static_cast<int>(g_ast.size()) - 1;
}"""
    
    new_make_node = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false) {
    ASTNode node;
    node.kind = kind;
    node.value = value;
    node.children = children;
    node.is_view = is_view;
    node.is_mutable_view = is_mutable_view;
    g_ast.push_back(node);
    return static_cast<int>(g_ast.size()) - 1;
}"""
    
    content = content.replace(old_make_node, new_make_node)
    print("✓ Fixed make_node to use all parameters")
    
    # Write the fixed file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ All fixes applied!")
    print("\nNow compile:")
    print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")

if __name__ == "__main__":
    fix_havencc()
