#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Add str_concat helper and update generate_program
old_gen_program = """    void generate_program(const ASTNode& node) {
        emit("#include <stdio.h>"); emit("#include <stdlib.h>"); emit("");
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::FunctionDecl) forward_declare_function(g_ast[child_idx]);
        }
        emit("");
        for (int child_idx : node.children) generate(child_idx);
    }"""

new_gen_program = """    void generate_program(const ASTNode& node) {
        emit("#include <stdio.h>"); emit("#include <stdlib.h>"); emit("#include <string.h>"); emit("");
        emit("char* str_concat(const char* a, const char* b) {");
        emit("    size_t len = strlen(a) + strlen(b) + 1;");
        emit("    char* result = (char*)malloc(len);");
        emit("    strcpy(result, a);");
        emit("    strcat(result, b);");
        emit("    return result;");
        emit("}"); emit("");
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::FunctionDecl) forward_declare_function(g_ast[child_idx]);
        }
        emit("");
        for (int child_idx : node.children) generate(child_idx);
    }"""

content = content.replace(old_gen_program, new_gen_program)

# Update generate_print_statement to handle strings
old_print = """    void generate_print_statement(const ASTNode& node) {
        if (!node.children.empty()) emit("printf(\\"%d\\\\n\\", " + generate_expression(node.children[0]) + ");");
    }"""

new_print = """    void generate_print_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            int expr_idx = node.children[0];
            std::string expr_type = get_expression_type(expr_idx);
            std::string expr_code = generate_expression(expr_idx);
            if (expr_type == "String") {
                emit("printf(\\"%s\\\\n\\", " + expr_code + ");");
            } else {
                emit("printf(\\"%d\\\\n\\", " + expr_code + ");");
            }
        }
    }"""

content = content.replace(old_print, new_print)

# Update generate_expression to handle StringLiteralExpr
old_gen_expr = """    std::string generate_expression(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return "0";
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::IntLiteralExpr || node.kind == NodeKind::IdentifierExpr) return node.value;
        if (node.kind == NodeKind::BinaryExpr && node.children.size() == 2) {
            return "(" + generate_expression(node.children[0]) + " " + node.op + " " + generate_expression(node.children[1]) + ")";
        }
        if (node.kind == NodeKind::CallExpr) {
            std::string args;
            for (size_t i = 0; i < node.children.size(); i++) { if (i > 0) args += ", "; args += generate_expression(node.children[i]); }
            return node.value + "(" + args + ")";
        }
        return "0";
    }"""

new_gen_expr = """    std::string generate_expression(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return "0";
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::IntLiteralExpr || node.kind == NodeKind::IdentifierExpr) return node.value;
        if (node.kind == NodeKind::StringLiteralExpr) return node.value;
        if (node.kind == NodeKind::BinaryExpr && node.children.size() == 2) {
            std::string left_type = get_expression_type(node.children[0]);
            std::string right_type = get_expression_type(node.children[1]);
            if (node.op == "+" && (left_type == "String" || right_type == "String")) {
                return "str_concat(" + generate_expression(node.children[0]) + ", " + generate_expression(node.children[1]) + ")";
            }
            return "(" + generate_expression(node.children[0]) + " " + node.op + " " + generate_expression(node.children[1]) + ")";
        }
        if (node.kind == NodeKind::CallExpr) {
            std::string args;
            for (size_t i = 0; i < node.children.size(); i++) { if (i > 0) args += ", "; args += generate_expression(node.children[i]); }
            return node.value + "(" + args + ")";
        }
        return "0";
    }
    std::string get_expression_type(int node_idx) {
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

content = content.replace(old_gen_expr, new_gen_expr)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added string support to code generator")
