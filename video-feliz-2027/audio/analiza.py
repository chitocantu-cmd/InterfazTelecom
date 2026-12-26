"""Medidas objetivas de una mezcla: sonoridad por sección, balance espectral y armonía por compás."""
import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
x, sr = sf.read(sys.argv[1], always_2d=True); m = x.mean(1)
secs = [(0,1.5),(1.5,3.5),(3.5,5.5),(5.5,9.5),(9.5,13.2),(13.25,13.48),(13.5,15.5),(15.5,19.5),(19.5,21.5),(21.5,25.5),(25.5,28.4)]
bands = [(20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
print("sección       rms  L-R  | " + " ".join(f"{a:>5}" for a, _ in bands))
for a, b in secs:
    s = m[int(a*sr):int(b*sr)]; S = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; f = np.fft.rfftfreq(len(s), 1/sr); T = S.sum()
    y = x[int(a*sr):int(b*sr)]; w = 20*np.log10(np.abs(y[:,0]-y[:,1]).std()/ (s.std()+1e-9)+1e-9)
    print(f"{a:5.1f}-{b:5.1f} {20*np.log10(s.std()+1e-9):6.1f} {w:5.1f} | " + " ".join(f"{10*np.log10(S[(f>=p)&(f<q)].sum()/T+1e-9):5.1f}" for p, q in bands))
names = "C C# D D# E F F# G G# A A# B".split()
for a in [1.5,3.5,5.5,7.5,9.5,11.5,13.5,15.5,17.5,19.5,21.5,23.5,24.5,25.5]:
    s = m[int((a+.1)*sr):int((a+(.9 if a in (23.5,24.5) else 1.6))*sr)]; S = np.abs(np.fft.rfft(s*np.hanning(len(s)), 2**18)); f = np.fft.rfftfreq(2**18, 1/sr)
    k = (f > 110) & (f < 2000); c = np.zeros(12); np.add.at(c, np.round(69 + 12*np.log2(f[k]/440)).astype(int) % 12, S[k]**2); c /= c.max()
    print(a, " ".join(f"{names[i]}:{c[i]:.2f}" for i in np.argsort(-c)[:7]))
