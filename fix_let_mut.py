#!/usr/bin/env python3

filename = "havencc.cpp"

with open(filename, 'r') as f:
    content = f.read()

print("Fixing parse_let_statement to handle 'let mut'...")

# Find and replace parse_let_statement
old_parse_let = """    int parse_let_statement() {
        consume(); // consume 'let'
        expect(TokenKind::Identifier, "Expected variable name after 'let'");
        std::string var_name = tokens_[current_ - 1].text;
        
        expect(TokenKind::Equals, "Expected '=' after variable name");
        
        // Check if this is a view (& or &mut)
        bool is_view = false;
        bool is_mutable_view = false;
        
        if (peek().kind == TokenKind::Ampersand) {
            consume(); // consume '&'
            is_view = true;
            
            // Check for 'mut' keyword
            if (peek().kind == TokenKind::KeywordMut) {
                consume(); // consume 'mut'
                is_mutable_view = true;
            }
        }
        
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after let statement");
        
        return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view, "", is_mutable);
    }"""

new_parse_let = """    int parse_let_statement() {
        consume(); // consume 'let'
        
        // Check for 'mut' keyword
        bool is_mutable = false;
        if (peek().kind == TokenKind::KeywordMut) {
            consume(); // consume 'mut'
            is_mutable = true;
        }
        
        expect(TokenKind::Identifier, "Expected variable name after 'let'");
        std::string var_name = tokens_[current_ - 1].text;
        
        expect(TokenKind::Equals, "Expected '=' after variable name");
        
        // Check if this is a view (& or &mut)
        bool is_view = false;
        bool is_mutable_view = false;
        
        if (peek().kind == TokenKind::Ampersand) {
            consume(); // consume '&'
            is_view = true;
            
            // Check for 'mut' keyword after &
            if (peek().kind == TokenKind::KeywordMut) {
                consume(); // consume 'mut'
                is_mutable_view = true;
            }
        }
        
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after let statement");
        
        return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view, "", is_mutable);
    }"""

if old_parse_let in content:
    content = content.replace(old_parse_let, new_parse_let)
    print("✓ Fixed parse_let_statement")
else:
    print("✗ Could not find parse_let_statement to replace")
    # Try a more flexible approach
    import re
    pattern = r'int parse_let_statement\(\) \{[^}]+(?:\{[^}]*\}[^}]*)*\}'
    match = re.search(pattern, content, re.DOTALL)
    if match:
        print(f"Found function at position {match.start()}-{match.end()}")
        # Replace it
        content = content[:match.start()] + new_parse_let + content[match.end():]
        print("✓ Replaced parse_let_statement using regex")

with open(filename, 'w') as f:
    f.write(content)

print("\n✅ Fix applied!")
print("\nNow compile:")
print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
