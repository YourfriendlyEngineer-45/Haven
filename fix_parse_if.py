#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

old_parse_if = """    int parse_if_statement() {
        consume();
        expect(TokenKind::LParen, "Expected '(' after 'if'");
        int condition_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after if condition");
        expect(TokenKind::LBrace, "Expected '{' to start if body");
        std::vector<int> then_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside if\\n"; exit(1); }
            then_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close if body");
        std::vector<int> else_children;
        if (peek().kind == TokenKind::KeywordElse) {
            consume();
            expect(TokenKind::LBrace, "Expected '{' to start else body");
            while (peek().kind != TokenKind::RBrace) {
                if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside else\\n"; exit(1); }
                else_children.push_back(parse_statement());
            }
            expect(TokenKind::RBrace, "Expected '}' to close else body");
        }
        std::vector<int> all_children = {condition_idx};
        all_children.insert(all_children.end(), then_children.begin(), then_children.end());
        all_children.insert(all_children.end(), else_children.begin(), else_children.end());
        return make_node(NodeKind::IfStatement, "if", all_children);
    }"""

new_parse_if = """    int parse_if_statement() {
        consume();
        expect(TokenKind::LParen, "Expected '(' after 'if'");
        int condition_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after if condition");
        expect(TokenKind::LBrace, "Expected '{' to start if body");
        std::vector<int> then_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside if\\n"; exit(1); }
            then_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close if body");
        std::vector<int> else_children;
        if (peek().kind == TokenKind::KeywordElse) {
            consume();
            expect(TokenKind::LBrace, "Expected '{' to start else body");
            while (peek().kind != TokenKind::RBrace) {
                if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside else\\n"; exit(1); }
                else_children.push_back(parse_statement());
            }
            expect(TokenKind::RBrace, "Expected '}' to close else body");
        }
        std::vector<int> all_children = {condition_idx};
        all_children.insert(all_children.end(), then_children.begin(), then_children.end());
        int split_point = static_cast<int>(then_children.size());
        all_children.insert(all_children.end(), else_children.begin(), else_children.end());
        return make_node(NodeKind::IfStatement, "if", all_children, false, false, "", false, split_point);
    }"""

content = content.replace(old_parse_if, new_parse_if)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Updated parse_if_statement to set branch_split")
