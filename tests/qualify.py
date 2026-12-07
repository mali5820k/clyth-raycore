#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Muhammad H. Ali
# SPDX-License-Identifier: MIT
"""Compile the Clyth port and byte-compare with original C functions from the pinned SDK source kit."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import re
import struct
import subprocess
import zipfile

HERE=Path(__file__).resolve().parent
PKG=HERE.parent
KIT_HASH="709723bb13bb384d1623a1fd0a18e9d5dfd042a363ce566625dce1d48c75a771"

def function(source, name):
    # raylib and raygui put the opening and closing function braces at column zero.
    match=re.search(r"^[\w *]+\b"+re.escape(name)+r"\([^;\n]*\)\n\{.*?^\}",source,re.M|re.S)
    if not match:
        raise ValueError(f"missing upstream definition {name}")
    return match[0]

def compile_reference(kit,out,env):
    if hashlib.sha256(kit.read_bytes()).hexdigest()!=KIT_HASH:
        raise ValueError("unexpected release source bundle")
    groups={
        "raylib/src/rtextures.c": ("FloatToHalf","GetColor","ColorToInt","ColorAlphaBlend","GetPixelDataSize","ImageDrawPixel","ImageDrawLine","ImageDrawRectangleRec"),
        "raylib/src/rshapes.c": ("CheckCollisionPointRec","CheckCollisionPointCircle","GetCollisionRec"),
        "raylib/src/rtext.c": ("GetCodepointNext","TextToInteger","GetGlyphIndex","LoadFontDefault","DrawTextEx"),
        "raygui/src/raygui.h": ("GetTextBounds","GetTextIcon","GuiButton","GuiListViewEx"),
    }
    chunks=[(HERE/"oracle-prefix.c").read_text()]
    with zipfile.ZipFile(kit) as archive:
        for header in ("raylib/src/raylib.h","raygui/src/raygui.h"):
            (out/Path(header).name).write_bytes(archive.read("sources/"+header))
        for path,names in groups.items():
            source=archive.read("sources/"+path).decode()
            chunks.extend(function(source,n) for n in names)
    chunks.append((HERE/"oracle-main.c").read_text())
    source=out/"reference.c"; source.write_text("\n".join(chunks))
    subprocess.run([os.environ.get("CC","cc"),"-std=c99","-O2","-Werror=implicit-function-declaration",source,"-lm","-o",out/"reference"],check=True,env=env)

def inputs():
    rng=random.Random(5820)
    def packet(op,*words):
        return struct.pack("<16I",op,*(v%2**32 for v in words),*([0]*(15-len(words))))
    batches={}
    batches["rgba"]=[packet(0,*(rng.getrandbits(32) for _ in range(3))) for _ in range(2500)]
    for alpha in range(256):
        batches["rgba"].append(packet(0,0x12345678,0x87654300+alpha,0xffffffff))
    batches["geometry"]=[]
    for _ in range(1600):
        row=[]
        for __ in range(2):row.extend((rng.randint(-30,30),rng.randint(-30,30),rng.randint(0,60),rng.randint(0,60)))
        batches["geometry"].append(packet(1,*row,rng.randint(-32,64),rng.randint(-32,64)))
    batches["controls"]=[]
    for k in range(1400):
        batches["controls"].append(packet(2,-5,2,40,24,k%4,k%3,k%32,rng.randrange(-10,50),rng.randrange(-5,45),k%4,k%11,(k%7)-1,1+k%13,k%5))
    batches["utf8-icons"]=[]
    words=[b"",b"a\0#12#",b"##test",b"#000#",b"#999#ok",b"#1234#",b"#45\0#",bytes.fromhex("e282acf09f908dc0afe180f1"),bytes(range(16))]
    words.extend(bytes([lead,0x80,0xaf,0xbf]) for lead in range(256))
    for data in words:
        for offset in range(-1,len(data)+1):
            batches["utf8-icons"].append(struct.pack("<iii",3,len(data),offset)+data.ljust(52,b"\0"))
    batches["raster"]=[]
    for _ in range(240):
        x,y=rng.randrange(-16,46),rng.randrange(-12,36)
        line=rng.randrange(2)==0
        w=rng.randrange(-12 if line else 1,48);h=rng.randrange(-10 if line else 1,38)
        batches["raster"].append(packet(4,x,y,w,h,int(not line),rng.getrandbits(32)))
    batches["atlas"]=[packet(5,i) for i in range(512)]
    text=b"Vector\nClyth!"; row=struct.pack("<9i",6,-3,-1,2,1,0,0x12345678,len(text),0)
    batches["text-image"]=[row+text.ljust(28,b"\0")]
    return batches

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--compiler",type=Path,required=True)
    args=parser.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    tmp=out/"temp";tmp.mkdir(exist_ok=True)
    env=os.environ|{"TMPDIR":str(tmp)}
    cli=args.compiler.resolve(strict=True)
    compile_reference(args.kit,out,env)
    module=out/"raycore.cmod"
    subprocess.run([cli,"build-module",PKG,"--name","raycore","-o",module],check=True,cwd=out,env=env)
    subprocess.run([cli,"build",HERE/"driver.clyth","--module","raycore="+str(module),"-o",out/"driver"],check=True,cwd=out,env=env)
    result={}
    for group,records in inputs().items():
        wire=b"".join(records)
        def run(program):
            return subprocess.run([out/program],input=wire,capture_output=True,check=True,timeout=20,env=env).stdout
        expected=run("reference");actual=run("driver")
        if actual!=expected:
            first=next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),min(len(actual),len(expected)))
            raise AssertionError(f"{group}: word {first//4}, actual {actual[first:first+8].hex()} vs {expected[first:first+8].hex()}, lengths {len(actual)}, {len(expected)}")
        result[group]={"records":len(records),"outputBytes":len(actual),"sha256":hashlib.sha256(actual).hexdigest()}
    print(json.dumps(result,indent=2))
    (out/"differential.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
