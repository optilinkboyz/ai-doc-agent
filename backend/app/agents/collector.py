class CollectorAgent:
    def run(self,payload): return {"raw_content": payload.get("change","")}
