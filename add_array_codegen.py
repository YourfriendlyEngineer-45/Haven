#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Update variable_types to track arrays
old_codegen_switch = """        if (node.kind == NodeKind::Program) generate_program(node);
        else if (node.kind == NodeKind::FunctionDecl) generate_function_decl(node);
        else if (node.kind == NodeKind::LetStatement) generate_let_statement(node);
        else if (node.kind == NodeKind::PrintStatement) generate_print_statement(node);
        else if (node.kind == NodeKind::ReturnStatement) generate_return_statement(node);
        else if (node.kind == NodeKind::IfStatement) generate_if_statement(node);
        else if (node.kind == NodeKind::WhileStatement) generate_while_statement(node);
        else if (node.kind == NodeKind::AssignmentStatement) generate_assignment_statement(node);"""

new_codegen_switch = """        if (node.kind == NodeKind::Program) generate_program(node);
        else if (node.kind == NodeKind::FunctionDecl) generate_function_decl(node);
        else if (node.kind == NodeKind::LetStatement) generate_let_statement(node);
        else if (node.kind == NodeKind::PrintStatement) generate_print_statement(node);
        else if (node.kind == NodeKind::ReturnStatement) generate_return_statement(node);
        else if (node.kind == NodeKind::IfStatement) generate_if_statement(node);
        else if (node.kind == NodeKind::WhileStatement) generate_while_statement(node);
        else if (node.kind == NodeKind::AssignmentStatement) generate_assignment_statement(node);
        else if (node.kind == NodeKind::ArrayLiteralExpr) {}  // Handled in let_statement
        else if (node.kind == NodeKind::ArrayAccessExpr) {}  // Handled in expression"""

content = content.replace(old_codegen_switch, new_codegen_switch)

# Update generate_let_statement to handle arrays
old_let = """    void generate_let_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr_type = get_expression_type(node.children[0]);
            variable_types_[node.value] = expr_type;
            std::string c_type = (expr_type == "String") ? "const char*" : "int";
            emit(c_type + " " + node.value + " = " + generate_expression(node.children[0]) + ";");
        }
    }"""

new_let = """    void generate_let_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            int expr_idx = node.children[0];
            const ASTNode& expr = g_ast[expr_idx];
            
            if (expr.kind == NodeKind::ArrayLiteralExpr) {
                // Array initialization
                std::string c_type = (expr.element_type == "String") ? "const char*" : "int";
                std::string array_decl = c_type + " " + node.value + "[] = {";
                for (size_t i = 0; i < expr.children.size(); i++) {
                    if (i > 0) array_decl += ", ";
                    array_decl += generate_expression(expr.children[i]);
                }
                array_decl += "};";
                emit(array_decl);
                variable_types_[node.value] = "Array<" + expr.element_type + ">";
            } else {
                std::string expr_type = get_expression_type(expr_idx);
                variable_types_[node.value] = expr_type;
                std::string c_type = (expr_type == "String") ? "const char*" : "int";
                emit(c_type + " " + node.value + " = " + generate_expression(expr_idx) + ";");
            }
        }
    }"""

content = content.replace(old_let, new_let)

# Update generate_expression to handle arrays
old_gen_expr = """    std::string generate_expression(int node_idx) {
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
    }"""

new_gen_expr = """    std::string generate_expression(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return "0";
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::IntLiteralExpr || node.kind == NodeKind::IdentifierExpr) return node.value;
        if (node.kind == NodeKind::StringLiteralExpr) return node.value;
        if (node.kind == NodeKind::ArrayLiteralExpr) {
            // Should not be called directly, handled in let_statement
            return "0";
        }
        if (node.kind == NodeKind::ArrayAccessExpr) {
            // Bounds-checked array access
            std::string array_name = node.value;
            std::string index_expr = generate_expression(node.children[0]);
            return "array_get(" + array_name + ", " + index_expr + ", sizeof(" + array_name + ") / sizeof(" + array_name + "[0]))";
        }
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
    }"""

content = content.replace(old_gen_expr, new_gen_expr)

# Update get_expression_type to handle arrays
old_get_type = """    std::string get_expression_type(int node_idx) {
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

new_get_type = """    std::string get_expression_type(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return "Int";
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::StringLiteralExpr) return "String";
        if (node.kind == NodeKind::IntLiteralExpr) return "Int";
        if (node.kind == NodeKind::IdentifierExpr) {
            auto it = variable_types_.find(node.value);
            if (it != variable_types_.end()) {
                // If it's an array, return the element type
                if (it->second.find("Array<") == 0) {
                    return it->second.substr(6, it->second.length() - 7);
                }
                return it->second;
            }
        }
        if (node.kind == NodeKind::ArrayAccessExpr) {
            auto it = variable_types_.find(node.value);
            if (it != variable_types_.end() && it->second.find("Array<") == 0) {
                return it->second.substr(6, it->second.length() - 7);
            }
        }
        if (node.kind == NodeKind::BinaryExpr && node.children.size() == 2) {
            std::string left_type = get_expression_type(node.children[0]);
            std::string right_type = get_expression_type(node.children[1]);
            if (left_type == "String" || right_type == "String") return "String";
        }
        return "Int";
    }"""

content = content.replace(old_get_type, new_get_type)

# Add array_get helper to generate_program
old_gen_program = """    void generate_program(const ASTNode& node) {
        emit("#include <stdio.h>"); emit("#include <stdlib.h>"); emit("#include <string.h>"); emit("");
        emit("char* str_concat(const char* a, const char* b) {");
        emit("    size_t len = strlen(a) + strlen(b) + 1;");
        emit("    char* result = (char*)malloc(len);");
        emit("    strcpy(result, a);");
        emit("    strcat(result, b);");
        emit("    return result;");
        emit("}"); emit("");"""

new_gen_program = """    void generate_program(const ASTNode& node) {
        emit("#include <stdio.h>"); emit("#include <stdlib.h>"); emit("#include <string.h>"); emit("");
        emit("char* str_concat(const char* a, const char* b) {");
        emit("    size_t len = strlen(a) + strlen(b) + 1;");
        emit("    char* result = (char*)malloc(len);");
        emit("    strcpy(result, a);");
        emit("    strcat(result, b);");
        emit("    return result;");
        emit("}"); emit("");
        emit("int array_get(int* arr, int index, int size) {");
        emit("    if (index < 0 || index >= size) {");
        emit("        fprintf(stderr, \\"Array index out of bounds: %d (size: %d)\\\\n\\", index, size);");
        emit("        exit(1);");
        emit("    }");
        emit("    return arr[index];");
        emit("}"); emit("");
        emit("const char* array_get_str(const char** arr, int index, int size) {");
        emit("    if (index < 0 || index >= size) {");
        emit("        fprintf(stderr, \\"Array index out of bounds: %d (size: %d)\\\\n\\", index, size);");
        emit("        exit(1);");
        emit("    }");
        emit("    return arr[index];");
        emit("}"); emit("");"""

content = content.replace(old_gen_program, new_gen_program)

# Update ArrayAccessExpr to use the right helper based on type
old_array_access = """        if (node.kind == NodeKind::ArrayAccessExpr) {
            // Bounds-checked array access
            std::string array_name = node.value;
            std::string index_expr = generate_expression(node.children[0]);
            return "array_get(" + array_name + ", " + index_expr + ", sizeof(" + array_name + ") / sizeof(" + array_name + "[0]))";
        }"""

new_array_access = """        if (node.kind == NodeKind::ArrayAccessExpr) {
            // Bounds-checked array access
            std::string array_name = node.value;
            std::string index_expr = generate_expression(node.children[0]);
            std::string elem_type = get_expression_type(node_idx);
            if (elem_type == "String") {
                return "array_get_str(" + array_name + ", " + index_expr + ", sizeof(" + array_name + ") / sizeof(" + array_name + "[0]))";
            } else {
                return "array_get(" + array_name + ", " + index_expr + ", sizeof(" + array_name + ") / sizeof(" + array_name + "[0]))";
            }
        }"""

content = content.replace(old_array_access, new_array_access)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added array code generation with bounds checking")
