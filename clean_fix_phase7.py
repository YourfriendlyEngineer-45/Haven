#!/usr/bin/env python3

filename = "havencc.cpp"

with open(filename, 'r') as f:
    content = f.read()

print("Cleaning up duplicates...")

# Fix 1: Remove duplicate is_mutable in ASTNode
# Keep only the first occurrence
lines = content.split('\n')
new_lines = []
is_mutable_count = 0
in_astnode = False

for i, line in enumerate(lines):
    if 'struct ASTNode {' in line:
        in_astnode = True
    if in_astnode and line.strip() == '};':
        in_astnode = False
    
    if in_astnode and 'bool is_mutable = false;' in line:
        is_mutable_count += 1
        if is_mutable_count > 1:
            print(f"  Removing duplicate is_mutable at line {i+1}")
            continue
    
    new_lines.append(line)

content = '\n'.join(new_lines)
print(f"✓ Fixed ASTNode (kept {is_mutable_count} is_mutable field)")

# Fix 2: Remove duplicate case blocks in lexer
# Find the tokenize function and deduplicate case blocks
lines = content.split('\n')
new_lines = []
seen_cases = set()
in_tokenize_switch = False
skip_until_break = False

i = 0
while i < len(lines):
    line = lines[i]
    
    # Detect start of the single-char switch
    if 'switch (c)' in line and i > 0 and 'Lexer' in '\n'.join(lines[max(0,i-50):i]):
        in_tokenize_switch = True
    
    # Detect end of switch
    if in_tokenize_switch and line.strip() == '}':
        if 'default:' in '\n'.join(lines[max(0,i-5):i]):
            in_tokenize_switch = False
    
    # Check for case statements
    if in_tokenize_switch:
        stripped = line.strip()
        if stripped.startswith("case '>':") or stripped.startswith("case '<':") or stripped.startswith("case '!':"):
            if stripped in seen_cases:
                # Skip this entire case block until we hit 'break;'
                print(f"  Removing duplicate {stripped} at line {i+1}")
                while i < len(lines) and 'break;' not in lines[i]:
                    i += 1
                i += 1  # Skip the break line
                continue
            else:
                seen_cases.add(stripped)
    
    new_lines.append(line)
    i += 1

content = '\n'.join(new_lines)
print(f"✓ Fixed lexer switch (removed {len(seen_cases) - 3 if len(seen_cases) > 3 else 0} duplicate cases)")

# Fix 3: Fix parse_let_statement to actually use is_mutable
# Find the function and make sure it passes is_mutable to make_node
old_let_return = 'return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view);'
new_let_return = 'return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view, "", is_mutable);'

if old_let_return in content:
    content = content.replace(old_let_return, new_let_return)
    print("✓ Fixed parse_let_statement to pass is_mutable")

with open(filename, 'w') as f:
    f.write(content)

print("\n✅ Cleanup complete!")
print("\nNow compile:")
print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
