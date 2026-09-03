from app.idea_miner.http import SafeHttpClient
from app.math.oeis_transport import probe_json,proxy_environment
import json
print(json.dumps({'project_client':probe_json(SafeHttpClient()).model_dump(),'proxy_environment':proxy_environment()},indent=2))
