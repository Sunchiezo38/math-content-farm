"""Typed OEIS transport and validated snapshot bridge; no silent None results."""
from __future__ import annotations
import hashlib,json,os,time
from datetime import datetime,timezone
from urllib.parse import urlparse
from pydantic import BaseModel,ConfigDict,Field
from app.idea_miner.http import SafeHttpClient,ProviderError
class HTTPTransportResult(BaseModel):
 model_config=ConfigDict(extra='forbid');url:str;method:str='GET';ok:bool;status_code:int|None=None;content_type:str|None=None;body_bytes:int=0;body_sha256:str='';elapsed_ms:float=0;redirects:int=0;client:str;proxy_mode:str;error_kind:str|None=None;error_message_safe:str|None=None;retrieved_at:str
def proxy_environment():
 def redact(v):
  p=urlparse(v);return f'{p.scheme}://{p.hostname or ""}{":"+str(p.port) if p.port else ""}' if p.username else v
 return {k:redact(os.environ[k]) for k in ['HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','http_proxy','https_proxy','all_proxy','no_proxy'] if k in os.environ}
def probe_json(client:SafeHttpClient,url='https://oeis.org/search',query='recurrence'):
 started=time.perf_counter()
 try:
  body=client.get_json(url,provider_id='oeis',allowed_domains={'oeis.org'},params={'q':query,'fmt':'json'})
  if body is None: raise ProviderError('CLIENT_LIBRARY_BUG','client returned None')
  raw=json.dumps(body,sort_keys=True).encode();return HTTPTransportResult(url=url,ok=True,status_code=200,content_type='application/json',body_bytes=len(raw),body_sha256=hashlib.sha256(raw).hexdigest(),elapsed_ms=(time.perf_counter()-started)*1000,client='project',proxy_mode='default',retrieved_at=datetime.now(timezone.utc).isoformat())
 except ProviderError as e:return HTTPTransportResult(url=url,ok=False,client='project',proxy_mode='default',error_kind=e.code,error_message_safe=str(e)[:200],elapsed_ms=(time.perf_counter()-started)*1000,retrieved_at=datetime.now(timezone.utc).isoformat())
class SnapshotEnvelope(BaseModel):
 model_config=ConfigDict(extra='forbid');schema_version:str='1.0';provider:str;request_url:str;query:str;retrieved_at:str;http_status:int;content_type:str;body_sha256:str;body:dict|list
def validate_snapshot(x:SnapshotEnvelope):
 if x.provider!='oeis' or urlparse(x.request_url).scheme!='https' or urlparse(x.request_url).hostname!='oeis.org':raise ValueError('invalid snapshot provider host')
 raw=json.dumps(x.body,sort_keys=True,separators=(',',':')).encode()
 if x.http_status!=200 or len(raw)>1_000_000 or hashlib.sha256(raw).hexdigest()!=x.body_sha256:raise ValueError('invalid snapshot integrity')
 return x
def source_mode(live:HTTPTransportResult,snapshots:list[SnapshotEnvelope]):
 if live.ok:return 'LIVE'
 if snapshots:
  for s in snapshots:validate_snapshot(s)
  return 'SNAPSHOT'
 return 'UNAVAILABLE'
