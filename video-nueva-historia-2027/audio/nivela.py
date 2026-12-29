"""Automatización de volumen (sin compresor): baja con curvas de ~150 ms las sílabas que sobresalen; luego nivel fijo."""
import sys,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfiltfilt
i,o,obj=sys.argv[1],sys.argv[2],float(sys.argv[3]); x,sr=sf.read(i); x=sosfiltfilt(butter(2,55,'high',fs=sr,output='sos'),x)
h=int(.005*sr); w=int(.05*sr); pw=np.convolve(x**2,np.hanning(w)/np.hanning(w).sum(),'same'); L=10*np.log10(pw+1e-9); u=np.percentile(L[L>np.percentile(L,95)-20],90); g=np.minimum(0,-(L-u)*.75); from scipy.ndimage import minimum_filter1d as mf
g=mf(g[::h],int(.10/.005)); k=np.hanning(int(.15/.005)); g=np.convolve(np.pad(g,len(k)//2,'edge'),k/k.sum(),'valid')[:len(g)]; g=np.interp(np.arange(len(x)),np.arange(len(g))*h,g); y=x*10**(g/20)
y=resample_poly(y,48000//np.gcd(48000,sr),sr//np.gcd(48000,sr)); y*=10**((obj-pl.Meter(48000).integrated_loudness(y))/20); 
from scipy.ndimage import maximum_filter1d as Mf
te=10**(-3.5/20); pk=Mf(np.abs(y),int(.004*48000)); g2=np.minimum(1,te/np.maximum(pk,1e-9)); g2=mf(g2,int(.006*48000)); k2=np.hanning(int(.006*48000)|1); g2=np.convolve(np.pad(g2,len(k2)//2,'edge'),k2/k2.sum(),'valid'); y=y*g2; print('  golpes suavizados: %.2f%% del tiempo, máx %.1f dB'%(100*(g2<.98).mean(),20*np.log10(g2.min())))
tp=20*np.log10(np.abs(resample_poly(y,4,1)).max()); sf.write(o,y,48000,subtype='PCM_24'); print(o.split('/')[-1],'LUFS',obj,'pico real %.1f'%tp,'ajuste máx %.1f dB, afecta %.0f%% del tiempo'%(g.min(),100*(g<-.5).mean()))
