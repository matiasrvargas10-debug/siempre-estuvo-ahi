import hashlib,urllib.parse,subprocess,sys,time,os
UA="SiempreEstuvoAhi/1.0 (siempreestuvoahi.redes@gmail.com)"
def url(name,w):
    n=name.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();q=urllib.parse.quote(n)
    if w: return f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"
# args: outdir then key=name pairs ; width from W env, use 0 for original
d=sys.argv[1]; os.makedirs(d,exist_ok=True)
for kv in sys.argv[2:]:
    k,name,w=kv.split('::'); w=int(w)
    out=f"{d}/{k}.jpg"
    for tries in range(5):
        r=subprocess.run(['curl','-s','-m','90','-A',UA,'-o',out,'-w','%{http_code}',url(name,w or None)],capture_output=True,text=True)
        if r.stdout=='429': time.sleep(8); continue
        break
    print(k,r.stdout,os.path.getsize(out) if os.path.exists(out) else 0,flush=True); time.sleep(1.5)
