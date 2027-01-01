#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Update parse_primary to handle StringLiteral
old_primary = """    int parse_primary() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::Identifier) {"""

new_primary = """    int parse_primary() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::StringLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::StringLiteralExpr, val);
        } else if (peek().kind == TokenKind::Identifier) {"""

content = content.replace(old_primary, new_primary)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added string literal handling to parser")
