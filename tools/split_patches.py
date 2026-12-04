import sys, os, re
# split "project X/" multi-repo patches into per-project patch files
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
name = os.path.basename(src)[:-6]
cur, buf, n = None, [], 0
def flush():
    global n
    if cur and buf:
        n += 1
        p = os.path.join(out, f"{name}.{n:02d}.{cur.strip('/').replace('/', '_')}.patch")
        open(p, "w").write(cur + "\n" + "".join(buf))
for line in open(src):
    m = re.match(r"^project (\S+)", line)
    if m:
        flush(); cur, buf = m.group(1), []
    else:
        buf.append(line)
flush()
