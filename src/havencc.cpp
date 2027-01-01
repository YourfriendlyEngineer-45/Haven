#include <iostream>
#include <vector>
#include <string>
#include <cctype>
#include <sstream>
#include <fstream>
#include <map>

const char* HAVEN_LICENSE = R"(
Haven Programming Language Compiler
Copyright 2027-2028 Haven Contributors

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
)";

enum class TokenKind {
    Eof, Identifier, IntLiteral, StringLiteral, KeywordFn, KeywordLet, KeywordPrint,
    KeywordMut, KeywordReturn, KeywordIf, KeywordElse, KeywordWhile,
    Ampersand, LParen, RParen, LBrace, RBrace, LBracket, RBracket, Equals, Semicolon, Comma,
    Plus, Minus, Star, Slash, GreaterThan, LessThan, GreaterEqual, LessEqual, EqualEqual, NotEqual
};

struct Token { TokenKind kind; std::string text; int line; };

enum class NodeKind {
    Program, FunctionDecl, LetStatement, PrintStatement, ReturnStatement,
    IfStatement, WhileStatement, AssignmentStatement,
    IdentifierExpr, IntLiteralExpr, StringLiteralExpr, ArrayLiteralExpr, ArrayAccessExpr, CallExpr, BinaryExpr
};

struct ASTNode {
    NodeKind kind; std::string value; std::vector<int> children;
    bool is_mutable_view = false; bool is_view = false;
    std::string op; bool is_mutable = false;
    int branch_split = 0;  // For IfStatement: index where then ends, else begins
    std::string element_type = "Int";
};

std::vector<ASTNode> g_ast;

int make_node(NodeKind kind, std::string value = "", std::vector<int> children = {},
              bool is_view = false, bool is_mutable_view = false, std::string op = "", bool is_mutable = false, int branch_split = 0, std::string element_type = "Int") {
    ASTNode node; node.kind = kind; node.value = value; node.children = children;
    node.is_view = is_view; node.is_mutable_view = is_mutable_view;
    node.op = op; node.is_mutable = is_mutable;
    node.branch_split = branch_split;
    node.element_type = element_type;
    g_ast.push_back(node);
    return static_cast<int>(g_ast.size()) - 1;
}

class Lexer {
public:
    Lexer(const std::string& source) : source_(source), pos_(0), line_(1) {}
    std::vector<Token> tokenize() {
        std::vector<Token> tokens;
        while (pos_ < source_.length()) {
            char c = source_[pos_];
            if (std::isspace(c)) { if (c == '\n') line_++; pos_++; continue; }
            if (std::isalpha(c) || c == '_') { tokens.push_back(read_identifier_or_keyword()); continue; }
            if (std::isdigit(c)) { tokens.push_back(read_number()); continue; }
            if (c == '"') { pos_++; tokens.push_back(read_string()); continue; }
            Token tok; tok.line = line_; pos_++;
            switch (c) {
                case '(': tok.kind = TokenKind::LParen; tok.text = "("; break;
                case ')': tok.kind = TokenKind::RParen; tok.text = ")"; break;
                case '{': tok.kind = TokenKind::LBrace; tok.text = "{"; break;
                case '}': tok.kind = TokenKind::RBrace; tok.text = "}"; break;
                case '[': tok.kind = TokenKind::LBracket; tok.text = "["; break;
                case ']': tok.kind = TokenKind::RBracket; tok.text = "]"; break;
                case ',': tok.kind = TokenKind::Comma; tok.text = ","; break;
                case '+': tok.kind = TokenKind::Plus; tok.text = "+"; break;
                case '-': tok.kind = TokenKind::Minus; tok.text = "-"; break;
                case '*': tok.kind = TokenKind::Star; tok.text = "*"; break;
                case '/': tok.kind = TokenKind::Slash; tok.text = "/"; break;
                case '&': tok.kind = TokenKind::Ampersand; tok.text = "&"; break;
                case '>':
                    if (pos_ < source_.length() && source_[pos_] == '=') { pos_++; tok.kind = TokenKind::GreaterEqual; tok.text = ">="; }
                    else { tok.kind = TokenKind::GreaterThan; tok.text = ">"; }
                    break;
                case '<':
                    if (pos_ < source_.length() && source_[pos_] == '=') { pos_++; tok.kind = TokenKind::LessEqual; tok.text = "<="; }
                    else { tok.kind = TokenKind::LessThan; tok.text = "<"; }
                    break;
                case '!':
                    if (pos_ < source_.length() && source_[pos_] == '=') { pos_++; tok.kind = TokenKind::NotEqual; tok.text = "!="; }
                    else { std::cerr << "Lexer Error: Unexpected '!' at line " << line_ << "\n"; exit(1); }
                    break;
                case '=':
                    if (pos_ < source_.length() && source_[pos_] == '=') { pos_++; tok.kind = TokenKind::EqualEqual; tok.text = "=="; }
                    else { tok.kind = TokenKind::Equals; tok.text = "="; }
                    break;
                case ';': tok.kind = TokenKind::Semicolon; tok.text = ";"; break;
                default: std::cerr << "Lexer Error: Unknown character '" << c << "' at line " << line_ << "\n"; exit(1);
            }
            tokens.push_back(tok);
        }
        tokens.push_back({TokenKind::Eof, "EOF", line_});
        return tokens;
    }
private:
    std::string source_; size_t pos_; int line_;
    Token read_identifier_or_keyword() {
        size_t start = pos_;
        while (pos_ < source_.length() && (std::isalnum(source_[pos_]) || source_[pos_] == '_')) pos_++;
        std::string text = source_.substr(start, pos_ - start);
        Token tok = {TokenKind::Identifier, text, line_};
        if (text == "fn") tok.kind = TokenKind::KeywordFn;
        else if (text == "let") tok.kind = TokenKind::KeywordLet;
        else if (text == "print") tok.kind = TokenKind::KeywordPrint;
        else if (text == "mut") tok.kind = TokenKind::KeywordMut;
        else if (text == "return") tok.kind = TokenKind::KeywordReturn;
        else if (text == "if") tok.kind = TokenKind::KeywordIf;
        else if (text == "else") tok.kind = TokenKind::KeywordElse;
        else if (text == "while") tok.kind = TokenKind::KeywordWhile;
        return tok;
    }
    Token read_number() {
        size_t start = pos_;
        while (pos_ < source_.length() && std::isdigit(source_[pos_])) pos_++;
        return {TokenKind::IntLiteral, source_.substr(start, pos_ - start), line_};
    }
    Token read_string() {
        // pos_ is already past the opening quote
        std::string result = "\"";
        while (pos_ < source_.length() && source_[pos_] != '"') {
            if (source_[pos_] == '\\' && pos_ + 1 < source_.length()) {
                result += source_[pos_];
                pos_++;
                result += source_[pos_];
                pos_++;
            } else {
                result += source_[pos_];
                pos_++;
            }
        }
        if (pos_ >= source_.length()) {
            std::cerr << "Lexer Error: Unterminated string at line " << line_ << "\n";
            exit(1);
        }
        result += "\"";
        pos_++; // skip closing quote
        return {TokenKind::StringLiteral, result, line_};
    }
};

class Parser {
public:
    Parser(std::vector<Token> tokens) : tokens_(std::move(tokens)), current_(0) {}
    int parse_program() {
        std::vector<int> body_children;
        while (peek().kind != TokenKind::Eof) {
            if (peek().kind == TokenKind::KeywordFn) {
                body_children.push_back(parse_function_decl());
            } else {
                body_children.push_back(parse_statement());
            }
        }
        return make_node(NodeKind::Program, "main_program", body_children);
    }

    int parse_function_decl() {
        consume();
        expect(TokenKind::Identifier, "Expected function name after 'fn'");
        std::string fn_name = tokens_[current_ - 1].text;
        expect(TokenKind::LParen, "Expected '(' after function name");
        std::vector<int> param_children;
        while (peek().kind != TokenKind::RParen) {
            expect(TokenKind::Identifier, "Expected parameter name");
            param_children.push_back(make_node(NodeKind::IdentifierExpr, tokens_[current_ - 1].text));
            if (peek().kind == TokenKind::Comma) consume();
            else break;
        }
        expect(TokenKind::RParen, "Expected ')' after parameters");
        expect(TokenKind::LBrace, "Expected '{' to start function body");
        std::vector<int> body_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside function\n"; exit(1); }
            body_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close function body");
        std::vector<int> all_children = param_children;
        all_children.insert(all_children.end(), body_children.begin(), body_children.end());
        return make_node(NodeKind::FunctionDecl, fn_name, all_children);
    }
private:
    std::vector<Token> tokens_; size_t current_;
    Token peek() { return tokens_[current_]; }
    Token consume() { return tokens_[current_++]; }
    void expect(TokenKind expected_kind, const std::string& error_msg) {
        if (peek().kind != expected_kind) {
            std::cerr << "Parser Error: " << error_msg << " at line " << peek().line << "\n";
            exit(1);
        }
        consume();
    }
    int parse_statement() {
        if (peek().kind == TokenKind::KeywordLet) return parse_let_statement();
        if (peek().kind == TokenKind::KeywordPrint) return parse_print_statement();
        if (peek().kind == TokenKind::KeywordReturn) return parse_return_statement();
        if (peek().kind == TokenKind::KeywordIf) return parse_if_statement();
        if (peek().kind == TokenKind::KeywordWhile) return parse_while_statement();
        if (peek().kind == TokenKind::Identifier) {
            size_t saved_pos = current_;
            std::string name = consume().text;
            if (peek().kind == TokenKind::Equals) {
                consume();
                int expr_idx = parse_expression();
                expect(TokenKind::Semicolon, "Expected ';' after assignment");
                return make_node(NodeKind::AssignmentStatement, name, {expr_idx});
            } else {
                current_ = saved_pos;
                int expr_idx = parse_expression();
                expect(TokenKind::Semicolon, "Expected ';' after expression statement");
                return expr_idx;
            }
        }
        std::cerr << "Parser Error: Unknown statement at line " << peek().line << "\n";
        exit(1);
    }
    int parse_let_statement() {
        consume();
        bool is_mutable = false;
        if (peek().kind == TokenKind::KeywordMut) { consume(); is_mutable = true; }
        expect(TokenKind::Identifier, "Expected variable name after 'let'");
        std::string var_name = tokens_[current_ - 1].text;
        expect(TokenKind::Equals, "Expected '=' after variable name");
        bool is_view = false, is_mutable_view = false;
        if (peek().kind == TokenKind::Ampersand) {
            consume(); is_view = true;
            if (peek().kind == TokenKind::KeywordMut) { consume(); is_mutable_view = true; }
        }
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after let statement");
        return make_node(NodeKind::LetStatement, var_name, {expr_idx}, is_view, is_mutable_view, "", is_mutable);
    }
    int parse_print_statement() {
        consume();
        expect(TokenKind::LParen, "Expected '(' after 'print'");
        int expr_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after print argument");
        expect(TokenKind::Semicolon, "Expected ';' after print statement");
        return make_node(NodeKind::PrintStatement, "print", {expr_idx});
    }
    int parse_return_statement() {
        consume();
        int expr_idx = parse_expression();
        expect(TokenKind::Semicolon, "Expected ';' after return statement");
        return make_node(NodeKind::ReturnStatement, "return", {expr_idx});
    }
    int parse_if_statement() {
        consume();
        expect(TokenKind::LParen, "Expected '(' after 'if'");
        int condition_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after if condition");
        expect(TokenKind::LBrace, "Expected '{' to start if body");
        std::vector<int> then_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside if\n"; exit(1); }
            then_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close if body");
        std::vector<int> else_children;
        if (peek().kind == TokenKind::KeywordElse) {
            consume();
            expect(TokenKind::LBrace, "Expected '{' to start else body");
            while (peek().kind != TokenKind::RBrace) {
                if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside else\n"; exit(1); }
                else_children.push_back(parse_statement());
            }
            expect(TokenKind::RBrace, "Expected '}' to close else body");
        }
        std::vector<int> all_children = {condition_idx};
        all_children.insert(all_children.end(), then_children.begin(), then_children.end());
        int split_point = static_cast<int>(then_children.size());
        all_children.insert(all_children.end(), else_children.begin(), else_children.end());
        return make_node(NodeKind::IfStatement, "if", all_children, false, false, "", false, split_point);
    }
    int parse_while_statement() {
        consume();
        expect(TokenKind::LParen, "Expected '(' after 'while'");
        int condition_idx = parse_expression();
        expect(TokenKind::RParen, "Expected ')' after while condition");
        expect(TokenKind::LBrace, "Expected '{' to start while body");
        std::vector<int> body_children;
        while (peek().kind != TokenKind::RBrace) {
            if (peek().kind == TokenKind::Eof) { std::cerr << "Parser Error: Unexpected EOF inside while\n"; exit(1); }
            body_children.push_back(parse_statement());
        }
        expect(TokenKind::RBrace, "Expected '}' to close while body");
        std::vector<int> all_children = {condition_idx};
        all_children.insert(all_children.end(), body_children.begin(), body_children.end());
        return make_node(NodeKind::WhileStatement, "while", all_children);
    }
    int parse_expression() { return parse_comparison(); }
    int parse_comparison() {
        int left = parse_addition();
        while (peek().kind == TokenKind::GreaterThan || peek().kind == TokenKind::LessThan ||
               peek().kind == TokenKind::GreaterEqual || peek().kind == TokenKind::LessEqual ||
               peek().kind == TokenKind::EqualEqual || peek().kind == TokenKind::NotEqual) {
            std::string op = consume().text;
            int right = parse_addition();
            left = make_node(NodeKind::BinaryExpr, "", {left, right}, false, false, op);
        }
        return left;
    }
    int parse_addition() {
        int left = parse_multiplication();
        while (peek().kind == TokenKind::Plus || peek().kind == TokenKind::Minus) {
            std::string op = consume().text;
            int right = parse_multiplication();
            left = make_node(NodeKind::BinaryExpr, "", {left, right}, false, false, op);
        }
        return left;
    }
    int parse_multiplication() {
        int left = parse_primary();
        while (peek().kind == TokenKind::Star || peek().kind == TokenKind::Slash) {
            std::string op = consume().text;
            int right = parse_primary();
            left = make_node(NodeKind::BinaryExpr, "", {left, right}, false, false, op);
        }
        return left;
    }
    int parse_primary() {
        if (peek().kind == TokenKind::IntLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::IntLiteralExpr, val);
        } else if (peek().kind == TokenKind::StringLiteral) {
            std::string val = consume().text;
            return make_node(NodeKind::StringLiteralExpr, val);
        } else if (peek().kind == TokenKind::LBracket) {
            return parse_array_literal();
        } else if (peek().kind == TokenKind::Identifier) {
            std::string name = consume().text;
            if (peek().kind == TokenKind::LParen) {
                consume();
                std::vector<int> arg_children;
                while (peek().kind != TokenKind::RParen) {
                    arg_children.push_back(parse_expression());
                    if (peek().kind == TokenKind::Comma) consume();
                    else break;
                }
                expect(TokenKind::RParen, "Expected ')' after function arguments");
                return make_node(NodeKind::CallExpr, name, arg_children);
            } else if (peek().kind == TokenKind::LBracket) {
                consume();  // eat '['
                int index_idx = parse_expression();
                expect(TokenKind::RBracket, "Expected ']' after array index");
                return make_node(NodeKind::ArrayAccessExpr, name, {index_idx});
            }
            return make_node(NodeKind::IdentifierExpr, name);
        } else if (peek().kind == TokenKind::LParen) {
            consume();
            int expr = parse_expression();
            expect(TokenKind::RParen, "Expected ')' after grouped expression");
            return expr;
        }
        std::cerr << "Parser Error: Expected expression at line " << peek().line << "\n";
        exit(1);
    }
    int parse_array_literal() {
        consume();  // eat '['
        std::vector<int> element_children;
        std::string element_type = "Int";
        
        while (peek().kind != TokenKind::RBracket) {
            int elem_idx = parse_expression();
            element_children.push_back(elem_idx);
            
            // Determine element type from first element
            if (element_children.size() == 1) {
                const ASTNode& elem = g_ast[elem_idx];
                if (elem.kind == NodeKind::StringLiteralExpr) element_type = "String";
            }
            
            if (peek().kind == TokenKind::Comma) consume();
            else break;
        }
        
        expect(TokenKind::RBracket, "Expected ']' to close array literal");
        return make_node(NodeKind::ArrayLiteralExpr, "", element_children, false, false, "", false, 0, element_type);
    }
};

enum class SymbolKind { Variable, Function, Parameter };
struct SymbolInfo {
    SymbolKind kind; int line; int param_count = 0;
    bool is_view = false; bool is_mutable_view = false; bool is_mutable = false;
    bool is_array = false;
    std::string element_type = "Int";
    int array_size = 0;
};

class SemanticAnalyzer {
public:
    SemanticAnalyzer() : current_scope_(0) { scope_stack_.push_back({}); }
    void analyze(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::FunctionDecl) handle_function_decl(node);
        else if (node.kind == NodeKind::LetStatement) handle_let_statement(node);
        else if (node.kind == NodeKind::AssignmentStatement) handle_assignment(node);
        else if (node.kind == NodeKind::IdentifierExpr) handle_identifier(node);
        else if (node.kind == NodeKind::ArrayAccessExpr) handle_array_access(node);
        else if (node.kind == NodeKind::CallExpr) handle_call(node);
        for (int child_idx : node.children) analyze(child_idx);
        if (node.kind == NodeKind::FunctionDecl) { scope_stack_.pop_back(); current_scope_--; }
    }
    bool has_errors() const { return !errors_.empty(); }
    void print_errors() const { for (const auto& err : errors_) std::cerr << "Semantic Error: " << err << "\n"; }
private:
    std::vector<std::map<std::string, SymbolInfo>> scope_stack_;
    int current_scope_; std::vector<std::string> errors_;
    void handle_function_decl(const ASTNode& node) {
        std::string fn_name = node.value;
        if (scope_stack_[0].find(fn_name) != scope_stack_[0].end()) {
            errors_.push_back("Function '" + fn_name + "' is already defined."); return;
        }
        int param_count = 0;
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::IdentifierExpr) param_count++;
            else break;
        }
        SymbolInfo info; info.kind = SymbolKind::Function; info.line = 0; info.param_count = param_count;
        scope_stack_[0][fn_name] = info;
        scope_stack_.push_back({}); current_scope_++;
        for (int i = 0; i < param_count; i++) {
            int param_idx = node.children[i];
            if (param_idx < static_cast<int>(g_ast.size())) {
                SymbolInfo param_info; param_info.kind = SymbolKind::Parameter; param_info.line = 0;
                scope_stack_[current_scope_][g_ast[param_idx].value] = param_info;
            }
        }
    }
    void handle_let_statement(const ASTNode& node) {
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
    }
    void handle_assignment(const ASTNode& node) {
        std::string var_name = node.value; bool found = false; bool is_mutable = false;
        for (int i = current_scope_; i >= 0; i--) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end()) { found = true; is_mutable = it->second.is_mutable; break; }
        }
        if (!found) { errors_.push_back("Variable '" + var_name + "' is assigned but was never declared."); return; }
        if (!is_mutable) { errors_.push_back("Variable '" + var_name + "' is immutable. Use 'let mut' to declare mutable variables."); }
    }
    void handle_identifier(const ASTNode& node) {
        std::string var_name = node.value; bool found = false;
        for (int i = current_scope_; i >= 0; i--) {
            if (scope_stack_[i].find(var_name) != scope_stack_[i].end()) { found = true; break; }
        }
        if (!found) errors_.push_back("Variable '" + var_name + "' is used but was never declared.");
    }
    void handle_array_access(const ASTNode& node) {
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
    
    void handle_call(const ASTNode& node) {
        std::string fn_name = node.value; bool found = false; int expected_params = 0;
        for (int i = current_scope_; i >= 0; i--) {
            auto it = scope_stack_[i].find(fn_name);
            if (it != scope_stack_[i].end()) {
                if (it->second.kind == SymbolKind::Function) { found = true; expected_params = it->second.param_count; }
                else { errors_.push_back("'" + fn_name + "' is not a function."); return; }
                break;
            }
        }
        if (!found) { errors_.push_back("Function '" + fn_name + "' is called but was never defined."); return; }
        int actual_args = static_cast<int>(node.children.size());
        if (actual_args != expected_params) {
            errors_.push_back("Function '" + fn_name + "' expects " + std::to_string(expected_params) + " argument(s) but was called with " + std::to_string(actual_args) + ".");
        }
    }
};

enum class BorrowState { None, ReadOnly, Mutable };
class CapabilityTracker {
public:
    CapabilityTracker() : current_scope_(0) {}
    void track(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::FunctionDecl) { scope_stack_.push_back({}); current_scope_++; }
        if (node.kind == NodeKind::LetStatement && node.is_view && !node.children.empty()) {
            int expr_idx = node.children[0];
            if (expr_idx < static_cast<int>(g_ast.size()) && g_ast[expr_idx].kind == NodeKind::IdentifierExpr) {
                std::string borrowed_var = g_ast[expr_idx].value;
                if (node.is_mutable_view) check_mutable_borrow(borrowed_var, node.value);
                else check_readonly_borrow(borrowed_var, node.value);
            }
        }
        for (int child_idx : node.children) track(child_idx);
        if (node.kind == NodeKind::FunctionDecl) { scope_stack_.pop_back(); current_scope_--; }
    }
    bool has_errors() const { return !errors_.empty(); }
    void print_errors() const { for (const auto& err : errors_) std::cerr << "Capability Error: " << err << "\n"; }
private:
    std::vector<std::map<std::string, BorrowState>> scope_stack_;
    int current_scope_; std::vector<std::string> errors_;
    void check_mutable_borrow(const std::string& var_name, const std::string& new_view_name) {
        for (int i = 0; i < current_scope_; i++) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end()) {
                if (it->second == BorrowState::ReadOnly) errors_.push_back("Cannot create mutable view '" + new_view_name + "' of '" + var_name + "' because it already has a read-only view.");
                else if (it->second == BorrowState::Mutable) errors_.push_back("Cannot create mutable view '" + new_view_name + "' of '" + var_name + "' because it already has a mutable view.");
            }
        }
        if (current_scope_ > 0) scope_stack_[current_scope_ - 1][var_name] = BorrowState::Mutable;
    }
    void check_readonly_borrow(const std::string& var_name, const std::string& new_view_name) {
        for (int i = 0; i < current_scope_; i++) {
            auto it = scope_stack_[i].find(var_name);
            if (it != scope_stack_[i].end() && it->second == BorrowState::Mutable) {
                errors_.push_back("Cannot create read-only view '" + new_view_name + "' of '" + var_name + "' because it already has a mutable view.");
            }
        }
        if (current_scope_ > 0) scope_stack_[current_scope_ - 1][var_name] = BorrowState::ReadOnly;
    }
};

class CodeGenerator {
public:
    CodeGenerator() : indent_level_(0) {}
    void generate(int node_idx) {
        if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
        const ASTNode& node = g_ast[node_idx];
        if (node.kind == NodeKind::Program) generate_program(node);
        else if (node.kind == NodeKind::FunctionDecl) generate_function_decl(node);
        else if (node.kind == NodeKind::LetStatement) generate_let_statement(node);
        else if (node.kind == NodeKind::PrintStatement) generate_print_statement(node);
        else if (node.kind == NodeKind::ReturnStatement) generate_return_statement(node);
        else if (node.kind == NodeKind::IfStatement) generate_if_statement(node);
        else if (node.kind == NodeKind::WhileStatement) generate_while_statement(node);
        else if (node.kind == NodeKind::AssignmentStatement) generate_assignment_statement(node);
        else if (node.kind == NodeKind::ArrayLiteralExpr) {}  // Handled in let_statement
        else if (node.kind == NodeKind::ArrayAccessExpr) {}  // Handled in expression
    }
    std::string get_output() const { return output_.str(); }
private:
    std::stringstream output_; int indent_level_;
    std::map<std::string, std::string> variable_types_;
    void emit(const std::string& code) {
        for (int i = 0; i < indent_level_; i++) output_ << "    ";
        output_ << code << "\n";
    }
    void generate_program(const ASTNode& node) {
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
        emit("        fprintf(stderr, \"Array index out of bounds: %d (size: %d)\\n\", index, size);");
        emit("        exit(1);");
        emit("    }");
        emit("    return arr[index];");
        emit("}"); emit("");
        emit("const char* array_get_str(const char** arr, int index, int size) {");
        emit("    if (index < 0 || index >= size) {");
        emit("        fprintf(stderr, \"Array index out of bounds: %d (size: %d)\\n\", index, size);");
        emit("        exit(1);");
        emit("    }");
        emit("    return arr[index];");
        emit("}"); emit("");
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::FunctionDecl) forward_declare_function(g_ast[child_idx]);
        }
        emit("");
        for (int child_idx : node.children) generate(child_idx);
    }
    void forward_declare_function(const ASTNode& node) {
        std::string fn_name = node.value; int param_count = 0;
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::IdentifierExpr) param_count++;
            else break;
        }
        std::string params = "int"; for (int i = 1; i < param_count; i++) params += ", int";
        if (param_count == 0) params = "void";
        emit("int " + fn_name + "(" + params + ");");
    }
    void generate_function_decl(const ASTNode& node) {
        std::string fn_name = node.value; std::vector<std::string> param_names;
        for (int child_idx : node.children) {
            if (child_idx < static_cast<int>(g_ast.size()) && g_ast[child_idx].kind == NodeKind::IdentifierExpr) param_names.push_back(g_ast[child_idx].value);
            else break;
        }
        std::string params;
        for (size_t i = 0; i < param_names.size(); i++) { if (i > 0) params += ", "; params += "int " + param_names[i]; }
        if (param_names.empty()) params = "void";
        emit("int " + fn_name + "(" + params + ") {"); indent_level_++;
        int body_start = static_cast<int>(param_names.size());
        for (size_t i = body_start; i < node.children.size(); i++) generate(node.children[i]);
        if (node.children.empty() || g_ast[node.children.back()].kind != NodeKind::ReturnStatement) emit("return 0;");
        indent_level_--; emit("}\n");
    }
    void generate_let_statement(const ASTNode& node) {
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
    }
    void generate_print_statement(const ASTNode& node) {
        if (!node.children.empty()) {
            int expr_idx = node.children[0];
            std::string expr_type = get_expression_type(expr_idx);
            std::string expr_code = generate_expression(expr_idx);
            if (expr_type == "String") {
                emit("printf(\"%s\\n\", " + expr_code + ");");
            } else {
                emit("printf(\"%d\\n\", " + expr_code + ");");
            }
        }
    }
    void generate_return_statement(const ASTNode& node) {
        if (!node.children.empty()) emit("return " + generate_expression(node.children[0]) + ";");
    }
    void generate_if_statement(const ASTNode& node) {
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
    }
    void generate_while_statement(const ASTNode& node) {
        if (node.children.empty()) return;
        emit("while (" + generate_expression(node.children[0]) + ") {"); indent_level_++;
        for (size_t i = 1; i < node.children.size(); i++) generate(node.children[i]);
        indent_level_--; emit("}");
    }
    void generate_assignment_statement(const ASTNode& node) {
        if (!node.children.empty()) emit(node.value + " = " + generate_expression(node.children[0]) + ";");
    }
    std::string generate_expression(int node_idx) {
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
            std::string elem_type = get_expression_type(node_idx);
            if (elem_type == "String") {
                return "array_get_str(" + array_name + ", " + index_expr + ", sizeof(" + array_name + ") / sizeof(" + array_name + "[0]))";
            } else {
                return "array_get(" + array_name + ", " + index_expr + ", sizeof(" + array_name + ") / sizeof(" + array_name + "[0]))";
            }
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
    }
    std::string get_expression_type(int node_idx) {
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
    }
};

void print_ast_node(int node_idx, int depth = 0) {
    if (node_idx < 0 || node_idx >= static_cast<int>(g_ast.size())) return;
    const ASTNode& node = g_ast[node_idx];
    std::string indent(depth * 2, ' ');
    std::string kind_str;
    switch (node.kind) {
        case NodeKind::Program: kind_str = "Program"; break;
        case NodeKind::FunctionDecl: kind_str = "FunctionDecl"; break;
        case NodeKind::LetStatement: kind_str = "LetStatement"; break;
        case NodeKind::PrintStatement: kind_str = "PrintStatement"; break;
        case NodeKind::ReturnStatement: kind_str = "ReturnStatement"; break;
        case NodeKind::IfStatement: kind_str = "IfStatement"; break;
        case NodeKind::WhileStatement: kind_str = "WhileStatement"; break;
        case NodeKind::AssignmentStatement: kind_str = "AssignmentStatement"; break;
        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;
        case NodeKind::IntLiteralExpr: kind_str = "IntLiteralExpr"; break;
        case NodeKind::StringLiteralExpr: kind_str = "StringLiteralExpr"; break;
        case NodeKind::ArrayLiteralExpr: kind_str = "ArrayLiteralExpr"; break;
        case NodeKind::ArrayAccessExpr: kind_str = "ArrayAccessExpr"; break;
        case NodeKind::CallExpr: kind_str = "CallExpr"; break;
        case NodeKind::BinaryExpr: kind_str = "BinaryExpr"; break;
    }
    std::cout << indent << "[" << node_idx << "] " << kind_str;
    if (!node.value.empty()) std::cout << " (value: '" << node.value << "')";
    if (!node.op.empty()) std::cout << " (op: '" << node.op << "')";
    std::cout << "\n";
    for (int child_idx : node.children) print_ast_node(child_idx, depth + 1);
}

int main(int argc, char* argv[]) {
    if (argc < 2) { std::cerr << "Usage: ./havencc <source.hvn>\n"; return 1; }
    
    std::string arg1 = argv[1];
    if (arg1 == "--version" || arg1 == "-v") {
        std::cout << "Haven Compiler v0.1.0 (Phase 7)\n";
        std::cout << "Licensed under Apache License 2.0\n";
        return 0;
    }
    if (arg1 == "--license") {
        std::cout << HAVEN_LICENSE;
        return 0;
    }
    
    std::string filename = argv[1];
    std::ifstream file(filename);
    if (!file.is_open()) { std::cerr << "Error: Cannot open file '" << filename << "'\n"; return 1; }
    std::stringstream buffer; buffer << file.rdbuf();
    std::string source_code = buffer.str();

    Lexer lexer(source_code);
    std::vector<Token> tokens = lexer.tokenize();
    Parser parser(std::move(tokens));
    int root_idx = parser.parse_program();

    SemanticAnalyzer analyzer;
    analyzer.analyze(root_idx);
    if (analyzer.has_errors()) {
        std::cerr << "\n=== Semantic Errors Detected ===\n"; analyzer.print_errors(); std::cerr << "================================\n"; return 1;
    }

    CapabilityTracker tracker;
    tracker.track(root_idx);
    if (tracker.has_errors()) {
        std::cerr << "\n=== Memory Safety Violations Detected ===\n"; tracker.print_errors(); std::cerr << "=========================================\n"; return 1;
    }

    std::cout << "=== Haven Compiler (Phase 7) ===\n";
    std::cout << "Successfully parsed: " << filename << "\n";
    std::cout << "Total AST Nodes: " << g_ast.size() << "\n";
    std::cout << "Semantics: VERIFIED \u2713\n";
    std::cout << "Memory Safety: VERIFIED \u2713\n\n";
    std::cout << "--- Flat AST Representation ---\n";
    print_ast_node(root_idx);
    std::cout << "================================\n";

    CodeGenerator generator;
    generator.generate(root_idx);
    std::string c_code = generator.get_output();
    std::string c_filename = filename + ".c";
    std::ofstream c_file(c_filename);
    c_file << c_code; c_file.close();

    std::cout << "\n=== Generated C Code ===\n" << c_code << "========================\n";
    
    std::string exe_filename = filename.substr(0, filename.find_last_of('.'));
    std::string compile_cmd = "gcc -O2 " + c_filename + " -o " + exe_filename + " 2>&1";
    std::cout << "\nCompiling to executable: " << exe_filename << "\n";
    
    if (system(compile_cmd.c_str()) == 0) {
        std::cout << "\u2705 Compilation successful!\n";
        std::cout << "Run with: ./" << exe_filename << "\n";
    } else {
        std::cerr << "\u274c Compilation failed!\n"; return 1;
    }
    return 0;
}
