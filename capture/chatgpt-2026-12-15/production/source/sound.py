import numpy as np
from scipy import signal as s
from scipy.io.wavfile import write
np.random.seed(1)
rate=48000;t=np.arange(rate*30)/rate
def noise(h,l=18):return s.sosfilt(s.butter(3,[l,h],fs=rate,btype='bandpass',output='sos'),np.random.randn(len(t)))*np.sqrt(rate/h)
def sine(f):return np.sin(6.283185*f)
def sat(x):return np.clip(x,0,1)
def env(start,dur):return sat((t-start)*2)*sat((start+dur-t)*1.3)
wind=noise(480)*(.035+t*.002)+noise(2400,500)*.012
a=wind
for j,q in enumerate([36.71,55,73.6,110.3,146.83,220,277.18,329.63]):
 a=a+.19/(1+j*.38)*sine(t*q+.09*sine(t*.43))*env(j*.64,28-j*.65)*(.75+.25*sine(t*.16+j))
speed=sat((25-t)/6)
a+=env(0,25)*(.5+.7*env(6,6))*(noise(156)*.088+noise(3800)*.014+.058*sine(np.cumsum((76+37*speed+2*sine(t*.7))/rate))+.038*sine(np.cumsum((264+82*speed+5*sine(t*.47))/rate)))
for stamp in [5.65,12.12,16.48,20.86,24.19]:
 d=np.maximum(0,t-stamp)
 a+=(1-np.exp(-d*80))*(.49*noise(96)*np.exp(-d*1.2)+.26*noise(660)*np.exp(-d*4)+.13*noise(6200)*np.exp(-d*17)+.44*sine(d*34+2*(1-np.exp(-d*17)))*np.exp(-d*2))
for stamp,f in [(1,587),(1.19,880),(13,440),(13.22,330),(25,587),(25.2,880),(25.6,1174),(27,293.66),(27.3,440),(27.6,587.33)]:
 d=np.maximum(t-stamp,0);a+=.16*(1-np.exp(-d*150))*np.exp(-d*(6 if stamp<27 else 1.6))*(sine(d*f)+.3*sine(d*f*2.002))
a+=noise(5600)*.065*env(24.3,1)
a=np.tanh(a*1.25)*sat(t*2)*sat(30-t)
write('mix.wav',rate,(np.stack([a,a*.85+np.roll(a,650)*.15],1)*31000).astype('int16'))
