import subprocess
import json
import tempfile

class BanditRunner:

    def run(self, code: str):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".py") as tmp:
            tmp.write(code.encode())
            tmp_path = tmp.name

        result = subprocess.run(
            ["bandit", "-f", "json", tmp_path],
            capture_output=True,
            text=True
        )

        try:
            data = json.loads(result.stdout)
            return data.get("results", [])
        except:
            return []
