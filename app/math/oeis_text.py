"""Strict, inert parser for official OEIS fmt=text records."""
from __future__ import annotations
import hashlib,re
from pydantic import BaseModel,ConfigDict,Field
class OEISTextRecord(BaseModel):
 model_config=ConfigDict(extra='forbid');oeis_id:str;raw_lines:list[str];fields_by_type:dict[str,list[str]];sequence_terms_raw:str='';sequence_terms:list[int]=[];name:str='';comments:list[str]=[];formula_lines:list[str]=[];keywords:list[str]=[];offset:str='';cross_refs:list[str]=[];references:list[str]=[];links:list[str]=[];author:str='';program_lines_raw:list[str]=[];unknown_lines:list[str]=[];source_query:str='';source_url:str='';body_sha256:str='';retrieved_at:str=''
def parse_text(body:str,*,query='',url=''):
 if len(body.encode())>1_000_000:raise ValueError('body too large')
 groups=[];cur=[]
 for line in body.splitlines():
  if len(line)>4096:raise ValueError('line too long')
  if line.startswith('%I ') and cur:groups.append(cur);cur=[]
  if line.startswith('%'):cur.append(line)
 if cur:groups.append(cur)
 out=[]
 for lines in groups[:60]:
  m=re.match(r'%I\s+(A\d{6})',lines[0]);
  if not m:raise ValueError('malformed A-number')
  f={}
  for l in lines:
   t=l[1:2];v=re.sub(r'^A\d{6}\s+','',l[3:].strip());f.setdefault(t,[]).append(v)
  termsraw=','.join(f.get('S',[])+f.get('T',[])+f.get('U',[]));terms=[int(x) for x in termsraw.split(',') if re.fullmatch(r'-?\d+',x.strip())][:128]
  out.append(OEISTextRecord(oeis_id=m.group(1),raw_lines=lines,fields_by_type=f,sequence_terms_raw=termsraw,sequence_terms=terms,name=' '.join(f.get('N',[])),comments=f.get('C',[]),formula_lines=f.get('F',[])[:32],keywords=[x.strip() for x in ','.join(f.get('K',[])).split(',') if x.strip()],offset=' '.join(f.get('O',[])),cross_refs=f.get('Y',[]),references=f.get('D',[]),links=f.get('H',[]),author=' '.join(f.get('A',[])),program_lines_raw=f.get('p',[])+f.get('t',[])+f.get('o',[]),unknown_lines=[x for k,v in f.items() if k not in 'ISTUNCDFYKH OAp to' for x in v],source_query=query,source_url=url,body_sha256=hashlib.sha256('\n'.join(lines).encode()).hexdigest()))
 return out
