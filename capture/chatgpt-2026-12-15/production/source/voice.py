import subprocess as sp,numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt,resample_poly
lines=[(0.55,"Seventeen years ago, the Portuguese research station on Mars went silent."),(6.05,"No distress call. No sign of life."),(10.6,"So we sent our finest investigator."),(14.35,"He picked up the trail almost immediately."),(18.45,"Mission control had declared the station abandoned."),(22.75,"Then we read the message. Gone for coffee. Back soon."),(29.15,"Inside, we found the entire crew."),(33.38,"They were watching Ben fee ka, against Porto."),(38.55,"Our investigator ordered a bee ka, and a Portuguese custard tart."),(45.0,"We asked the captain why nobody had answered the radio."),(50.5,"He pointed to the television."),(53.18,"They were still waiting for the video referee."),(57.12,"Seventeen years. Still checking.")]
rate=48000
voice=np.zeros(rate*60)
for j,(t,s) in enumerate(lines):
 open('say','w').write(s)
 sp.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','flite=textfile=say:voice=awb','-ar','48000','line.wav'],check=True)
 _,a=read('line.wav');a=a.astype(float)/32768
 a=a[np.where(abs(a)>.006)[0][0]-min(600,np.where(abs(a)>.006)[0][0]):np.where(abs(a)>.006)[0][-1]+1200]
 end=lines[j+1][0] if j+1<len(lines) else 60
 speed=max(.94,len(a)/rate/(end-t-.25))
 a=resample_poly(a,100,round(speed*100))
 print(t,s,round(len(a)/rate,2))
 a=sosfilt(butter(2,[105,7100],fs=rate,btype='bandpass',output='sos'),a)
 a=np.tanh(a*.225/np.std(a))
 voice[int(t*rate):int(t*rate)+len(a)]=a
write('narration.wav',rate,voice.astype('float32'))
