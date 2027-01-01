#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

old_gen_if = """    void generate_if_statement(const ASTNode& node) {
        if (node.children.empty()) return;
        emit("if (" + generate_expression(node.children[0]) + ") {"); indent_level_++;
        size_t i = 1;
        while (i < node.children.size()) {
            int child_idx = node.children[i];
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::IfStatement && g_ast[child_idx].value == "else") break;
            generate(child_idx); i++;
        }
        indent_level_--;
        if (i < node.children.size()) {
            emit("} else {"); indent_level_++;
            for (size_t j = i + 1; j < node.children.size(); j++) generate(node.children[j]);
            indent_level_--;
        }
        emit("}");
    }"""

new_gen_if = """    void generate_if_statement(const ASTNode& node) {
        if (node.children.empty()) return;
        emit("if (" + generate_expression(node.children[0]) + ") {"); indent_level_++;
        // Then branch: children[1] to children[branch_split]
        for (int i = 1; i <= node.branch_split; i++) {
            generate(node.children[i]);
        }
        indent_level_--;
        // Else branch: children[branch_split+1] to end
        if (node.branch_split + 1 < static_cast<int>(node.children.size())) {
            emit("} else {"); indent_level_++;
            for (size_t i = node.branch_split + 1; i < node.children.size(); i++) {
                generate(node.children[i]);
            }
            indent_level_--;
        }
        emit("}");
    }"""

content = content.replace(old_gen_if, new_gen_if)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Updated generate_if_statement to use branch_split")
