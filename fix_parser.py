#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

old_parse_program = """    int parse_program() {
        std::vector<int> body_children;
        while (peek().kind != TokenKind::Eof) body_children.push_back(parse_statement());
        return make_node(NodeKind::Program, "main_program", body_children);
    }"""

new_parse_program = """    int parse_program() {
        std::vector<int> body_children;
        while (peek().kind != TokenKind::Eof) {
            if (peek().kind == TokenKind::KeywordFn) {
                body_children.push_back(parse_function_decl());
            } else {
                body_children.push_back(parse_statement());
            }
        }
        return make_node(NodeKind::Program, "main_program", body_children);
    }

    int parse_function_decl() {
        consume();
        expect(TokenKind::Identifier, "Expected function name after 'fn'");
        std::string fn_name = tokens_[current_ - 1].text;
        expect(TokenKind::LParen, "Expected '(' after function name");
        std::vector<int> param_children;
        while (peek().kind != TokenKind::RParen) {
            expect(TokenKind::Identifier, "Expected parameter name");
            param_children.push_back(make_node(NodeKind::IdentifierExpr, tokens_[current_ - 1].text));
            if (peek().kind == TokenKind::Comma) consume();
            else break;
        }
        expect(TokenKind::RParen, "Expected ')' after parameters");
        expect(TokenKind::LBrace, "Expected '{' to start function body");
        std::vector<int> body_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside function\\n"; exit(1); }
            body_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close function body");
        std::vector<int> all_children = param_children;
        all_children.insert(all_children.end(), body_children.begin(), body_children.end());
        return make_node(NodeKind::FunctionDecl, fn_name, all_children);
    }"""

content = content.replace(old_parse_program, new_parse_program)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Fixed Parser: Added parse_function_decl and updated parse_program!")
