#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Fix 1: Add variable_types map to CodeGenerator
old_codegen_private = """    std::stringstream output_; int indent_level_;"""

new_codegen_private = """    std::stringstream output_; int indent_level_;
    std::map<std::string, std::string> variable_types_;"""

content = content.replace(old_codegen_private, new_codegen_private)

# Fix 2: Update generate_let_statement to record the type
old_let = """    void generate_let_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr_type = get_expression_type(node.children[0]);
            std::string c_type = (expr_type == "String") ? "const char*" : "int";
            emit(c_type + " " + node.value + " = " + generate_expression(node.children[0]) + ";");
        }
    }"""

new_let = """    void generate_let_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr_type = get_expression_type(node.children[0]);
            variable_types_[node.value] = expr_type;
            std::string c_type = (expr_type == "String") ? "const char*" : "int";
            emit(c_type + " " + node.value + " = " + generate_expression(node.children[0]) + ";");
        }
    }"""

content = content.replace(old_let, new_let)

# Fix 3: Update get_expression_type to look up variable types
old_get_type = """    std::string get_expression_type(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return "Int";
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::StringLiteralExpr) return "String";
        if (node.kind == NodeKind::IntLiteralExpr) return "Int";
        if (node.kind == NodeKind::BinaryExpr && node.children.size() == 2) {
            std::string left_type = get_expression_type(node.children[0]);
            std::string right_type = get_expression_type(node.children[1]);
            if (left_type == "String" || right_type == "String") return "String";
        }
        return "Int";
    }"""

new_get_type = """    std::string get_expression_type(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return "Int";
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::StringLiteralExpr) return "String";
        if (node.kind == NodeKind::IntLiteralExpr) return "Int";
        if (node.kind == NodeKind::IdentifierExpr) {
            auto it = variable_types_.find(node.value);
            if (it != variable_types_.end()) return it->second;
        }
        if (node.kind == NodeKind::BinaryExpr && node.children.size() == 2) {
            std::string left_type = get_expression_type(node.children[0]);
            std::string right_type = get_expression_type(node.children[1]);
            if (left_type == "String" || right_type == "String") return "String";
        }
        return "Int";
    }"""

content = content.replace(old_get_type, new_get_type)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added variable type tracking to code generator")
