def run_lineage_qa(manifest:dict)->dict:
    required=("run_id","git_sha","concept","hook","script","storyboard","tts","artifacts","qa_summary"); missing=[k for k in required if not manifest.get(k)]
    return {"status":"PASS" if not missing else "FAIL","missing":missing}
