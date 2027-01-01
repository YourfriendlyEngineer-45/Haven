#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Add StringLiteral token
old_tokens = """enum class TokenKind {
    Eof, Identifier, IntLiteral, KeywordFn, KeywordLet, KeywordPrint,
    KeywordMut, KeywordReturn, KeywordIf, KeywordElse, KeywordWhile,
    Ampersand, LParen, RParen, LBrace, RBrace, Equals, Semicolon, Comma,
    Plus, Minus, Star, Slash, GreaterThan, LessThan, GreaterEqual, LessEqual, EqualEqual, NotEqual
};"""

new_tokens = """enum class TokenKind {
    Eof, Identifier, IntLiteral, StringLiteral, KeywordFn, KeywordLet, KeywordPrint,
    KeywordMut, KeywordReturn, KeywordIf, KeywordElse, KeywordWhile,
    Ampersand, LParen, RParen, LBrace, RBrace, Equals, Semicolon, Comma,
    Plus, Minus, Star, Slash, GreaterThan, LessThan, GreaterEqual, LessEqual, EqualEqual, NotEqual
};"""

content = content.replace(old_tokens, new_tokens)

# Add StringLiteralExpr node kind
old_nodes = """enum class NodeKind {
    Program, FunctionDecl, LetStatement, PrintStatement, ReturnStatement,
    IfStatement, WhileStatement, AssignmentStatement,
    IdentifierExpr, IntLiteralExpr, CallExpr, BinaryExpr
};"""

new_nodes = """enum class NodeKind {
    Program, FunctionDecl, LetStatement, PrintStatement, ReturnStatement,
    IfStatement, WhileStatement, AssignmentStatement,
    IdentifierExpr, IntLiteralExpr, StringLiteralExpr, CallExpr, BinaryExpr
};"""

content = content.replace(old_nodes, new_nodes)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added StringLiteral token and StringLiteralExpr node kind")
