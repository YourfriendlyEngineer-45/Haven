#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Add string literal handling in tokenize()
old_tokenize = """            if (std::isspace(c)) { if (c == '\\n') line_++; pos_++; continue; }
            if (std::isalpha(c) || c == '_') { tokens.push_back(read_identifier_or_keyword()); continue; }
            if (std::isdigit(c)) { tokens.push_back(read_number()); continue; }"""

new_tokenize = """            if (std::isspace(c)) { if (c == '\\n') line_++; pos_++; continue; }
            if (std::isalpha(c) || c == '_') { tokens.push_back(read_identifier_or_keyword()); continue; }
            if (std::isdigit(c)) { tokens.push_back(read_number()); continue; }
            if (c == '"') { tokens.push_back(read_string()); continue; }"""

content = content.replace(old_tokenize, new_tokenize)

# Add read_string method after read_number
old_read_number = """    Token read_number() {
        size_t start = pos_;
        while (pos_ < source_.length() && std::isdigit(source_[pos_])) pos_++;
        return {TokenKind::IntLiteral, source_.substr(start, pos_ - start), line_};
    }
};"""

new_read_number = """    Token read_number() {
        size_t start = pos_;
        while (pos_ < source_.length() && std::isdigit(source_[pos_])) pos_++;
        return {TokenKind::IntLiteral, source_.substr(start, pos_ - start), line_};
    }
    Token read_string() {
        // pos_ is already past the opening quote
        std::string result = "\\"";
        while (pos_ < source_.length() && source_[pos_] != '"') {
            if (source_[pos_] == '\\\\' && pos_ + 1 < source_.length()) {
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
            std::cerr << "Lexer Error: Unterminated string at line " << line_ << "\\n";
            exit(1);
        }
        result += "\\"";
        pos_++; // skip closing quote
        return {TokenKind::StringLiteral, result, line_};
    }
};"""

content = content.replace(old_read_number, new_read_number)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added string literal handling to lexer")
