#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Fix 1: Add branch_split field to ASTNode
old_struct = """struct ASTNode {
    NodeKind kind; std::string value; std::vector<int> children;
    bool is_mutable_view = false; bool is_view = false;
    std::string op; bool is_mutable = false;
};"""

new_struct = """struct ASTNode {
    NodeKind kind; std::string value; std::vector<int> children;
    bool is_mutable_view = false; bool is_view = false;
    std::string op; bool is_mutable = false;
    int branch_split = 0;  // For IfStatement: index where then ends, else begins
};"""

content = content.replace(old_struct, new_struct)

# Fix 2: Update make_node signature
old_sig = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {},
              bool is_view = false, bool is_mutable_view = false, std::string op = "", bool is_mutable = false) {
    ASTNode node; node.kind = kind; node.value = value; node.children = children;
    node.is_view = is_view; node.is_mutable_view = is_mutable_view;
    node.op = op; node.is_mutable = is_mutable;
    g_ast.push_back(node);
    return static_cast<int>(g_ast.size()) - 1;
}"""

new_sig = """int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {},
              bool is_view = false, bool is_mutable_view = false, std::string op = "", bool is_mutable = false, int branch_split = 0) {
    ASTNode node; node.kind = kind; node.value = value; node.children = children;
    node.is_view = is_view; node.is_mutable_view = is_mutable_view;
    node.op = op; node.is_mutable = is_mutable;
    node.branch_split = branch_split;
    g_ast.push_back(node);
    return static_cast<int>(g_ast.size()) - 1;
}"""

content = content.replace(old_sig, new_sig)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added branch_split field to ASTNode")
