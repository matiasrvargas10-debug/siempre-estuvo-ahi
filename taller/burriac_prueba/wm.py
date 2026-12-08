import hashlib, urllib.parse, subprocess, sys
def thumb(title, w):
    n = title.replace('File:', '').replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest()
    q = urllib.parse.quote(n)
    return f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}"
def get(title, w, out):
    r = subprocess.run(['curl', '-s', '-m', '60', '-A', 'SiempreEstuvoAhi/1.0 (siempreestuvoahi.redes@gmail.com)', '-o', out, '-w', '%{http_code}', thumb(title, w)], capture_output=True, text=True)
    return r.stdout
