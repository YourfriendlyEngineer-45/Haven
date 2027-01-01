#!/usr/bin/env python3
import sys
import os

def fix_phase7():
    filename = "havencc.cpp"
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found")
        sys.exit(1)
    
    with open(filename, 'r') as f:
        content = f.read()
    
    print("Fixing Phase 7 compilation errors...")
    
    # Fix 1: Add forward declarations in Parser class
    # Find the Parser class and add forward declarations
    old_parser_start = """class Parser {
public:
    Parser(std::vector<Token> tokens) : tokens_(std::move(tokens)), current_(0) {}"""
    
    new_parser_start = """class Parser {
public:
    Parser(std::vector<Token> tokens) : tokens_(std::move(tokens)), current_(0) {}
    
    // Forward declarations
    int parse_if_statement();
    int parse_while_statement();"""
    
    content = content.replace(old_parser_start, new_parser_start)
    print("✓ Added forward declarations for parse_if_statement and parse_while_statement")
    
    # Fix 2: Ensure SymbolInfo has is_mutable field
    # Check if it's missing and add it
    if "bool is_mutable = false;" not in content:
        old_symbol_info = """struct SymbolInfo {
    SymbolKind kind;
    int line;
    int param_count = 0;
    bool is_view = false;
    bool is_mutable_view = false;
};"""
        
        new_symbol_info = """struct SymbolInfo {
    SymbolKind kind;
    int line;
    int param_count = 0;
    bool is_view = false;
    bool is_mutable_view = false;
    bool is_mutable = false;
};"""
        
        content = content.replace(old_symbol_info, new_symbol_info)
        print("✓ Added is_mutable field to SymbolInfo")
    else:
        print("✓ SymbolInfo already has is_mutable field")
    
    # Fix 3: Ensure lexer has comparison operators
    if "case '>'" not in content:
        # Find the lexer switch statement and add comparison operators
        old_lexer_default = """                default: 
                    std::cerr << "Lexer Error: Unknown character '";"""
        
        new_lexer_default = """                case '>':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::GreaterEqual;
                        tok.text = ">=";
                    } else {
                        tok.kind = TokenKind::GreaterThan;
                        tok.text = ">";
                    }
                    break;
                case '<':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::LessEqual;
                        tok.text = "<=";
                    } else {
                        tok.kind = TokenKind::LessThan;
                        tok.text = "<";
                    }
                    break;
                case '!':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::NotEqual;
                        tok.text = "!=";
                    } else {
                        std::cerr << "Lexer Error: Unexpected '!' at line " << line_ << "\\n";
                        exit(1);
                    }
                    break;
                default: 
                    std::cerr << "Lexer Error: Unknown character '";"""
        
        content = content.replace(old_lexer_default, new_lexer_default)
        print("✓ Added comparison operators to lexer")
    else:
        print("✓ Lexer already has comparison operators")
    
    # Fix 4: Ensure == vs = is handled
    if "TokenKind::EqualEqual" not in content:
        old_equals = """                case '=': tok.kind = TokenKind::Equals; tok.text = "="; break;"""
        
        new_equals = """                case '=':
                    if (pos_ < source_.length() && source_[pos_] == '=') {
                        pos_++;
                        tok.kind = TokenKind::EqualEqual;
                        tok.text = "==";
                    } else {
                        tok.kind = TokenKind::Equals;
                        tok.text = "=";
                    }
                    break;"""
        
        content = content.replace(old_equals, new_equals)
        print("✓ Added == operator handling")
    else:
        print("✓ == operator already handled")
    
    # Write the fixed file
    with open(filename, 'w') as f:
        f.write(content)
    
    print("\n✅ All fixes applied!")
    print("\nNow compile:")
    print("g++ -std=c++20 -Wall -Wextra -O2 havencc.cpp -o havencc")

if __name__ == "__main__":
    fix_phase7()
