#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Update SymbolInfo to track array info
old_symbol = """struct SymbolInfo {
    SymbolKind kind; int line; int param_count = 0;
    bool is_view = false; bool is_mutable_view = false; bool is_mutable = false;
};"""

new_symbol = """struct SymbolInfo {
    SymbolKind kind; int line; int param_count = 0;
    bool is_view = false; bool is_mutable_view = false; bool is_mutable = false;
    bool is_array = false;
    std::string element_type = "Int";
    int array_size = 0;
};"""

content = content.replace(old_symbol, new_symbol)

# Update handle_let_statement to track arrays
old_handle_let = """    void handle_let_statement(const ASTNode& node) {
        std::string var_name = node.value;
        if (scope_stack_[current_scope_].find(var_name) != scope_stack_[current_scope_].end()) {
            errors_.push_back("Variable '" + var_name + "' is already declared in this scope."); return;
        }
        SymbolInfo info; info.kind = SymbolKind::Variable; info.line = 0;
        info.is_view = node.is_view; info.is_mutable_view = node.is_mutable_view; info.is_mutable = node.is_mutable;
        scope_stack_[current_scope_][var_name] = info;
    }"""

new_handle_let = """    void handle_let_statement(const ASTNode& node) {
        std::string var_name = node.value;
        if (scope_stack_[current_scope_].find(var_name) != scope_stack_[current_scope_].end()) {
            errors_.push_back("Variable '" + var_name + "' is already declared in this scope."); return;
        }
        SymbolInfo info; info.kind = SymbolKind::Variable; info.line = 0;
        info.is_view = node.is_view; info.is_mutable_view = node.is_mutable_view; info.is_mutable = node.is_mutable;
        
        // Check if initializing with array
        if (!node.children.empty()) {
            int expr_idx = node.children[0];
            if (expr_idx < static_cast<int>(g_ast.size())) {
                const ASTNode& expr = g_ast[expr_idx];
                if (expr.kind == NodeKind::ArrayLiteralExpr) {
                    info.is_array = true;
                    info.element_type = expr.element_type;
                    info.array_size = static_cast<int>(expr.children.size());
                }
            }
        }
        
        scope_stack_[current_scope_][var_name] = info;
    }"""

content = content.replace(old_handle_let, new_handle_let)

# Add handle_array_access to semantic analyzer
old_handle_call = """    void handle_call(const ASTNode& node) {"""

new_handle_call = """    void handle_array_access(const ASTNode& node) {
        std::string var_name = node.value;
        bool found = false;
        bool is_array = false;
        
        for (int i = current_scope_; i >= 0; i--) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end()) {
                found = true;
                is_array = it->second.is_array;
                break;
            }
        }
        
        if (!found) {
            errors_.push_back("Variable '" + var_name + "' is used but was never declared.");
            return;
        }
        
        if (!is_array) {
            errors_.push_back("Variable '" + var_name + "' is not an array.");
        }
    }
    
    void handle_call(const ASTNode& node) {"""

content = content.replace(old_handle_call, new_handle_call)

# Update analyze switch to handle ArrayAccessExpr
old_analyze_switch = """        if (node.kind == NodeKind::FunctionDecl) handle_function_decl(node);
        else if (node.kind == NodeKind::LetStatement) handle_let_statement(node);
        else if (node.kind == NodeKind::AssignmentStatement) handle_assignment(node);
        else if (node.kind == NodeKind::IdentifierExpr) handle_identifier(node);
        else if (node.kind == NodeKind::CallExpr) handle_call(node);"""

new_analyze_switch = """        if (node.kind == NodeKind::FunctionDecl) handle_function_decl(node);
        else if (node.kind == NodeKind::LetStatement) handle_let_statement(node);
        else if (node.kind == NodeKind::AssignmentStatement) handle_assignment(node);
        else if (node.kind == NodeKind::IdentifierExpr) handle_identifier(node);
        else if (node.kind == NodeKind::ArrayAccessExpr) handle_array_access(node);
        else if (node.kind == NodeKind::CallExpr) handle_call(node);"""

content = content.replace(old_analyze_switch, new_analyze_switch)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added array tracking to semantic analyzer")
