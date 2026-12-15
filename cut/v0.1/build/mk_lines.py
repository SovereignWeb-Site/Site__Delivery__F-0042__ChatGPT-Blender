import json,subprocess,wave,sys,os
os.chdir(sys.argv[1]); s=json.load(open("script.json"))
V={"en":"voices/en_GB-alan-medium.onnx","pt":"voices/pt_PT-tugao-medium.onnx"}
out=[]
for grp in ("intro","film"):
  for i,l in enumerate(s[grp]):
    f=f"lines/{grp}{i:02d}.wav"
    subprocess.run(["python3","-m","piper","-m",V[l["voice"]],"-f",f,"--length-scale","1.0" if l["voice"]=="en" else "1.05","--sentence-silence","0.25"],input=l["say"].encode(),check=True,capture_output=True)
    # trim silence
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse","-ar","48000",f.replace(".wav",".t.wav")],check=True)
    w=wave.open(f.replace(".wav",".t.wav")); d=w.getnframes()/w.getframerate()
    room=(l.get("max",99)-l["at"])
    out.append((grp,i,l["at"],round(d,2),round(room,2),"OVER" if d>room else ""))
for o in out: print(*o)
