#!/usr/bin/env python3

filename = "havencc.cpp"

with open(filename, 'r') as f:
    content = f.read()

print("Checking for missing function definitions...")

# Check if parse_if_statement is defined
if 'int Parser::parse_if_statement()' not in content and 'int parse_if_statement() {' not in content:
    print("✗ parse_if_statement is missing, adding it...")
    
    # Find where to insert it (after parse_return_statement)
    insert_marker = 'int parse_return_statement() {'
    
    if_statement_code = """
    int parse_if_statement() {
        consume(); // eat 'if'
        expect(TokenKind::LParen, "Expected '(' after 'if'");
        int condition_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after if condition");
        expect(TokenKind::LBrace, "Expected '{' to start if body");
        
        std::vector<int> then_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) {
                std::cerr << "Parser Error: Unexpected EOF inside if statement\\n";
                exit(1);
            }
            then_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close if body");
        
        std::vector<int> else_children;
        if (peek().kind == TokenKind::KeywordElse) {
            consume(); // eat 'else'
            expect(TokenKind::LBrace, "Expected '{' to start else body");
            while (peek().kind != TokenKind::RBrace) {
                if (peek().kind == TokenKind::Eof) {
                    std::cerr << "Parser Error: Unexpected EOF inside else statement\\n";
                    exit(1);
                }
                else_children.push_back(parse_statement());
            }
            expect(TokenKind::RBrace, "Expected '}' to close else body");
        }
        
        std::vector<int> all_children = {condition_idx};
        all_children.insert(all_children.end(), then_children.begin(), then_children.end());
        all_children.insert(all_children.end(), else_children.begin(), else_children.end());
        
        return make_node(NodeKind::IfStatement, "if", all_children);
    }
"""
    
    if insert_marker in content:
        # Find the end of parse_return_statement
        pos = content.find(insert_marker)
        # Find the closing brace of the function
        brace_count = 0
        i = pos
        while i < len(content):
            if content[i] == '{':
                brace_count += 1
            elif content[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    # Insert after this closing brace
                    content = content[:i+1] + if_statement_code + content[i+1:]
                    print("✓ Added parse_if_statement")
                    break
            i += 1

# Check if parse_while_statement is defined
if 'int Parser::parse_while_statement()' not in content and 'int parse_while_statement() {' not in content:
    print("✗ parse_while_statement is missing, adding it...")
    
    while_statement_code = """
    int parse_while_statement() {
        consume(); // eat 'while'
        expect(TokenKind::LParen, "Expected '(' after 'while'");
        int condition_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after while condition");
        expect(TokenKind::LBrace, "Expected '{' to start while body");
        
        std::vector<int> body_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) {
                std::cerr << "Parser Error: Unexpected EOF inside while loop\\n";
                exit(1);
            }
            body_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close while body");
        
        std::vector<int> all_children = {condition_idx};
        all_children.insert(all_children.end(), body_children.begin(), body_children.end());
        
        return make_node(NodeKind::WhileStatement, "while", all_children);
    }
"""
    
    # Insert after parse_if_statement
    insert_marker = 'int parse_if_statement() {'
    if insert_marker in content:
        pos = content.find(insert_marker)
        brace_count = 0
        i = pos
        while i < len(content):
            if content[i] == '{':
                brace_count += 1
            elif content[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    content = content[:i+1] + while_statement_code + content[i+1:]
                    print("✓ Added parse_while_statement")
                    break
            i += 1

with open(filename, 'w') as f:
    f.write(content)

print("\n✅ Missing functions added!")
print("\nNow compile:")
print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
