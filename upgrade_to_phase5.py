#!/usr/bin/env python3
"""
Haven Compiler Phase 5 Upgrader
Adds Semantic Analysis: Variable Resolution, Function Checking, and Scope Tracking
"""

import sys
import os

def upgrade_phase5():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Upgrading havencc.cpp to Phase 5...")
    
    # Step 1: Add SymbolInfo struct after ASTNode
    old_struct_end = """    std::string op;
};

// The entire AST is just one flat vector."""
    
    new_struct_end = """    std::string op;
};

// ============================================================================
// SYMBOL TABLE (For Semantic Analysis)
// ============================================================================
enum class SymbolKind {
    Variable,
    Function,
    Parameter
};

struct SymbolInfo {
    SymbolKind kind;
    int line;                    // Where it was declared
    int param_count = 0;         // Only for functions
    bool is_view = false;        // For variables that are views
    bool is_mutable_view = false;
};

// The entire AST is just one flat vector."""
    
    content = content.replace(old_struct_end, new_struct_end)
    print("✓ Added SymbolInfo struct")
    
    # Step 2: Add SemanticAnalyzer class before CapabilityTracker
    semantic_analyzer = """// ============================================================================
// SEMANTIC ANALYZER (Validates the AST before code generation)
// ============================================================================
class SemanticAnalyzer {
public:
    SemanticAnalyzer() : current_scope_(0) {
        // Push global scope
        scope_stack_.push_back({});
    }
    
    void analyze(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
        
        const ASTNode& node = g_ast[node_idx];
        
        switch (node.kind) {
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
        }
        
        // Recursively analyze children
        for (int child_idx : node.children) {
            analyze(child_idx);
        }
        
        // Pop scope when exiting a function
        if (node.kind == NodeKind::FunctionDecl) {
            scope_stack_.pop_back();
            current_scope_--;
        }
    }
    
    bool has_errors() const { return !errors_.empty(); }
    
    void print_errors() const {
        for (const auto& err : errors_) {
            std::cerr << "Semantic Error: " << err << "\\n";
        }
    }

private:
    std::vector<std::map<std::string, SymbolInfo>> scope_stack_;
    int current_scope_;
    std::vector<std::string> errors_;
    
    void handle_function_decl(const ASTNode& node) {
        std::string fn_name = node.value;
        
        // Check if function already exists in global scope
        if (scope_stack_[0].find(fn_name) != scope_stack_[0].end()) {
            errors_.push_back("Function '" + fn_name + "' is already defined.");
            return;
        }
        
        // Count parameters (they are the first N children before body statements)
        int param_count = 0;
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && 
                g_ast[child_idx].kind == NodeKind::IdentifierExpr) {
                param_count++;
            } else {
                break;
            }
        }
        
        // Register function in global scope
        SymbolInfo info;
        info.kind = SymbolKind::Function;
        info.line = 0; // Could track line numbers if needed
        info.param_count = param_count;
        scope_stack_[0][fn_name] = info;
        
        // Push new scope for function body
        scope_stack_.push_back({});
        current_scope_++;
        
        // Register parameters in new scope
        for (int i = 0; i < param_count; i++) {
            int param_idx = node.children[i];
            if (param_idx < static_cast<int>(g_ast.size())) {
                const ASTNode& param_node = g_ast[param_idx];
                SymbolInfo param_info;
                param_info.kind = SymbolKind::Parameter;
                param_info.line = 0;
                scope_stack_[current_scope_][param_node.value] = param_info;
            }
        }
    }
    
    void handle_let_statement(const ASTNode& node) {
        std::string var_name = node.value;
        
        // Check if variable already exists in current scope
        if (scope_stack_[current_scope_].find(var_name) != scope_stack_[current_scope_].end()) {
            errors_.push_back("Variable '" + var_name + "' is already declared in this scope.");
            return;
        }
        
        // Register variable in current scope
        SymbolInfo info;
        info.kind = SymbolKind::Variable;
        info.line = 0;
        info.is_view = node.is_view;
        info.is_mutable_view = node.is_mutable_view;
        scope_stack_[current_scope_][var_name] = info;
    }
    
    void handle_identifier(const ASTNode& node) {
        std::string var_name = node.value;
        
        // Look up in scope stack (innermost first)
        bool found = false;
        for (int i = current_scope_; i >= 0; i--) {
            if (scope_stack_[i].find(var_name) != scope_stack_[i].end()) {
                found = true;
                break;
            }
        }
        
        if (!found) {
            errors_.push_back("Variable '" + var_name + "' is used but was never declared.");
        }
    }
    
    void handle_call(const ASTNode& node) {
        std::string fn_name = node.value;
        
        // Look up function in scope stack
        bool found = false;
        int expected_params = 0;
        
        for (int i = current_scope_; i >= 0; i--) {
            auto it = scope_stack_[i].find(fn_name);
            if (it != scope_stack_[i].end()) {
                if (it->second.kind == SymbolKind::Function) {
                    found = true;
                    expected_params = it->second.param_count;
                } else {
                    errors_.push_back("'" + fn_name + "' is not a function.");
                    return;
                }
                break;
            }
        }
        
        if (!found) {
            errors_.push_back("Function '" + fn_name + "' is called but was never defined.");
            return;
        }
        
        // Check argument count
        int actual_args = static_cast<int>(node.children.size());
        if (actual_args != expected_params) {
            errors_.push_back("Function '" + fn_name + "' expects " + 
                            std::to_string(expected_params) + " argument(s) but was called with " +
                            std::to_string(actual_args) + ".");
        }
    }
};

"""
    
    # Insert before CapabilityTracker
    insert_marker = "// ============================================================================\n// 5. CAPABILITY TRACKER"
    if insert_marker in content:
        content = content.replace(insert_marker, semantic_analyzer + insert_marker)
        print("✓ Added SemanticAnalyzer class")
    else:
        print("Warning: Could not find insertion point for SemanticAnalyzer")
    
    # Step 3: Wire up SemanticAnalyzer in main()
    old_main_phase3 = """    // Phase 3: Capability Tracking (Memory Safety Enforcement)
    CapabilityTracker tracker;
    tracker.track(root_idx);"""
    
    new_main_phase3 = """    // Phase 3: Semantic Analysis (Variable & Function Resolution)
    SemanticAnalyzer analyzer;
    analyzer.analyze(root_idx);
    
    if (analyzer.has_errors()) {
        std::cerr << "\\n=== Semantic Errors Detected ===\\n";
        analyzer.print_errors();
        std::cerr << "================================\\n";
        return 1;
    }

    // Phase 4: Capability Tracking (Memory Safety Enforcement)
    CapabilityTracker tracker;
    tracker.track(root_idx);"""
    
    content = content.replace(old_main_phase3, new_main_phase3)
    print("✓ Wired up SemanticAnalyzer in main()")
    
    # Step 4: Update success message
    old_success = """    std::cout << "=== Haven Compiler (Phase 3) ===\\n";"""
    new_success = """    std::cout << "=== Haven Compiler (Phase 5) ===\\n";"""
    content = content.replace(old_success, new_success)
    
    old_semantics = """    std::cout << "Memory Safety: VERIFIED ✓\\n\\n";"""
    new_semantics = """    std::cout << "Semantics: VERIFIED ✓\\n";
    std::cout << "Memory Safety: VERIFIED ✓\\n\\n";"""
    content = content.replace(old_semantics, new_semantics)
    print("✓ Updated success message")
    
    # Write the updated file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ Phase 5 upgrade complete!")
    print("\nNext steps:")
    print("1. Compile: g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
    print("2. Test valid code: ./havencc test_phase4.hvn")
    print("3. Test undefined variable: ./havencc test_undefined.hvn")
    print("4. Test wrong arg count: ./havencc test_wrong_args.hvn")

if __name__ == "__main__":
    upgrade_phase5()
