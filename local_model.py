"""Local, loopback-only, cost-free OpenAI-compatible endpoint using Transformers.
No API keys or network downloads. Serves a local instruction-tuned safetensors model.
"""
import argparse, json, threading, time, uuid, os
from http.server import BaseHTTPRequestHandler, HTTPServer
os.environ["USE_TF"]="0"
os.environ["USE_FLAX"]="0"
print("Loading torch",flush=True)
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
print("Loading model",flush=True)

ap=argparse.ArgumentParser()
ap.add_argument('--model-dir',required=True)
ap.add_argument('--port',type=int,default=18085)
ap.add_argument('--threads',type=int,default=8)
args=ap.parse_args()
torch.set_num_threads(args.threads)
if torch.cuda.is_available(): device='cuda'; dtype=torch.float16
else: device='cpu'; dtype=torch.float32
tokenizer=AutoTokenizer.from_pretrained(args.model_dir,local_files_only=True,trust_remote_code=False)
model=AutoModelForCausalLM.from_pretrained(args.model_dir,local_files_only=True,trust_remote_code=False,dtype=dtype).to(device).eval()
lock=threading.Lock()

class Handler(BaseHTTPRequestHandler):
 def send_json(self,status,data):
  raw=json.dumps(data,ensure_ascii=False).encode('utf-8');self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  if self.path=='/health':return self.send_json(200,{'status':'ok','model':'ordersafe-local'})
  if self.path=='/v1/models':return self.send_json(200,{'object':'list','data':[{'id':'ordersafe-local','object':'model','owned_by':'local'}]})
  return self.send_json(404,{'error':'Not found'})
 def do_POST(self):
  if self.path!='/v1/chat/completions':return self.send_json(404,{'error':'Not found'})
  try:
   body=json.loads(self.rfile.read(min(int(self.headers.get('Content-Length','0')),1000000)))
   messages=[]
   for m in body['messages']:
    content=m.get('content','')
    if not isinstance(content,str): content=json.dumps(content,ensure_ascii=False)
    messages.append({'role':m['role'],'content':content})
   if body.get('response_format'): messages[0]['content']+='\nOutput valid JSON only. Format: '+json.dumps(body['response_format'],ensure_ascii=False)
   prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
   inputs=tokenizer(prompt,return_tensors='pt').to(device)
   n=inputs['input_ids'].shape[1]
   with lock,torch.inference_mode():
    out=model.generate(**inputs,max_new_tokens=min(300,int(body.get('max_tokens') or 300)),do_sample=False,pad_token_id=tokenizer.eos_token_id)
   content=tokenizer.decode(out[0,n:],skip_special_tokens=True).strip()
   usage={'prompt_tokens':n,'completion_tokens':int(out.shape[1]-n),'total_tokens':int(out.shape[1])}
   oid='chatcmpl-'+uuid.uuid4().hex
   if body.get('stream'):
    base={'id':oid,'object':'chat.completion.chunk','created':int(time.time()),'model':'ordersafe-local'}
    chunks=[{**base,'choices':[{'index':0,'delta':{'role':'assistant','content':content},'finish_reason':None}]},{**base,'choices':[{'index':0,'delta':{},'finish_reason':'stop'}]},{**base,'choices':[],'usage':usage}]
    raw=(''.join('data: '+json.dumps(c,ensure_ascii=False)+'\n\n' for c in chunks)+'data: [DONE]\n\n').encode('utf-8')
    self.send_response(200);self.send_header('Content-Type','text/event-stream');self.send_header('Content-Length',str(len(raw)));self.end_headers(); self.wfile.write(raw)
   else:self.send_json(200,{'id':oid,'object':'chat.completion','created':int(time.time()),'model':'ordersafe-local','choices':[{'index':0,'message':{'role':'assistant','content':content},'finish_reason':'stop'}],'usage':usage})
   print('Generated',usage,flush=True)
  except Exception as e:
   print(type(e).__name__,str(e)[:250],flush=True)
   self.send_json(500,{'error':{'message':str(e)[:250]}})
print('Ready at loopback',args.port,device,flush=True)
HTTPServer(('127.0.0.1',args.port),Handler).serve_forever()


