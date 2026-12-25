import numpy as np, scipy.io.wavfile as wf, scipy.signal as ss
SR = 44100
E8 = 0.36                      # duración de una corchea (6/8)
def hz(n):                     # n = nota MIDI
    return 440 * 2 ** ((n - 69) / 12)
N = {'C4': 60, 'D4': 62, 'E4': 64, 'F4': 65, 'G4': 67, 'A4': 69, 'B4': 71, 'C5': 72, 'D5': 74, 'E5': 76, 'F5': 77}
# «Noche de paz» (Franz Gruber, 1818), primeras 8 compases: (nota, corcheas)
mel = [('G4', 3), ('A4', 1), ('G4', 2), ('E4', 6),
       ('G4', 3), ('A4', 1), ('G4', 2), ('E4', 6),
       ('D5', 4), ('D5', 2), ('B4', 6),
       ('C5', 4), ('C5', 2), ('G4', 6)]
# acordes por compás (6 corcheas cada uno)
chords = [[48, 55, 64], [48, 55, 64], [48, 55, 64], [48, 55, 64], [43, 53, 59], [43, 53, 59], [48, 55, 64], [48, 55, 64]]
TOT = 17.6
out = np.zeros(int(TOT * SR) + SR * 3)

def musicbox(f, dur, amp):
    t = np.arange(int((dur + 2.2) * SR)) / SR
    env = np.exp(-t * 2.6) * (1 - np.exp(-t * 400))
    s = (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2.0*f*t)*np.exp(-t*3) + 0.18*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*7)
         + 0.08*np.sin(2*np.pi*8.9*f*t)*np.exp(-t*12))
    return s * env * amp

def pad(f, dur, amp):
    t = np.arange(int((dur + 1.2) * SR)) / SR
    att = np.clip(t / 0.4, 0, 1); rel = np.clip((dur + 1.2 - t) / 1.2, 0, 1)
    s = sum(np.sin(2*np.pi*f*(1 + d)*t) for d in (-0.002, 0, 0.002)) / 3
    s += 0.25 * np.sin(2*np.pi*2*f*t)
    return s * att * rel * amp

def add(sig, t0):
    i = int(t0 * SR); out[i:i + len(sig)] += sig[:len(out) - i]

T0 = 0.15
t = T0
for name, k in mel:
    add(musicbox(hz(N[name] + 12), k * E8, 0.32), t)     # una octava arriba: cajita de música
    t += k * E8
for b, ch in enumerate(chords):
    for n in ch:
        add(pad(hz(n), 6 * E8, 0.07), T0 + b * 6 * E8)
    # arpegio suave en cada compás
    for j, n in enumerate(ch + [ch[1] + 12]):
        add(musicbox(hz(n + 12), 1.5 * E8, 0.07), T0 + b * 6 * E8 + j * 1.5 * E8)
# cierre: acorde final de Do
end_t = T0 + 8 * 6 * E8
for n in [60, 64, 67, 72]:
    add(musicbox(hz(n + 12), 2.0, 0.16), end_t)
    add(pad(hz(n - 12), 1.5, 0.05), end_t)

# reverberación
ir_t = np.arange(int(1.8 * SR)) / SR
ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t * 3.2); ir[0] = 6
wet = ss.fftconvolve(out, ir)[:len(out)]
mix = out * 0.75 + wet / np.max(np.abs(wet)) * np.max(np.abs(out)) * 0.45
mix = mix[:int(TOT * SR)]
fo = int(1.2 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix /= np.max(np.abs(mix)) * 1.05
st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)   # un poco de estéreo
wf.write('noche_de_paz.wav', SR, (st * 32767).astype(np.int16))
print('ok', end_t)
