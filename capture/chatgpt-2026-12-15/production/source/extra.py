import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
rate,x=read('mix.wav')
t=np.arange(len(x))/rate
rng=np.random.default_rng(6)
y=np.zeros_like(t)
def note(time,fr,duration,vol):
 d=np.clip(t-time,0,duration)
 return vol*np.sin(d*fr*2*np.pi)*np.minimum(1,d*95)*np.minimum(1,(duration-d)*18)*np.exp(-d*3)
for time,f in [(11.48,392),(11.68,493.88),(11.88,587.33),(12.25,784),(15.6,587),(15.81,494),(16.02,392),(22.9,1244),(23.12,988),(24.96,659),(25.25,784)]:
 y+=note(time,f,1.42,.16)+note(time,2.006*f,1,.046)+note(time,f*3.015,.5,.022)
for start,f,end,dur in [(8.15,470,590,.17),(8.34,580,490,.133),(8.49,542,725,.24),(8.74,693,512,.85)]:
 u=np.clip((t-start)/dur,0,1)
 phase=np.cumsum(2*np.pi*(f+(end-f)*u+19*np.sin(46*t)+rng.normal(0,29,len(t)))/rate)
 y+=.084*np.minimum(1,14*u)*np.minimum(1,7*(1-u))*(np.sin(phase)+.64*np.sin(2*phase)+.4*np.sin(3*phase)+.34*np.sin(4*phase))
d=t-21.1
y+=sosfilt(butter(2,[160,1300],fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(t)))*.29*np.exp(-d*d*1.3)
a=x.astype(float)/32768
a*=1-.7*np.exp(-((t[:,None]-24.15)/.62)**2)
for j in range(2):a[:,j]+=y+.22*np.roll(y,7000+j*850)+.1*np.roll(y,15600)
write('pt.wav',rate,(np.clip(a,-.99,.99)*32000).astype('int16'))
