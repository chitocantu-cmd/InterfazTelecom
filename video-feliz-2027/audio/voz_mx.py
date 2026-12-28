"""Chatterbox es-MX: nombre|ref.wav|semilla|exageracion|cfg|temp|texto  (una por línea en un archivo)"""
import sys,os,time,random
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/space',R+'/libd']
import torch,numpy as np,soundfile as sf
torch.set_num_threads(4)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k: f
import tqdm as _t
from chatterbox.src.chatterbox.models.t3 import t3 as T3M
T3M.tqdm=lambda x,**k:x
from chatterbox.src.chatterbox import tts as X
from safetensors.torch import load_file
_l=torch.load
def carga(p,*a,**k): return load_file(R+'/m/s3gen_v3.safetensors') if str(p).endswith('s3gen_v3.pt') else _l(p,*a,**k)
torch.load=carga
X.ChatterboxTTS.DEC_COND_LEN=6*24000; t0=time.time(); m=X.ChatterboxTTS.from_local(R+'/m','cpu',t3_filename='t3.safetensors'); print('cargado',round(time.time()-t0),flush=True)
m.t3.tfmr.to(torch.bfloat16)
def pre(mod,a,k):
    if k.get('inputs_embeds') is not None: k['inputs_embeds']=k['inputs_embeds'].to(torch.bfloat16)
    k['output_hidden_states']=True; return a,k
def post(mod,a,o):
    if getattr(o,'hidden_states',None): o.hidden_states=tuple(h.float() for h in o.hidden_states[-1:])
    o.last_hidden_state=o.last_hidden_state.float(); return o
m.t3.tfmr.register_forward_pre_hook(pre,with_kwargs=True); m.t3.tfmr.register_forward_hook(post)
TT=[0]; _inf=m.t3.inference
def inf(*a,**k):
    t=time.time(); r=_inf(*a,**k); TT[0]=time.time()-t; return r
m.t3.inference=inf
ant=None
for l in open(sys.argv[1]):
    l=l.strip()
    if not l: continue
    n,ref,s,ex,cfg,temp,txt=l.split('|',6)
    if ref!=ant: m.prepare_conditionals(ref,exaggeration=float(ex)); ant=ref
    s=int(s); torch.manual_seed(s); random.seed(s); np.random.seed(s); t0=time.time()
    w=m.generate(txt,exaggeration=float(ex),cfg_weight=float(cfg),temperature=float(temp),language_id='es').squeeze(0).numpy(); sf.write(f'{R}/{n}.wav',w,m.sr); print(n,round(len(w)/m.sr,2),'s en',round(time.time()-t0),'t3',round(TT[0]),flush=True)
