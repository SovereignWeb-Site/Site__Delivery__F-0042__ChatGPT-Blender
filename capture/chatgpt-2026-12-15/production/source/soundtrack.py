import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
r,v=read('narration.wav')
_,orig=read('pt.wav')
t=np.arange(len(v))/r
rng=np.random.default_rng(93)
def sat(a):return a.clip(0,1)
def env(a,b,f=.05):return sat((t-a)/f)*sat((b-t)/f)
def noise(l,h):
 a=sosfilt(butter(3,[l,h],fs=r,btype='bandpass',output='sos'),rng.normal(size=len(t)));return a/a.std()
def sine(f):return np.sin(6.2831853*f)
bg=np.zeros((len(t),2))
bg[:len(orig)]=orig/32768*.27
s=env(26.3,29.54,.32)*(.046*sine(62*t+4*sine(.51*t))+.021*noise(100,2800)+.033*sine(187*t+6*sine(.51*t)))
for a in [26.31,29.51]:
 u=(t-a).clip(0);s+=env(a,a+.46,.004)*np.exp(-u*15)*(.19*noise(35,185)+.13*sine(86*u))
for j in range(2):
 crowd=noise(220,1400)*.49+noise(900,3300)*.18+noise(90,355)*.48
 bg[:,j]+=crowd*env(27.1,59.8,2)*(.023+.096*env(35,38.3,.65)+.045*env(51.6,53.2,.38))
for a in [35.2,35.41,35.72,36.24,36.5,37.2,51.84,52.04]:
 u=(t-a).clip(0);s+=env(a,a+.22,.003)*np.exp(-u*32)*noise(620,6400)*.09
for a,f in [(29.6,1180),(29.8,870),(41.1,1570),(42.7,1814),(52,685),(52.18,512),(56.83,669),(57,501)]:
 u=(t-a).clip(0);s+=env(a,a+1,.005)*np.exp(-u*6)*.064*(sine(f*u)+.42*sine(f*2.01*u))
for j in range(52):
 a=28+j*.536;u=(t-a).clip(0);f=[293.66,349.23,440,523.25,440,392,329.63,220,261.63,329.63,392,493.88,392,329.63,293.66,220][j%16]
 idx=(t>=a)&(t<a+1.5);u=u[idx];s[idx]+=.034*sat(u*150)*np.exp(-u*3.6)*(sine(f*u)+.28*sine(f*2.008*u)+.47*sine(f*u/2))
for j in range(2):bg[:,j]+=s+.94*v+.052*np.roll(v,5100+128*j)
write('finalmix.wav',r,(np.tanh(bg*1.14)*env(0,60,.37)[:,None]*31000).astype('int16'))
