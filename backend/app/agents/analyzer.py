class AnalyzerAgent:
    def run(self,data): return {"analysis": f"Feature Summary: {data.get('raw_content','')}"}
