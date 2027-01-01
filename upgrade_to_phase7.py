#!/usr/bin/env python3
import sys
import os

def upgrade_phase7():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Upgrading havencc.cpp to Phase 7...")
    
    # Add new tokens
    old_tokens = """    KeywordReturn,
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
    
    new_tokens = """    KeywordReturn,
    KeywordIf,
    KeywordElse,
    KeywordWhile,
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
    Slash,
    GreaterThan,
    LessThan,
    GreaterEqual,
    LessEqual,
    EqualEqual,
    NotEqual
};"""
    
    content = content.replace(old_tokens, new_tokens)
    print("✓ Added control flow tokens")
    
    # Add keyword recognition
    old_keywords = """        else if (text == "return") tok.kind = TokenKind::KeywordReturn;"""
    
    new_keywords = """        else if (text == "return") tok.kind = TokenKind::KeywordReturn;
        else if (text == "if") tok.kind = TokenKind::KeywordIf;
        else if (text == "else") tok.kind = TokenKind::KeywordElse;
        else if (text == "while") tok.kind = TokenKind::KeywordWhile;"""
    
    content = content.replace(old_keywords, new_keywords)
    print("✓ Added keyword recognition")
    
    # Update lexer for comparison operators
    old_lexer_switch = """                case '/': tok.kind = TokenKind::Slash; tok.text = "/"; break;
                default:"""
    
    new_lexer_switch = """                case '/': tok.kind = TokenKind::Slash; tok.text = "/"; break;
                case '>':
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
                default:"""
    
    content = content.replace(old_lexer_switch, new_lexer_switch)
    
    old_equals = """                case '=': tok.kind = TokenKind::Equals; tok.text = "="; break;"""
    
    new_equals = """                case '=':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::EqualEqual;
                        tok.text = "==";
                    } else {
                        tok.kind = TokenKind::Equals;
                        tok.text = "=";
                    }
                    break;"""
    
    content = content.replace(old_equals, new_equals)
    print("✓ Added comparison operator tokenization")
    
    # Add new NodeKind types
    old_nodekind = """    ReturnStatement,
    IdentifierExpr,"""
    
    new_nodekind = """    ReturnStatement,
    IfStatement,
    WhileStatement,
    AssignmentStatement,
    IdentifierExpr,"""
    
    content = content.replace(old_nodekind, new_nodekind)
    print("✓ Added new node types")
    
    # Update SymbolInfo
    old_symbol_info = """struct SymbolInfo {
    SymbolKind kind;
    int line;
    int param_count = 0;
    bool is_view = false;
    bool is_mutable_view = false;
};"""
    
    new_symbol_info = """struct SymbolInfo {
    SymbolKind kind;
    int line;
    int param_count = 0;
    bool is_view = false;
    bool is_mutable_view = false;
    bool is_mutable = false;
};"""
    
    content = content.replace(old_symbol_info, new_symbol_info)
    print("✓ Updated SymbolInfo")
    
    # Update handle_let_statement
    old_handle_let = """    void handle_let_statement(const ASTNode& node) {
        std::string var_name = node.value;
        
        if (scope_stack_[current_scope_].find(var_name) != scope_stack_[current_scope_].end()) {
            errors_.push_back("Variable '" + var_name + "' is already declared in this scope.");
            return;
        }
        
        SymbolInfo info;
        info.kind = SymbolKind::Variable;
        info.line = 0;
        info.is_view = node.is_view;
        info.is_mutable_view = node.is_mutable_view;
        scope_stack_[current_scope_][var_name] = info;
    }"""
    
    new_handle_let = """    void handle_let_statement(const ASTNode& node) {
        std::string var_name = node.value;
        
        if (scope_stack_[current_scope_].find(var_name) != scope_stack_[current_scope_].end()) {
            errors_.push_back("Variable '" + var_name + "' is already declared in this scope.");
            return;
        }
        
        SymbolInfo info;
        info.kind = SymbolKind::Variable;
        info.line = 0;
        info.is_view = node.is_view;
        info.is_mutable_view = node.is_mutable_view;
        info.is_mutable = node.is_mutable;
        scope_stack_[current_scope_][var_name] = info;
    }"""
    
    content = content.replace(old_handle_let, new_handle_let)
    
    # Add handle_assignment
    old_handle_call = """    void handle_call(const ASTNode& node) {"""
    
    new_handle_assignment = """    void handle_assignment(const ASTNode& node) {
        std::string var_name = node.value;
        bool found = false;
        bool is_mutable = false;
        
        for (int i = current_scope_; i >= 0; i--) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end()) {
                found = true;
                is_mutable = it->second.is_mutable;
                break;
            }
        }
        
        if (!found) {
            errors_.push_back("Variable '" + var_name + "' is assigned but was never declared.");
            return;
        }
        
        if (!is_mutable) {
            errors_.push_back("Variable '" + var_name + "' is immutable. Use 'let mut' to declare mutable variables.");
        }
    }
    
    void handle_call(const ASTNode& node) {"""
    
    content = content.replace(old_handle_call, new_handle_assignment)
    print("✓ Added assignment validation")
    
    # Update analyze switch
    old_analyze_switch = """        switch (node.kind) {
            case NodeKind::FunctionDecl:
                handle_function_decl(node);
                break;
            case NodeKind::LetStatement:
                handle_let_statement(node);
                break;
            case NodeKind::IdentifierExpr:
                handle_identifier(node);
                break;
            case NodeKind::CallExpr:
                handle_call(node);
                break;
            default:
                break;
        }"""
    
    new_analyze_switch = """        switch (node.kind) {
            case NodeKind::FunctionDecl:
                handle_function_decl(node);
                break;
            case NodeKind::LetStatement:
                handle_let_statement(node);
                break;
            case NodeKind::AssignmentStatement:
                handle_assignment(node);
                break;
            case NodeKind::IdentifierExpr:
                handle_identifier(node);
                break;
            case NodeKind::CallExpr:
                handle_call(node);
                break;
            default:
                break;
        }"""
    
    content = content.replace(old_analyze_switch, new_analyze_switch)
    print("✓ Updated semantic analyzer")
    
    # Update ASTNode
    old_astnode = """    std::string op;
};"""
    
    new_astnode = """    std::string op;
    bool is_mutable = false;
};"""
    
    content = content.replace(old_astnode, new_astnode)
    
    # Update make_node signature
    old_make_node_sig = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false, std::string op = "") {"""
    
    new_make_node_sig = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false, std::string op = "", bool is_mutable = false) {"""
    
    content = content.replace(old_make_node_sig, new_make_node_sig)
    
    old_make_node_body = """    node.op = op;
    g_ast.push_back(node);"""
    
    new_make_node_body = """    node.op = op;
    node.is_mutable = is_mutable;
    g_ast.push_back(node);"""
    
    content = content.replace(old_make_node_body, new_make_node_body)
    print("✓ Updated ASTNode and make_node")
    
    # Update parse_let_statement
    old_parse_let = """    int parse_let_statement() {
        consume();
        expect(TokenKind::Identifier, "Expected variable name after 'let'");
        std::string var_name = tokens_[current_ - 1].text;
        
        expect(TokenKind::Equals, "Expected '=' after variable name");
        
        bool is_view = false;
        bool is_mutable_view = false;
        
        if (peek().kind == TokenKind::Ampersand) {
            consume();
            is_view = true;
            
            if (peek().kind == TokenKind::KeywordMut) {
                consume();
                is_mutable_view = true;
            }
        }
        
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after let statement");
        
        return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view);
    }"""
    
    new_parse_let = """    int parse_let_statement() {
        consume();
        
        bool is_mutable = false;
        if (peek().kind == TokenKind::KeywordMut) {
            consume();
            is_mutable = true;
        }
        
        expect(TokenKind::Identifier, "Expected variable name after 'let'");
        std::string var_name = tokens_[current_ - 1].text;
        
        expect(TokenKind::Equals, "Expected '=' after variable name");
        
        bool is_view = false;
        bool is_mutable_view = false;
        
        if (peek().kind == TokenKind::Ampersand) {
            consume();
            is_view = true;
            
            if (peek().kind == TokenKind::KeywordMut) {
                consume();
                is_mutable_view = true;
            }
        }
        
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after let statement");
        
        return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view, "", is_mutable);
    }"""
    
    content = content.replace(old_parse_let, new_parse_let)
    print("✓ Updated parse_let_statement")
    
    # Update parse_statement
    old_parse_stmt = """    int parse_statement() {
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
    }"""
    
    new_parse_stmt = """    int parse_statement() {
        if (peek().kind == TokenKind::KeywordLet) {
            return parse_let_statement();
        } else if (peek().kind == TokenKind::KeywordPrint) {
            return parse_print_statement();
        } else if (peek().kind == TokenKind::KeywordReturn) {
            return parse_return_statement();
        } else if (peek().kind == TokenKind::KeywordIf) {
            return parse_if_statement();
        } else if (peek().kind == TokenKind::KeywordWhile) {
            return parse_while_statement();
        } else if (peek().kind == TokenKind::Identifier) {
            size_t saved_pos = current_;
            std::string name = consume().text;
            
            if (peek().kind == TokenKind::Equals) {
                consume();
                int expr_idx = parse_expression();
                expect(TokenKind::Semicolon, "Expected ';' after assignment");
                return make_node(NodeKind::AssignmentStatement, name, {expr_idx});
            } else {
                current_ = saved_pos;
                int expr_idx = parse_expression();
                expect(TokenKind::Semicolon, "Expected ';' after expression statement");
                return expr_idx;
            }
        } else {
            std::cerr << "Parser Error: Unknown statement at line " << peek().line << "\\n";
            exit(1);
        }
    }"""
    
    content = content.replace(old_parse_stmt, new_parse_stmt)
    print("✓ Updated parse_statement")
    
    # Add parse_if_statement and parse_while_statement
    old_parse_return = """    int parse_return_statement() {
        consume();
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after return statement");
        return make_node(NodeKind::ReturnStatement, "return", {expr_idx});
    }"""
    
    new_parse_return = """    int parse_return_statement() {
        consume();
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after return statement");
        return make_node(NodeKind::ReturnStatement, "return", {expr_idx});
    }
    
    int parse_if_statement() {
        consume();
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
            consume();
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
    
    int parse_while_statement() {
        consume();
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
    }"""
    
    content = content.replace(old_parse_return, new_parse_return)
    print("✓ Added parse_if_statement and parse_while_statement")
    
    # Update parse_expression
    old_parse_expr = """    int parse_expression() {
        return parse_addition();
    }"""
    
    new_parse_expr = """    int parse_expression() {
        return parse_comparison();
    }
    
    int parse_comparison() {
        int left = parse_addition();
        
        while (peek().kind == TokenKind::GreaterThan || 
               peek().kind == TokenKind::LessThan ||
               peek().kind == TokenKind::GreaterEqual ||
               peek().kind == TokenKind::LessEqual ||
               peek().kind == TokenKind::EqualEqual ||
               peek().kind == TokenKind::NotEqual) {
            std::string op = consume().text;
            int right = parse_addition();
            left = make_node(NodeKind::BinaryExpr, "", {left, right}, false, false, op);
        }
        
        return left;
    }"""
    
    content = content.replace(old_parse_expr, new_parse_expr)
    print("✓ Added comparison operator parsing")
    
    # Update print_ast_node
    old_print_switch = """        case NodeKind::ReturnStatement: kind_str = "ReturnStatement"; break;
        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;"""
    
    new_print_switch = """        case NodeKind::ReturnStatement: kind_str = "ReturnStatement"; break;
        case NodeKind::IfStatement: kind_str = "IfStatement"; break;
        case NodeKind::WhileStatement: kind_str = "WhileStatement"; break;
        case NodeKind::AssignmentStatement: kind_str = "AssignmentStatement"; break;
        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;"""
    
    content = content.replace(old_print_switch, new_print_switch)
    print("✓ Updated AST printer")
    
    # Update CodeGenerator switch
    old_codegen_switch = """            case NodeKind::ReturnStatement:
                generate_return_statement(node);
                break;
            default:
                break;"""
    
    new_codegen_switch = """            case NodeKind::ReturnStatement:
                generate_return_statement(node);
                break;
            case NodeKind::IfStatement:
                generate_if_statement(node);
                break;
            case NodeKind::WhileStatement:
                generate_while_statement(node);
                break;
            case NodeKind::AssignmentStatement:
                generate_assignment_statement(node);
                break;
            default:
                break;"""
    
    content = content.replace(old_codegen_switch, new_codegen_switch)
    
    # Add code generation methods
    old_generate_return = """    void generate_return_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr = generate_expression(node.children[0]);
            emit("return " + expr + ";");
        }
    }"""
    
    new_generate_return = """    void generate_return_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr = generate_expression(node.children[0]);
            emit("return " + expr + ";");
        }
    }
    
    void generate_if_statement(const ASTNode& node) {
        if (node.children.empty()) return;
        
        std::string condition = generate_expression(node.children[0]);
        emit("if (" + condition + ") {");
        indent_level_++;
        
        size_t i = 1;
        while (i < node.children.size()) {
            int child_idx = node.children[i];
            if (child_idx < static_cast<int>(g_ast.size()) &&
                g_ast[child_idx].kind == NodeKind::IfStatement &&
                g_ast[child_idx].value == "else") {
                break;
            }
            generate(child_idx);
            i++;
        }
        
        indent_level_--;
        
        if (i < node.children.size()) {
            emit("} else {");
            indent_level_++;
            for (size_t j = i + 1; j < node.children.size(); j++) {
                generate(node.children[j]);
            }
            indent_level_--;
        }
        
        emit("}");
    }
    
    void generate_while_statement(const ASTNode& node) {
        if (node.children.empty()) return;
        
        std::string condition = generate_expression(node.children[0]);
        emit("while (" + condition + ") {");
        indent_level_++;
        
        for (size_t i = 1; i < node.children.size(); i++) {
            generate(node.children[i]);
        }
        
        indent_level_--;
        emit("}");
    }
    
    void generate_assignment_statement(const ASTNode& node) {
        std::string var_name = node.value;
        if (!node.children.empty()) {
            std::string expr = generate_expression(node.children[0]);
            emit(var_name + " = " + expr + ";");
        }
    }"""
    
    content = content.replace(old_generate_return, new_generate_return)
    print("✓ Added control flow code generation")
    
    # Update version
    old_version = """    std::cout << "=== Haven Compiler (Phase 6) ===\\n";"""
    new_version = """    std::cout << "=== Haven Compiler (Phase 7) ===\\n";"""
    content = content.replace(old_version, new_version)
    print("✓ Updated version message")
    
    # Write file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\\n✅ Phase 7 upgrade complete!")
    print("\\nNext steps:")
    print("1. Compile: g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
    print("2. Test: ./havencc test_control_flow.hvn")
    print("3. Run: ./test_control_flow")

if __name__ == "__main__":
    upgrade_phase7()
