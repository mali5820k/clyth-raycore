#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Muhammad H. Ali
# SPDX-License-Identifier: MIT AND Zlib
# SPDX-FileCopyrightText: Copyright (c) 2013-2024 Ramon Santamaria (@raysan5)
# Provenance (raylib): LoadFontDefault default glyph atlas rectangle placement and integer gathering for regeneration of the data port.
# See ExternalLicenses.json for revisions, original notices and license texts.
"""Regenerate the row masks for raylib's 224 default glyphs from its verified source kit."""
import hashlib
from pathlib import Path
import re
import sys
from zipfile import ZipFile

kit=Path(sys.argv[1])
if hashlib.sha256(kit.read_bytes()).hexdigest()!="709723bb13bb384d1623a1fd0a18e9d5dfd042a363ce566625dce1d48c75a771":
    raise ValueError("unqualified source kit")
with ZipFile(kit) as z:
    source=z.read("sources/raylib/src/rtext.c").decode()

def table(name):
    literal=re.search(r"\b"+name+r"\[\d+\]\s*=\s*\{([^}]*)\}",source).group(1)
    return [int(n.strip(),0) for n in literal.split(",")]

bits=table("defaultFontData")
widths=table("charsWidth")
assert len(bits)==512 and len(widths)==224
# Equivalent to LoadFontDefault's 1-pixel gutter and row wrap.
alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
data=[]
x=1;y=1
for w in widths:
    if x+w+1>=128:
        x=1;y+=11
    for row in range(10):
        mask=0
        for column in range(w):
            pos=(y+row)*128+x+column
            mask|=((bits[pos//32]>>(pos%32))&1)<<column
        data.append(alphabet[mask//64]+alphabet[mask%64])
    x+=w+1
print("".join(alphabet[w] for w in widths))
print("".join(data))
