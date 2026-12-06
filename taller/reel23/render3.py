import sys, json; sys.path.insert(0, '/home/claude/lib')
from common import *
FOLD = '/home/claude/reel23'
ALL = ['h0', 'd0', 's2', 'd1', 'd2', 's5', 'c1', 's6', 'c2', 'p3']
KEEP = [0, 1, 3, 4, 6, 8, 9]
CLIPS = [ALL[k] for k in KEEP]
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
D = [dur(f"{FOLD}/aud/{c}.wav") for c in CLIPS]
ST = []; t = 0.3
for x in D: ST.append(t); t += x + 0.5
TOTAL = ST[-1] + D[-1] + 2.2
B0 = [0.0] + [s - 0.2 for s in ST[1:]] + [TOTAL]
I = {k: load_fit(f"{FOLD}/img/k{k}.jpg") for k in range(1, 7)}
CRED = {1: "Casa natal (El Carreró, 39) · Foto: Martinge636 · CC BY-SA 4.0", 2: "Casa Coll i Regàs · Foto: Enric · CC BY-SA 4.0",
        3: "Casa Coll i Regàs · Foto: Enric · CC BY-SA 4.0", 4: "Casa de les Punxes · Foto: CasaPunxes · CC BY-SA 4.0",
        5: "Casa de les Punxes · Foto: Mutari · dominio público", 6: "Monumento a Puig i Cadafalch, de Manuel Cusachs · Foto: Joandrés · CC BY-SA 4.0"}
SC = [(4, dict(z0=1.0, z1=1.12, fx=0.55, fy=0.5)), (1, dict(z0=1.2, z1=1.35, fx=0.5, fy=0.6)), (3, dict(z0=1.0, z1=1.1, fx=0.5, fy=0.55)),
      (2, dict(z0=1.0, z1=1.12, fx=0.5, fy=0.45)), (4, dict(z0=1.0, z1=1.1, fx=0.55, fy=0.5)), (5, dict(z0=1.0, z1=1.1, fx=0.5, fy=0.35)),
      (6, dict(z0=1.0, z1=1.12, fx=0.5, fy=0.4)), (2, dict(z0=1.15, z1=1.22, fx=0.5, fy=0.35)), (6, dict(z0=1.15, z1=1.3, fx=0.48, fy=0.25)),
      (2, dict(z0=1.22, z1=1.28, fx=0.5, fy=0.35))]
SC = [SC[k] for k in KEEP]
T = TITLE; B = BODY
def bg(i, t):
    s, e = B0[i], B0[i + 1]; k, z = SC[i]
    return shade(kenburns(I[k], (t - s) / (e - s), **z), 0.35, 0.35)
def scene(i, t):
    s = B0[i]; fr = bg(i, t); a = ease((t - s) / 0.4); ii = i; i = KEEP[i]
    if i == 0:
        fr = box(fr, 180, [("La Casa de les Punxes", T(76), OSCURO), ("la hizo un vecino", T(76), LADRILLO), ("de Mataró", T(76), LADRILLO)])
        if t > 3.3: fr = box(fr, 1400, [("23 de diciembre", T(64), OSCURO), ("hace 70 años", T(80), LADRILLO)], ease((t - 3.3) / 0.3))
    elif i == 1:
        fr = box(fr, 180, [("Josep", T(80), OSCURO), ("Puig i Cadafalch", T(92), LADRILLO), ("Mataró, 1867", B(54), OSCURO)], a)
        if t > s + 1.9: fr = box(fr, 1400, [("Nació en El Carreró, 39", T(64), OSCURO)], ease((t - s - 1.9) / 0.3))
    elif i == 2:
        fr = box(fr, 180, [("Arquitecto municipal", T(76), LADRILLO), ("de Mataró", T(76), OSCURO)], a)
        if t > s + 2.5: fr = box(fr, 1380, [("Diseñó el mercado cubierto", B(50), OSCURO), ("y la red de cloacas", B(50), OSCURO)], ease((t - s - 2.5) / 0.3))
    elif i == 3:
        fr = box(fr, 180, [("En Mataró:", B(54), OSCURO), ("Casa Coll i Regàs", T(86), LADRILLO)], a)
        fr = box(fr, 1400, [("Carrer d'Argentona, 55", T(64), OSCURO)], a)
    elif i == 4:
        fr = box(fr, 180, [("En Barcelona:", B(54), OSCURO), ("Casa de les Punxes", T(86), LADRILLO)], a)
        fr = box(fr, 1400, [("Avinguda Diagonal", T(64), OSCURO)], a)
    elif i == 5:
        fr = box(fr, 180, [("70 años después", T(86), LADRILLO), ("sus edificios siguen ahí…", B(52), OSCURO)], a)
        if t > s + 2.7: fr = box(fr, 1380, [("aunque pasemos sin mirarlos", B(50), OSCURO)], ease((t - s - 2.7) / 0.3))
    elif i == 6:
        fr = box(fr, 1130, [("Parc Central", T(90), LADRILLO), ("passeig dels Eucaliptus", B(52), OSCURO)], a)
        if t > s + 3.6: fr = box(fr, 1430, [("Estatua de bronce de", B(50), OSCURO), ("Manuel Cusachs", T(80), LADRILLO)], ease((t - s - 3.6) / 0.3))
    elif i == 7:
        fr = box(fr, 200, [("Y tú…", T(90), OSCURO), ("¿te habías fijado?", T(80), LADRILLO)], a)
        fr = box(fr, 1420, [("Sí o no", HEAVY(72), OSCURO)], a)
    elif i == 8:
        fr = box(fr, 1120, [("¿Quién era", T(84), OSCURO), ("Cusachs?", T(110), LADRILLO)], a)
        if t > s + 1.4: fr = box(fr, 1500, [("Muy pronto te lo contamos", T(60), OSCURO)], ease((t - s - 1.4) / 0.3))
    else:
        fr = box(fr, 300, [("Síguenos", T(110), OSCURO), ("para más historias", T(70), LADRILLO), ("de Mataró", T(70), LADRILLO)], a)
        fr = follow_button(fr, s, t)
    return credit_txt(fr, CRED[SC[ii][0]])
def frame(t):
    i = max(j for j in range(len(B0) - 1) if t >= B0[j])
    fr = scene(i, t)
    if i > 0 and t - B0[i] < 0.4: fr = Image.blend(scene(i - 1, B0[i] - 0.001), fr, (t - B0[i]) / 0.4)
    return fr
if __name__ == "__main__":
    if sys.argv[1:2] == ['stills']:
        for tt in map(float, sys.argv[2:]): frame(tt).save(f"{FOLD}/still_{tt:05.1f}.jpg", quality=80)
        print([round(b,2) for b in B0], TOTAL); sys.exit()
    import shutil
    for i, c in enumerate(CLIPS): shutil.copy(f"{FOLD}/aud/{c}.wav", f"{FOLD}/aud/mix{i}.wav")
    music(FOLD, TOTAL, [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]], out="aud/music3.wav")
    encode(frame, TOTAL, f"{FOLD}/video3.mp4")
    n = len(CLIPS); ins = ' '.join(f'-i aud/{c}.wav' for c in CLIPS)
    fc = ';'.join(f'[{i+1}]adelay={int(ST[i]*1000)}|{int(ST[i]*1000)}[a{i}]' for i in range(n))
    fc += ';' + ''.join(f'[a{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0,aformat=channel_layouts=stereo[v];[{n+1}]atrim=0:{TOTAL:.2f},volume=0.18[m];[{n+2}]adelay={int((B0[-2]+1.35)*1000)}|{int((B0[-2]+1.35)*1000)},volume=0.5[c];[v][m][c]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]'
    subprocess.run(f'cd {FOLD} && ffmpeg -y -v error -i video3.mp4 {ins} -i aud/music3.wav -i /home/claude/lib/click.wav -filter_complex "{fc}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t {TOTAL:.2f} puig_i_cadafalch_v4.mp4', shell=True, check=True)
