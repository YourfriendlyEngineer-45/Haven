#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

old_switch = """        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;
        case NodeKind::IntLiteralExpr: kind_str = "IntLiteralExpr"; break;
        case NodeKind::StringLiteralExpr: kind_str = "StringLiteralExpr"; break;
        case NodeKind::CallExpr: kind_str = "CallExpr"; break;"""

new_switch = """        case NodeKind::IdentifierExpr: kind_str = "IdentifierExpr"; break;
        case NodeKind::IntLiteralExpr: kind_str = "IntLiteralExpr"; break;
        case NodeKind::StringLiteralExpr: kind_str = "StringLiteralExpr"; break;
        case NodeKind::ArrayLiteralExpr: kind_str = "ArrayLiteralExpr"; break;
        case NodeKind::ArrayAccessExpr: kind_str = "ArrayAccessExpr"; break;
        case NodeKind::CallExpr: kind_str = "CallExpr"; break;"""

content = content.replace(old_switch, new_switch)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Added array node kinds to AST printer")
