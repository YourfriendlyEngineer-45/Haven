#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Add bracket cases to lexer
old_switch = """                case '(': tok.kind = TokenKind::LParen; tok.text = "("; break;
                case ')': tok.kind = TokenKind::RParen; tok.text = ")"; break;
                case '{': tok.kind = TokenKind::LBrace; tok.text = "{"; break;
                case '}': tok.kind = TokenKind::RBrace; tok.text = "}"; break;"""

new_switch = """                case '(': tok.kind = TokenKind::LParen; tok.text = "("; break;
                case ')': tok.kind = TokenKind::RParen; tok.text = ")"; break;
                case '{': tok.kind = TokenKind::LBrace; tok.text = "{"; break;
                case '}': tok.kind = TokenKind::RBrace; tok.text = "}"; break;
                case '[': tok.kind = TokenKind::LBracket; tok.text = "["; break;
                case ']': tok.kind = TokenKind::RBracket; tok.text = "]"; break;"""

content = content.replace(old_switch, new_switch)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added bracket tokenization to lexer")
