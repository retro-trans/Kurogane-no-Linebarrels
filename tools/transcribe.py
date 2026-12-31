"""Local speech recognition of wav files (faster-whisper; models already on this machine, offline).
python tools/transcribe.py MODEL file.wav ...  -> work/movies/asr_<name>_<model>.json and a listing"""
import json,os,sys
os.environ['HF_HUB_OFFLINE']='1'
import glob,site
for b in glob.glob(os.path.join(os.path.dirname(os.__file__),'site-packages/nvidia/*/bin')): os.add_dll_directory(b);os.environ['PATH']=b+os.pathsep+os.environ['PATH']
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding='utf-8');name=sys.argv[1]
try: m=WhisperModel(name,device='cuda',compute_type='int8_float16');
except Exception as e: print('cpu:',e);m=WhisperModel(name,device='cpu',compute_type='int8')
P='鉄のラインバレル。早瀬浩一、城崎絵美、森次玲二、山下サトル、九条美海、矢島英明、道明寺誠、中島宗美、マキナ、アルマ、加藤機関、JUDA、オーバーライド、ヴァーダント、ヘリオス、シャングリラ、久嵩、石神'
for f in sys.argv[2:]:
    s,i=m.transcribe(f,language='ja',word_timestamps=True,vad_filter=False,beam_size=5,initial_prompt=P,condition_on_previous_text=False)
    r=[(round(x.start,2),round(x.end,2),x.text,round(x.avg_logprob,2),round(x.no_speech_prob,2)) for x in s];n=os.path.basename(f)[:-4]
    json.dump(r,open('work/movies/asr_%s_%s.json'%(n,name.split('/')[-1]),'w',encoding='utf-8'),ensure_ascii=False,indent=0);print('==',n);[print(*x) for x in r]
