import hashlib,json
from app.math.oeis_transport import SnapshotEnvelope,validate_snapshot,source_mode,HTTPTransportResult
def env():
 b=[{'number':1}];raw=json.dumps(b,sort_keys=True,separators=(',',':')).encode();return SnapshotEnvelope(provider='oeis',request_url='https://oeis.org/search?q=recurrence&fmt=json',query='recurrence',retrieved_at='x',http_status=200,content_type='application/json',body_sha256=hashlib.sha256(raw).hexdigest(),body=b)
def test_valid_snapshot_and_auto_fallback():
 s=env();assert validate_snapshot(s)==s;live=HTTPTransportResult(url='https://oeis.org',ok=False,client='x',proxy_mode='default',retrieved_at='x',error_kind='TCP_BLOCKED');assert source_mode(live,[s])=='SNAPSHOT'
def test_invalid_host_or_hash_rejected():
 s=env().model_copy(update={'request_url':'https://evil.test/x'});
 try:validate_snapshot(s);assert False
 except ValueError:pass
def test_live_mode():
 r=HTTPTransportResult(url='https://oeis.org',ok=True,client='x',proxy_mode='default',retrieved_at='x');assert source_mode(r,[])=='LIVE'
