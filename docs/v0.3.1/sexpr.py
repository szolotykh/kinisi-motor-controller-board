"""Small lossless block scanner for revision migration and audit scripts."""
import re
def blocks(s):
    depth=0; quoted=False; escape=False; start=0
    for i,c in enumerate(s):
        if quoted:
            if escape: escape=False
            elif c=='\\': escape=True
            elif c=='"': quoted=False
        elif c=='"': quoted=True
        elif c=='(':
            if depth==1: start=i
            depth+=1
        elif c==')':
            depth-=1
            if depth==1: yield start,i+1,s[start:i+1]
def children(s,key):
    return [b for _,_,b in blocks(s) if re.match(r'\('+re.escape(key)+r'(?:\s|\))',b)]
def prop(s,name):
    m=re.search(r'\(property "'+re.escape(name)+r'" "([^"\n]*)"',s)
    return m[1] if m else None
def xy(s):
    m=re.search(r'\(at ([\d.-]+) ([\d.-]+)',s); return tuple(map(float,m.groups()))
