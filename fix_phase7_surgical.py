#!/usr/bin/env python3

filename = "havencc.cpp"

with open(filename, 'r') as f:
    lines = f.readlines()

print("Applying surgical fixes...")

# Fix 1: Add is_mutable to SymbolInfo
new_lines = []
for i, line in enumerate(lines):
    new_lines.append(line)
    if 'bool is_mutable_view = false;' in line:
        # Check if next line already has is_mutable
        if i + 1 < len(lines) and 'bool is_mutable = false;' not in lines[i + 1]:
            new_lines.append('    bool is_mutable = false;\n')
            print("✓ Added is_mutable to SymbolInfo")

lines = new_lines

# Fix 2: Add comparison operators to lexer
new_lines = []
for i, line in enumerate(lines):
    new_lines.append(line)
    if "case '/': tok.kind = TokenKind::Slash" in line:
        # Add comparison operators after this line
        new_lines.append("""                case '>':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::GreaterEqual;
                        tok.text = ">=";
                    } else {
                        tok.kind = TokenKind::GreaterThan;
                        tok.text = ">";
                    }
                    break;
                case '<':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::LessEqual;
                        tok.text = "<=";
                    } else {
                        tok.kind = TokenKind::LessThan;
                        tok.text = "<";
                    }
                    break;
                case '!':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::NotEqual;
                        tok.text = "!=";
                    } else {
                        std::cerr << "Lexer Error: Unexpected '!' at line " << line_ << "\\n";
                        exit(1);
                    }
                    break;
""")
        print("✓ Added comparison operators to lexer")

lines = new_lines

# Fix 3: Handle == vs =
new_lines = []
for i, line in enumerate(lines):
    if "case '=': tok.kind = TokenKind::Equals" in line:
        # Replace with multi-line version
        new_lines.append("""                case '=':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::EqualEqual;
                        tok.text = "==";
                    } else {
                        tok.kind = TokenKind::Equals;
                        tok.text = "=";
                    }
                    break;
""")
        print("✓ Added == operator handling")
    else:
        new_lines.append(line)

lines = new_lines

with open(filename, 'w') as f:
    f.writelines(lines)

print("\n✅ Surgical fixes applied!")
print("\nNow compile:")
print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
