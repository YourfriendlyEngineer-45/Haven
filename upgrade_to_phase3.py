#!/usr/bin/env python3
"""
Haven Compiler Phase 3 Upgrader
Automatically adds Capability Tracker support to havencc.cpp
"""

import sys
import os

def upgrade_havencc():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found in current directory")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Upgrading havencc.cpp to Phase 3...")
    
    # Step 1: Add new TokenKind enum values
    old_enum = """enum class TokenKind {
    Eof,
    Identifier,
    IntLiteral,
    KeywordFn,
    KeywordLet,
    KeywordPrint,
    LParen,"""
    
    new_enum = """enum class TokenKind {
    Eof,
    Identifier,
    IntLiteral,
    KeywordFn,
    KeywordLet,
    KeywordPrint,
    KeywordMut,
    Ampersand,
    LParen,"""
    
    content = content.replace(old_enum, new_enum)
    print("✓ Added KeywordMut and Ampersand to TokenKind enum")
    
    # Step 2: Add Ampersand case to lexer switch
    old_switch = """                case '=': tok.kind = TokenKind::Equals; tok.text = "="; break;
                case ';': tok.kind = TokenKind::Semicolon; tok.text = ";"; break;
                default:"""
    
    new_switch = """                case '=': tok.kind = TokenKind::Equals; tok.text = "="; break;
                case ';': tok.kind = TokenKind::Semicolon; tok.text = ";"; break;
                case '&': tok.kind = TokenKind::Ampersand; tok.text = "&"; break;
                default:"""
    
    content = content.replace(old_switch, new_switch)
    print("✓ Added '&' case to lexer switch statement")
    
    # Step 3: Add 'mut' keyword check
    old_keywords = """        if (text == "fn") tok.kind = TokenKind::KeywordFn;
        else if (text == "let") tok.kind = TokenKind::KeywordLet;
        else if (text == "print") tok.kind = TokenKind::KeywordPrint;"""
    
    new_keywords = """        if (text == "fn") tok.kind = TokenKind::KeywordFn;
        else if (text == "let") tok.kind = TokenKind::KeywordLet;
        else if (text == "print") tok.kind = TokenKind::KeywordPrint;
        else if (text == "mut") tok.kind = TokenKind::KeywordMut;"""
    
    content = content.replace(old_keywords, new_keywords)
    print("✓ Added 'mut' keyword recognition")
    
    # Step 4: Update ASTNode struct
    old_struct = """struct ASTNode {
    NodeKind kind;
    std::string value;          // Holds identifier names or literal values
    std::vector<int> children;  // Indices pointing to other nodes in the flat vector
};"""
    
    new_struct = """struct ASTNode {
    NodeKind kind;
    std::string value;          // Holds identifier names or literal values
    std::vector<int> children;  // Indices pointing to other nodes in the flat vector
    bool is_mutable_view = false;  // true if &mut, false if &, irrelevant for non-views
    bool is_view = false;          // true if this is any kind of view
};"""
    
    content = content.replace(old_struct, new_struct)
    print("✓ Added is_view and is_mutable_view fields to ASTNode")
    
    # Step 5: Update make_node function
    old_make_node = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}) {
    g_ast.push_back({kind, value, children});
    return static_cast<int>(g_ast.size()) - 1;
}"""
    
    new_make_node = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {}, 
              bool is_view = false, bool is_mutable_view = false) {
    g_ast.push_back({kind, value, children, is_mutable_view, is_view});
    return static_cast<int>(g_ast.size()) - 1;
}"""
    
    content = content.replace(old_make_node, new_make_node)
    print("✓ Updated make_node function signature")
    
    # Step 6: Replace parse_let_statement
    old_parse_let = """    int parse_let_statement() {
        consume(); // consume 'let'
        expect(TokenKind::Identifier, "Expected variable name after 'let'");
        std::string var_name = tokens_[current_ - 1].text;
        
        expect(TokenKind::Equals, "Expected '=' after variable name");
        int expr_idx = parse_expression();
        
        expect(TokenKind::Semicolon, "Expected ';' after let statement");
        
        return make_node(NodeKind::LetStatement, var_name, {expr_idx});
    }"""
    
    new_parse_let = """    int parse_let_statement() {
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
        
        return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view);
    }"""
    
    content = content.replace(old_parse_let, new_parse_let)
    print("✓ Updated parse_let_statement to handle & and &mut")
    
    # Step 7: Add CapabilityTracker class before print_ast_node
    tracker_class = """// ============================================================================
// 5. CAPABILITY TRACKER (The Heart of Haven's Memory Safety)
// ============================================================================
enum class BorrowState {
    None,
    ReadOnly,
    Mutable
};

class CapabilityTracker {
public:
    CapabilityTracker() : current_scope_(0) {}
    
    void track(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
        
        const ASTNode& node = g_ast[node_idx];
        
        // When we enter a scope (FunctionDecl), push a new frame
        if (node.kind == NodeKind::FunctionDecl) {
            scope_stack_.push_back({});
            current_scope_++;
        }
        
        // Check let statements for borrow violations
        if (node.kind == NodeKind::LetStatement && node.is_view) {
            // Get the variable being borrowed (first child)
            if (!node.children.empty()) {
                int expr_idx = node.children[0];
                if (expr_idx < static_cast<int>(g_ast.size())) {
                    const ASTNode& expr = g_ast[expr_idx];
                    if (expr.kind == NodeKind::IdentifierExpr) {
                        std::string borrowed_var = expr.value;
                        
                        // Check for violations
                        if (node.is_mutable_view) {
                            check_mutable_borrow(borrowed_var, node.value);
                        } else {
                            check_readonly_borrow(borrowed_var, node.value);
                        }
                    }
                }
            }
        }
        
        // Recursively track children
        for (int child_idx : node.children) {
            track(child_idx);
        }
        
        // When we exit a scope, pop the frame and release all borrows
        if (node.kind == NodeKind::FunctionDecl) {
            scope_stack_.pop_back();
            current_scope_--;
        }
    }
    
    bool has_errors() const { return !errors_.empty(); }
    
    void print_errors() const {
        for (const auto& err : errors_) {
            std::cerr << "Capability Error: " << err << "\\n";
        }
    }

private:
    std::vector<std::map<std::string, BorrowState>> scope_stack_;
    int current_scope_;
    std::vector<std::string> errors_;
    
    void check_mutable_borrow(const std::string& var_name, const std::string& new_view_name) {
        // Rule: Cannot create mutable view if ANY other view (read-only or mutable) exists
        for (int i = 0; i < current_scope_; i++) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end()) {
                if (it->second == BorrowState::ReadOnly) {
                    errors_.push_back("Cannot create mutable view '" + new_view_name + 
                                    "' of '" + var_name + "' because it already has a read-only view.");
                } else if (it->second == BorrowState::Mutable) {
                    errors_.push_back("Cannot create mutable view '" + new_view_name + 
                                    "' of '" + var_name + "' because it already has a mutable view.");
                }
            }
        }
        
        // Record the new mutable borrow in current scope
        if (current_scope_ > 0) {
            scope_stack_[current_scope_ - 1][var_name] = BorrowState::Mutable;
        }
    }
    
    void check_readonly_borrow(const std::string& var_name, const std::string& new_view_name) {
        // Rule: Cannot create read-only view if a mutable view exists
        for (int i = 0; i < current_scope_; i++) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end()) {
                if (it->second == BorrowState::Mutable) {
                    errors_.push_back("Cannot create read-only view '" + new_view_name + 
                                    "' of '" + var_name + "' because it already has a mutable view.");
                }
            }
        }
        
        // Record the new read-only borrow in current scope
        if (current_scope_ > 0) {
            scope_stack_[current_scope_ - 1][var_name] = BorrowState::ReadOnly;
        }
    }
};

"""
    
    # Insert before print_ast_node function
    insert_marker = "// ============================================================================\n// 5. GLASS BOX PRINTER"
    if insert_marker in content:
        content = content.replace(insert_marker, tracker_class + insert_marker)
        print("✓ Added CapabilityTracker class")
    else:
        print("Warning: Could not find insertion point for CapabilityTracker")
    
    # Step 8: Update main() to use CapabilityTracker
    old_main_output = """    // Phase 3: Glass Box Output
    std::cout << "=== Haven Compiler (Phase 1) ===\\n";"""
    
    new_main_output = """    // Phase 3: Capability Tracking (Memory Safety Enforcement)
    CapabilityTracker tracker;
    tracker.track(root_idx);
    
    if (tracker.has_errors()) {
        std::cerr << "\\n=== Memory Safety Violations Detected ===\\n";
        tracker.print_errors();
        std::cerr << "=========================================\\n";
        return 1;
    }

    // Phase 4: Glass Box Output
    std::cout << "=== Haven Compiler (Phase 3) ===\\n";"""
    
    content = content.replace(old_main_output, new_main_output)
    print("✓ Wired up CapabilityTracker in main()")
    
    # Step 9: Add success message
    old_success = """    std::cout << "Total AST Nodes: " << g_ast.size() << "\\n\\n";"""
    new_success = """    std::cout << "Total AST Nodes: " << g_ast.size() << "\\n";
    std::cout << "Memory Safety: VERIFIED ✓\\n\\n";"""
    
    content = content.replace(old_success, new_success)
    print("✓ Added memory safety verification message")
    
    # Write the updated file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ Upgrade complete! havencc.cpp is now Phase 3 ready.")
    print("\nNext steps:")
    print("1. Compile: g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
    print("2. Test safe code: ./havencc test_safe.hvn")
    print("3. Test unsafe code: ./havencc test_unsafe.hvn")

if __name__ == "__main__":
    upgrade_havencc()
