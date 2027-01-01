#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    lines = f.readlines()

print("Fixing lexer brackets...")

# Find the lexer switch and add bracket cases
new_lines = []
for i, line in enumerate(lines):
    new_lines.append(line)
    if "case '}': tok.kind = TokenKind::RBrace" in line:
        # Add bracket cases after this line
        new_lines.append('                case \'[\': tok.kind = TokenKind::LBracket; tok.text = "["; break;\n')
        new_lines.append('                case \']\': tok.kind = TokenKind::RBracket; tok.text = "]"; break;\n')
        print("✓ Added bracket cases to lexer")

with open("havencc.cpp", "w") as f:
    f.writelines(new_lines)
