#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Fix: Update generate_let_statement to use the right type
old_let = """    void generate_let_statement(const ASTNode& node) {
        if (!node.children.empty()) emit("int " + node.value + " = " + generate_expression(node.children[0]) + ";");
    }"""

new_let = """    void generate_let_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr_type = get_expression_type(node.children[0]);
            std::string c_type = (expr_type == "String") ? "const char*" : "int";
            emit(c_type + " " + node.value + " = " + generate_expression(node.children[0]) + ";");
        }
    }"""

content = content.replace(old_let, new_let)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Fixed generate_let_statement to use correct types")
