import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
V={"en":"voices/en_GB-alan-medium.onnx","pt":"voices/pt_PT-tugao-medium.onnx"}
for arg in sys.argv[1:]:
    v,ls,txt=arg.split("|")
    subprocess.run(["python3","-m","piper","-m",V[v],"-f","/tmp/claude-0/s/759593549068/scratchpad/t.wav","--length-scale",ls],input=txt.encode(),capture_output=True)
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","/tmp/claude-0/s/759593549068/scratchpad/t.wav","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language=v)
    print(repr(txt),ls,"->"," ".join(s.text.strip() for s in segs), round(len(a)/16000,2))
