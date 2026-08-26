class DocumentationAgent:
    def run(self,data): return f"# Documentation\n\n## Overview\n{data.get('analysis','')}"
