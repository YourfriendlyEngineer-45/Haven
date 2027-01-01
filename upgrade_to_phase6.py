#!/usr/bin/env python3
"""
Haven Compiler Phase 6 Upgrader
Adds Code Generation: Translates AST to C code and compiles to executable
"""

import sys
import os

def upgrade_phase6():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Upgrading havencc.cpp to Phase 6...")
    
    # Step 1: Add CodeGenerator class before main()
    code_generator = """// ============================================================================
// CODE GENERATOR (Translates AST to C code)
// ============================================================================
class CodeGenerator {
public:
    CodeGenerator() : indent_level_(0) {}
    
    void generate(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
        
        const ASTNode& node = g_ast[node_idx];
        
        switch (node.kind) {
            case NodeKind::Program:
                generate_program(node);
                break;
            case NodeKind::FunctionDecl:
                generate_function_decl(node);
                break;
            case NodeKind::LetStatement:
                generate_let_statement(node);
                break;
            case NodeKind::PrintStatement:
                generate_print_statement(node);
                break;
            case NodeKind::ReturnStatement:
                generate_return_statement(node);
                break;
            default:
                break;
        }
    }
    
    std::string get_output() const { return output_.str(); }

private:
    std::stringstream output_;
    int indent_level_;
    
    void emit(const std::string& code) {
        for (int i = 0; i < indent_level_; i++) {
            output_ << "    ";
        }
        output_ << code << "\\n";
    }
    
    void generate_program(const ASTNode& node) {
        // Emit C headers
        emit("#include <stdio.h>");
        emit("#include <stdlib.h>");
        emit("");
        
        // Forward declare all functions
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size())) {
                const ASTNode& child = g_ast[child_idx];
                if (child.kind == NodeKind::FunctionDecl) {
                    forward_declare_function(child);
                }
            }
        }
        emit("");
        
        // Generate all functions
        for (int child_idx : node.children) {
            generate(child_idx);
        }
    }
    
    void forward_declare_function(const ASTNode& node) {
        std::string fn_name = node.value;
        
        // Count parameters
        int param_count = 0;
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && 
                g_ast[child_idx].kind == NodeKind::IdentifierExpr) {
                param_count++;
            } else {
                break;
            }
        }
        
        // Generate parameter list
        std::string params = "int";
        for (int i = 1; i < param_count; i++) {
            params += ", int";
        }
        if (param_count == 0) {
            params = "void";
        }
        
        emit("int " + fn_name + "(" + params + ");");
    }
    
    void generate_function_decl(const ASTNode& node) {
        std::string fn_name = node.value;
        
        // Count parameters and collect their names
        std::vector<std::string> param_names;
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && 
                g_ast[child_idx].kind == NodeKind::IdentifierExpr) {
                param_names.push_back(g_ast[child_idx].value);
            } else {
                break;
            }
        }
        
        // Generate function signature
        std::string params;
        for (size_t i = 0; i < param_names.size(); i++) {
            if (i > 0) params += ", ";
            params += "int " + param_names[i];
        }
        if (param_names.empty()) {
            params = "void";
        }
        
        emit("int " + fn_name + "(" + params + ") {");
        indent_level_++;
        
        // Generate function body (skip parameter nodes)
        int body_start = static_cast<int>(param_names.size());
        for (size_t i = body_start; i < node.children.size(); i++) {
            generate(node.children[i]);
        }
        
        // Add default return if function doesn't end with return
        if (node.children.empty() || g_ast[node.children.back()].kind != NodeKind::ReturnStatement) {
            emit("return 0;");
        }
        
        indent_level_--;
        emit("}");
        emit("");
    }
    
    void generate_let_statement(const ASTNode& node) {
        std::string var_name = node.value;
        
        if (!node.children.empty()) {
            std::string expr = generate_expression(node.children[0]);
            emit("int " + var_name + " = " + expr + ";");
        }
    }
    
    void generate_print_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr = generate_expression(node.children[0]);
            emit("printf(\\"%d\\\\n\\", " + expr + ");");
        }
    }
    
    void generate_return_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            std::string expr = generate_expression(node.children[0]);
            emit("return " + expr + ";");
        }
    }
    
    std::string generate_expression(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) {
            return "0";
        }
        
        const ASTNode& node = g_ast[node_idx];
        
        switch (node.kind) {
            case NodeKind::IntLiteralExpr:
                return node.value;
            
            case NodeKind::IdentifierExpr:
                return node.value;
            
            case NodeKind::BinaryExpr: {
                if (node.children.size() != 2) return "0";
                std::string left = generate_expression(node.children[0]);
                std::string right = generate_expression(node.children[1]);
                return "(" + left + " " + node.op + " " + right + ")";
            }
            
            case NodeKind::CallExpr: {
                std::string args;
                for (size_t i = 0; i < node.children.size(); i++) {
                    if (i > 0) args += ", ";
                    args += generate_expression(node.children[i]);
                }
                return node.value + "(" + args + ")";
            }
            
            default:
                return "0";
        }
    }
};

"""
    
    # Insert before main()
    insert_marker = "int main(int argc, char* argv[]) {"
    if insert_marker in content:
        content = content.replace(insert_marker, code_generator + insert_marker)
        print("✓ Added CodeGenerator class")
    else:
        print("Warning: Could not find insertion point for CodeGenerator")
    
    # Step 2: Add code generation and compilation to main()
    old_main_end = """    std::cout << "--- Flat AST Representation ---\\n";
    print_ast_node(root_idx);
    std::cout << "================================\\n";

    return 0;
}"""
    
    new_main_end = """    std::cout << "--- Flat AST Representation ---\\n";
    print_ast_node(root_idx);
    std::cout << "================================\\n";

    // Phase 6: Code Generation
    CodeGenerator generator;
    generator.generate(root_idx);
    
    std::string c_code = generator.get_output();
    
    // Write C code to temporary file
    std::string c_filename = filename + ".c";
    std::ofstream c_file(c_filename);
    c_file << c_code;
    c_file.close();
    
    std::cout << "\\n=== Generated C Code ===\\n";
    std::cout << c_code;
    std::cout << "========================\\n";
    
    // Compile C code to executable
    std::string exe_filename = filename.substr(0, filename.find_last_of('.'));
    std::string compile_cmd = "gcc -O2 " + c_filename + " -o " + exe_filename + " 2>&1";
    
    std::cout << "\\nCompiling to executable: " << exe_filename << "\\n";
    int compile_result = system(compile_cmd.c_str());
    
    if (compile_result == 0) {
        std::cout << "✅ Compilation successful!\\n";
        std::cout << "Run with: ./" << exe_filename << "\\n";
    } else {
        std::cerr << "❌ Compilation failed!\\n";
        return 1;
    }

    return 0;
}"""
    
    content = content.replace(old_main_end, new_main_end)
    print("✓ Added code generation and compilation to main()")
    
    # Step 3: Update version message
    old_version = """    std::cout << "=== Haven Compiler (Phase 5) ===\\n";"""
    new_version = """    std::cout << "=== Haven Compiler (Phase 6) ===\\n";"""
    content = content.replace(old_version, new_version)
    print("✓ Updated version message")
    
    # Write the updated file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ Phase 6 upgrade complete!")
    print("\nNext steps:")
    print("1. Compile: g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")
    print("2. Run: ./havencc test_phase4.hvn")
    print("3. Execute the generated program: ./test_phase4")

if __name__ == "__main__":
    upgrade_phase6()
