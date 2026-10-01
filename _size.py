
import subprocess, os
os.chdir("E:/1TradingApp")
out = subprocess.run(["git","add","-A","--dry-run"],capture_output=True,text=True).stdout
paths=[]
for l in out.splitlines():
    l=l.strip()
    for pre in ("add ","remove ","rename "):
        if l.startswith(pre): l=l[len(pre):]
    l=l.strip('"')
    if " -> " in l: l=l.split(" -> ")[-1]
    if l: paths.append(l)
print("paths:",len(paths))
big=[]; total=0
for p in paths:
    fp=p.replace("/","\\")
    if os.path.isfile(fp):
        kb=os.path.getsize(fp)//1024; total+=kb
        big.append((kb,p))
big.sort(reverse=True)
print(f"total: {total} KB ({total/1024:.1f} MB)")
print("largest 12:")
for kb,p in big[:12]: print(f"   {kb:7} KB  {p}")
missing=[p for p in paths if not os.path.exists(p.replace("/","\\"))]
print("paths that vanished (deletions):",len(missing))
