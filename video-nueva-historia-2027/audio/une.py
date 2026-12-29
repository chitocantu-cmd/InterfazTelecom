"""une.py salida pausa1,pausa2,pausa3 f1 f2 f3 f4 : une frases con pausas reales (recorta solo silencio)"""
import sys,numpy as np,soundfile as sf
o,p,*F=sys.argv[1:]; p=[float(v) for v in p.split(',')]+[.3]; y=[]
for f,q in zip(F,p):
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); h=int(.01*sr); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); on=np.where(e>.012*np.percentile(e,95))[0]; a=max(0,on[0]*h-int(.06*sr)); b=min(len(x),(on[-1]+1)*h+int(.12*sr)); s=x[a:b].copy(); act=e>.12*np.percentile(e,95); r=np.sqrt((np.concatenate([x[i*h:(i+1)*h] for i in np.where(act)[0]])**2).mean()); s*=.08/r; k=int(.03*sr); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); y+=[s,np.zeros(int(q*sr))]
y=np.concatenate(y)
rng=np.random.default_rng(7); w=np.fft.rfft(rng.standard_normal(len(y))); fr=np.fft.rfftfreq(len(y),1/sr); w*=1/np.sqrt(np.maximum(fr,60))*(fr<7000); t=np.fft.irfft(w,len(y)); y=y+t/t.std()*10**(-64/20)   # aire de cuarto muy tenue: sin él las pausas suenan a corte digital
sf.write(o,y*min(1,.9/np.abs(y).max()),sr); print(o.split('/')[-1],round(len(y)/sr,2),'s')
