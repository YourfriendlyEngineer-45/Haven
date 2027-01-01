#!/usr/bin/env python3
"""
Haven Compiler Phase 4 Upgrader
Adds function parameters, calls, return statements, and arithmetic expressions
"""

import sys
import os

def upgrade_phase4():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Upgrading havencc.cpp to Phase 4...")
    
    # Step 1: Add new TokenKind values
    old_enum = """    KeywordMut,
    Ampersand,
    LParen,
    RParen,
    LBrace,
    RBrace,
    Equals,
    Semicolon
};"""
    
    new_enum = """    KeywordMut,
    KeywordReturn,
    Ampersand,
    LParen,
    RParen,
    LBrace,
    RBrace,
    Equals,
    Semicolon,
    Comma,
    Plus,
    Minus,
    Star,
    Slash
};"""
    
    content = content.replace(old_enum, new_enum)
    print("✓ Added new token types")
    
    # Step 2: Update lexer switch statement
    old_switch = """                case '&': tok.kind = TokenKind::Ampersand; tok.text = "&"; break;
                default:"""
    
    new_switch = """                case '&': tok.kind = TokenKind::Ampersand; tok.text = "&"; break;
                case ',': tok.kind = TokenKind::Comma; tok.text = ","; break;
                case '+': tok.kind = TokenKind::Plus; tok.text = "+"; break;
                case '-': tok.kind = TokenKind::Minus; tok.text = "-"; break;
                case '*': tok.kind = TokenKind::Star; tok.text = "*"; break;
                case '/': tok.kind = TokenKind::Slash; tok.text = "/"; break;
                default:"""
    
    content = content.replace(old_switch, new_switch)
    print("✓ Added operator cases to lexer")
    
    # Step 3: Add 'return' keyword
    old_keywords = """        else if (text == "mut") tok.kind = TokenKind::KeywordMut;"""
    
    new_keywords = """        else if (text == "mut") tok.kind = TokenKind::KeywordMut;
        else if (text == "return") tok.kind = TokenKind::KeywordReturn;"""
    
    content = content.replace(old_keywords, new_keywords)
    print("✓ Added 'return' keyword")
    
    # Step 4: Add new NodeKind values
    old_nodekind = """    LetStatement,
    PrintStatement,
    IdentifierExpr,
    IntLiteralExpr,
    CallExpr
};"""
    
    new_nodekind = """    LetStatement,
    PrintStatement,
    ReturnStatement,
    IdentifierExpr,
    IntLiteralExpr,
    CallExpr,
    BinaryExpr
};"""
    
    content = content.replace(old_nodekind, new_nodekind)
    print("✓ Added new node types")
    
    # Step 5: Add 'op' field to ASTNode
    old_struct = """    bool is_mutable_view = false;
    bool is_view = false;
};"""
    
    new_struct = """    bool is_mutable_view = false;
    bool is_view = false;
    std::string op;
};"""
    
    content = content.replace(old_struct, new_struct)
    print("✓ Added 'op' field to ASTNode")
    
    # Step 6: Update make_node signature
    old_make_node = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false) {"""
    
    new_make_node = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false, std::string op = "") {"""
    
    content = content.replace(old_make_node, new_make_node)
    
    # Update make_node body to set op
    old_body = """    node.is_view = is_view;
    node.is_mutable_view = is_mutable_view;
    g_ast.push_back(node);"""
    
    new_body = """    node.is_view = is_view;
    node.is_mutable_view = is_mutable_view;
    node.op = op;
    g_ast.push_back(node);"""
    
    content = content.replace(old_body, new_body)
    print("✓ Updated make_node function")
    
    # Step 7: Replace parse_function_decl
    old_parse_fn = """    int parse_function_decl() {
        consume(); // 1. Eat the 'fn' keyword
        
        // 2. Get the function name
        expect(TokenKind::Identifier, "Expected function name after 'fn'");
        std::string fn_name = tokens_[current_ - 1].text;
        
        // 3. Parse the empty parentheses () 
        // (We aren't adding parameters yet to keep Phase 2 simple and explicit)
        expect(TokenKind::LParen, "Expected '(' after function name");
        expect(TokenKind::RParen, "Expected ')' after '('");
        
        // 4. Parse the function body inside { }
        expect(TokenKind::LBrace, "Expected '{' to start function body");
        
        std::vector<int> body_children;
        while (peek().kind != TokenKind::RBrace) {
            // Safety check: If we hit the end of the file before finding '}', crash safely.
            if (peek().kind == TokenKind::Eof) {
                std::cerr << "Parser Error: Unexpected EOF inside function '" << fn_name << "'\\n";
                exit(1);
            }
            body_children.push_back(parse_statement());
        }
        
        expect(TokenKind::RBrace, "Expected '}' to close function body");
        
        // 5. Create the flat AST node for the function
        return make_node(NodeKind::FunctionDecl, fn_name, body_children);
    }"""
    
    new_parse_fn = """    int parse_function_decl() {
        consume(); // eat 'fn'
        
        expect(TokenKind::Identifier, "Expected function name after 'fn'");
        std::string fn_name = tokens_[current_ - 1].text;
        
        expect(TokenKind::LParen, "Expected '(' after function name");
        
        // Parse parameters
        std::vector<int> param_children;
        while (peek().kind != TokenKind::RParen) {
            expect(TokenKind::Identifier, "Expected parameter name");
            std::string param_name = tokens_[current_ - 1].text;
            param_children.push_back(make_node(NodeKind::IdentifierExpr, param_name));
            
            if (peek().kind == TokenKind::Comma) {
                consume(); // eat ','
            } else {
                break;
            }
        }
        
        expect(TokenKind::RParen, "Expected ')' after parameters");
        expect(TokenKind::LBrace, "Expected '{' to start function body");
        
        std::vector<int> body_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) {
                std::cerr << "Parser Error: Unexpected EOF inside function '" << fn_name << "'\\n";
                exit(1);
            }
            body_children.push_back(parse_statement());
        }
        
        expect(TokenKind::RBrace, "Expected '}' to close function body");
        
        // Combine params and body as children
        std::vector<int> all_children = param_children;
        all_children.insert(all_children.end(), body_children.begin(), body_children.end());
        
        return make_node(NodeKind::FunctionDecl, fn_name, all_children);
    }"""
    
    content = content.replace(old_parse_fn, new_parse_fn)
    print("✓ Updated parse_function_decl with parameters")
    
    # Step 8: Update parse_statement to handle return
    old_parse_stmt = """    int parse_statement() {
        if (peek().kind == TokenKind::KeywordLet) {
            return parse_let_statement();
        } else if (peek().kind == TokenKind::KeywordPrint) {
            return parse_print_statement();
        } else {
            std::cerr << "Parser Error: Unknown statement at line " << peek().line << "\\n";
            exit(1);
        }
    }"""
    
    new_parse_stmt = """    int parse_statement() {
        if (peek().kind == TokenKind::KeywordLet) {
            return parse_let_statement();
        } else if (peek().kind == TokenKind::KeywordPrint) {
            return parse_print_statement();
        } else if (peek().kind == TokenKind::KeywordReturn) {
            return parse_return_statement();
        } else {
            std::cerr << "Parser Error: Unknown statement at line " << peek().line << "\\n";
            exit(1);
        }
    }
    
    int parse_return_statement() {
        consume(); // eat 'return'
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after return statement");
        return make_node(NodeKind::ReturnStatement, "return", {expr_idx});
    }"""
    
    content = content.replace(old_parse_stmt, new_parse_stmt)
    print("✓ Added return statement parsing")
    
    # Step 9: Replace parse_expression with precedence-climbing parser
    old_parse_expr = """    int parse_expression() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::Identifier) {
            std::string val = consume().text;
            return make_node(NodeKind::IdentifierExpr, val);
        } else {
            std::cerr << "Parser Error: Expected expression at line " << peek().line << "\\n";
            exit(1);
        }
    }"""
    
    new_parse_expr = """    int parse_expression() {
        return parse_addition();
    }
    
    int parse_addition() {
        int left = parse_multiplication();
        
        while (peek().kind == TokenKind::Plus || peek().kind == TokenKind::Minus) {
            std::string op = consume().text;
            int right = parse_multiplication();
            left = make_node(NodeKind::BinaryExpr, "", {left, right}, false, false, op);
        }
        
        return left;
    }
    
    int parse_multiplication() {
        int left = parse_primary();
        
        while (peek().kind == TokenKind::Star || peek().kind == TokenKind::Slash) {
            std::string op = consume().text;
            int right = parse_primary();
            left = make_node(NodeKind::BinaryExpr, "", {left, right}, false, false, op);
        }
        
        return left;
    }
    
    int parse_primary() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::Identifier) {
            std::string name = consume().text;
            
            // Check if it's a function call
            if (peek().kind == TokenKind::LParen) {
                consume(); // eat '('
                std::vector<int> arg_children;
                
                while (peek().kind != TokenKind::RParen) {
                    arg_children.push_back(parse_expression());
                    if (peek().kind == TokenKind::Comma) {
                        consume();
                    } else {
                        break;
                    }
                }
                
                expect(TokenKind::RParen, "Expected ')' after function arguments");
                return make_node(NodeKind::CallExpr, name, arg_children);
            }
            
            return make_node(NodeKind::IdentifierExpr, name);
        } else if (peek().kind == TokenKind::LParen) {
            consume(); // eat '('
            int expr = parse_expression();
            expect(TokenKind::RParen, "Expected ')' after grouped expression");
            return expr;
        } else {
            std::cerr << "Parser Error: Expected expression at line " << peek().line << "\\n";
            exit(1);
        }
    }"""
    
    content = content.replace(old_parse_expr, new_parse_expr)
    print("✓ Added precedence-climbing expression parser")
    
    # Step 10: Update print_ast_node to show operators
    old_print_kind = """        case NodeKind::CallExpr: kind_str = "CallExpr"; break;
    }"""
    
    new_print_kind = """        case NodeKind::CallExpr: kind_str = "CallExpr"; break;
        case NodeKind::BinaryExpr: kind_str = "BinaryExpr"; break;
    }"""
    
    content = content.replace(old_print_kind, new_print_kind)
    
    old_print_value = """    if (!node.value.empty()) {
        std::cout << " (value: '" << node.value << "')";
    }
    std::cout << "\\n";"""
    
    new_print_value = """    if (!node.value.empty()) {
        std::cout << " (value: '" << node.value << "')";
    }
    if (!node.op.empty()) {
        std::cout << " (op: '" << node.op << "')";
    }
    std::cout << "\\n";"""
    
    content = content.replace(old_print_value, new_print_value)
    print("✓ Updated AST printer to show operators")
    
    # Write the updated file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ Phase 4 upgrade complete!")
    print("\nNext steps:")
    print("1. Compile: g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
    print("2. Create test_phase4.hvn with function parameters and arithmetic")
    print("3. Run: ./havencc test_phase4.hvn")

if __name__ == "__main__":
    upgrade_phase4()
