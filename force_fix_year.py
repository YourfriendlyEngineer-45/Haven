#!/usr/bin/env python3
import re

with open("havencc.cpp", "r") as f:
    content = f.read()

# Force replace ANY copyright year pattern with 2027-2028
content = re.sub(
    r'Copyright \d{4}(-\d{4})? Haven Contributors', 
    'Copyright 2027-2028 Haven Contributors', 
    content
)

with open("havencc.cpp", "w") as f:
    f.write(content)

print("✅ Force updated copyright year to 2027-2028")
