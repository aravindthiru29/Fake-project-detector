import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Ensure the root directory is in the sys.path so we can import services
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, render_template
from services.github_service import GitHubService
from services.analysis_service import AnalysisService

# Initialize the Flask application
app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), 'static')
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_repo():
    data = request.get_json()
    if not data or 'repo_url' not in data:
        return jsonify({"error": "repo_url is required"}), 400

    repo_url = data['repo_url']
    
    # Phase 1: GitHub Data Extraction
    github_service = GitHubService()
    try:
        repo_data = github_service.extract_data(repo_url)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
        
    try:
        # Phase 2: Heuristic Engine
        analysis_service = AnalysisService()
        flags = analysis_service.analyze_heuristics(repo_data)
        
        # Phase 3: README NLP Analysis
        try:
            from services.nlp_service import NLPService
            nlp_service = NLPService()
            readme_text = repo_data.get("readme_text", "")
            nlp_score = nlp_service.analyze_readme_similarity(readme_text)
            if nlp_score > 0.8:
                flags.append("README is highly similar to known tutorial projects.")
        except Exception as e:
            nlp_score = 0
            print(f"WARNING: NLP analysis skipped due to error: {e}")
            
        # Phase 4: Code Complexity AST (Abstract Syntax Tree) and Text Analysis
        source_exts = ('.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.go', '.rb', '.php', '.rs')
        source_files = [f for f in repo_data.get("file_structure", []) if f.endswith(source_exts)]
        raw_files = github_service.fetch_source_files(repo_url, source_files)
        complexity_data = analysis_service.analyze_code_complexity(raw_files)
        comp_score = complexity_data.get("score", 0)
        
        if complexity_data.get("shallow_ml"):
            flags.append("Shallow ML detected: model.fit() called without preprocessing.")
    except Exception as e:
        return jsonify({"error": f"Error during analysis phases: {str(e)}"}), 500
        
    # Basic logic to adjust verdict/scores for now
    auth_score = 100 - (len(flags) * 25)
    auth_score = max(0, auth_score)

    verdict = "Pending further analysis"
    if len(flags) >= 2:
        verdict = "Likely tutorial-based or low-effort project"
    elif len(flags) == 0:
        verdict = "Looks authentic so far"
    elif comp_score > 60:
        verdict = "Complex logic detected, leaning authentic"

    return jsonify({
        "authenticity_score": auth_score,
        "complexity_score": comp_score,
        "flags": flags,
        "verdict": verdict,
        "phase_1_debug_data": repo_data,
        "phase_4_debug_data": complexity_data
    })

if __name__ == '__main__':
    app.run(debug=True)
