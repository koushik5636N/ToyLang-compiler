import os
import subprocess
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compile', methods=['POST'])
def compile_code():
    data = request.json
    code = data.get('code', '')
    
    # Save to a temporary file
    tmp_path = "tmp_run.tl"
    with open(tmp_path, "w") as f:
        f.write(code)
        
    try:
        # Run the compiler as a subprocess to capture its complete output
        result = subprocess.run(
            ["python", "compiler.py", tmp_path],
            capture_output=True,
            text=True,
            timeout=10 # Prevent infinite loops
        )
        
        output = result.stdout
        error = result.stderr
        
        return jsonify({
            "success": result.returncode == 0,
            "output": output,
            "error": error
        })
    except subprocess.TimeoutExpired:
        return jsonify({
            "success": False,
            "output": "",
            "error": "Compilation/Execution timed out."
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "output": "",
            "error": str(e)
        })
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
