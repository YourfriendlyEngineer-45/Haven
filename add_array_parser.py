#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Add array literal parsing to parse_primary
old_primary = """    int parse_primary() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::StringLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::StringLiteralExpr, val);
        } else if (peek().kind == TokenKind::Identifier) {"""

new_primary = """    int parse_primary() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::StringLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::StringLiteralExpr, val);
        } else if (peek().kind == TokenKind::LBracket) {
            return parse_array_literal();
        } else if (peek().kind == TokenKind::Identifier) {"""

content = content.replace(old_primary, new_primary)

# Add parse_array_literal method after parse_primary
old_primary_end = """        std::cerr << "Parser Error: Expected expression at line " << peek().line << "\\n";
        exit(1);
    }
};"""

new_primary_end = """        std::cerr << "Parser Error: Expected expression at line " << peek().line << "\\n";
        exit(1);
    }
    int parse_array_literal() {
        consume();  // eat '['
        std::vector<int> element_children;
        std::string element_type = "Int";
        
        while (peek().kind != TokenKind::RBracket) {
            int elem_idx = parse_expression();
            element_children.push_back(elem_idx);
            
            // Determine element type from first element
            if (element_children.size() == 1) {
                const ASTNode& elem = g_ast[elem_idx];
                if (elem.kind == NodeKind::StringLiteralExpr) element_type = "String";
            }
            
            if (peek().kind == TokenKind::Comma) consume();
            else break;
        }
        
        expect(TokenKind::RBracket, "Expected ']' to close array literal");
        return make_node(NodeKind::ArrayLiteralExpr, "", element_children, false, false, "", false, 0, element_type);
    }
};"""

content = content.replace(old_primary_end, new_primary_end)

# Add array access parsing after identifier in parse_primary
old_identifier = """        } else if (peek().kind == TokenKind::Identifier) {
            std::string name = consume().text;
            if (peek().kind == TokenKind::LParen) {
                consume();
                std::vector<int> arg_children;
                while (peek().kind != TokenKind::RParen) {
                    arg_children.push_back(parse_expression());
                    if (peek().kind == TokenKind::Comma) consume();
                    else break;
                }
                expect(TokenKind::RParen, "Expected ')' after function arguments");
                return make_node(NodeKind::CallExpr, name, arg_children);
            }
            return make_node(NodeKind::IdentifierExpr, name);"""

new_identifier = """        } else if (peek().kind == TokenKind::Identifier) {
            std::string name = consume().text;
            if (peek().kind == TokenKind::LParen) {
                consume();
                std::vector<int> arg_children;
                while (peek().kind != TokenKind::RParen) {
                    arg_children.push_back(parse_expression());
                    if (peek().kind == TokenKind::Comma) consume();
                    else break;
                }
                expect(TokenKind::RParen, "Expected ')' after function arguments");
                return make_node(NodeKind::CallExpr, name, arg_children);
            } else if (peek().kind == TokenKind::LBracket) {
                consume();  // eat '['
                int index_idx = parse_expression();
                expect(TokenKind::RBracket, "Expected ']' after array index");
                return make_node(NodeKind::ArrayAccessExpr, name, {index_idx});
            }
            return make_node(NodeKind::IdentifierExpr, name);"""

content = content.replace(old_identifier, new_identifier)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added array literal and array access parsing")
