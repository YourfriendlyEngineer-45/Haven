#!/usr/bin/env python3

with open("havencc.cpp", "r") as f:
    content = f.read()

# Fix the copyright year to your requested range
old_year = "Copyright 2026-2027 Haven Contributors"
new_year = "Copyright 2027-2028 Haven Contributors"

content = content.replace(old_year, new_year)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Updated copyright year to 2027-2028 (Perpetual License Intact!)")
