"""Rough Lua tokenizer: strips comments/strings, finds function extents.
Usage as module: parse(path) -> (lines, clean_lines, funcs)
funcs: list of dict(name, start, end, depth)
"""
import re, sys

def strip(src):
    """Return src with comments and string contents blanked (same length, newlines kept)."""
    out = []
    i = 0
    n = len(src)
    def blank(s):
        return ''.join(c if c == '\n' else ' ' for c in s)
    while i < n:
        c = src[i]
        if c == '-' and src.startswith('--', i):
            m = re.match(r'--\[(=*)\[', src[i:])
            if m:
                close = ']' + m.group(1) + ']'
                j = src.find(close, i + len(m.group(0)))
                j = n if j < 0 else j + len(close)
                out.append(blank(src[i:j])); i = j; continue
            j = src.find('\n', i)
            j = n if j < 0 else j
            out.append(blank(src[i:j])); i = j; continue
        if c == '[':
            m = re.match(r'\[(=*)\[', src[i:])
            if m:
                close = ']' + m.group(1) + ']'
                j = src.find(close, i + len(m.group(0)))
                j = n if j < 0 else j + len(close)
                out.append('"' + blank(src[i+1:j-1]) + '"'); i = j; continue
        if c in '"\'':
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == '\\': j += 1
                if j < n and src[j] == '\n': break
                j += 1
            j = min(j + 1, n)
            out.append(c + blank(src[i+1:j-1]) + c); i = j; continue
        out.append(c); i += 1
    return ''.join(out)

TOK = re.compile(r'\b(function|do|if|repeat|end|until)\b')
FDEF = re.compile(r'(?:local\s+)?function\s+([\w\.:]+)\s*\(|([\w\.\[\]"\']+)\s*=\s*function\s*\(')

def parse(path):
    raw = open(path, 'rb').read().decode('cp1251', 'replace')
    clean = strip(raw)
    lines = raw.split('\n')
    clines = clean.split('\n')
    funcs = []
    stack = []
    for ln, l in enumerate(clines, 1):
        for m in TOK.finditer(l):
            t = m.group(1)
            if t in ('function', 'do', 'if', 'repeat'):
                name = None
                if t == 'function':
                    # name after or assignment before
                    after = l[m.end():]
                    ma = re.match(r'\s+([\w\.:]+)\s*\(', after)
                    if ma:
                        name = ma.group(1)
                    else:
                        before = l[:m.start()]
                        mb = re.search(r'([\w\.\[\]"\']+)\s*=\s*$', before)
                        name = mb.group(1) if mb else '<anon>'
                stack.append((t, name, ln))
            else:
                if stack:
                    t0, name, s = stack.pop()
                    if t0 == 'function':
                        funcs.append(dict(name=name, start=s, end=ln, depth=len(stack)))
    return lines, clines, funcs

if __name__ == '__main__':
    lines, cl, fs = parse(sys.argv[1])
    for f in fs:
        print(f['start'], f['end'], f['depth'], f['name'])
