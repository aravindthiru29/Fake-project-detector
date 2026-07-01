from typing import Dict, Any, List

class AnalysisService:
    def __init__(self):
        pass

    def analyze_heuristics(self, repo_data: Dict[str, Any]) -> List[str]:
        """
        Phase 2: Heuristic Engine
        """
        flags = []
        
        # Rule 1: <5 commits -> suspicious
        commit_count = repo_data.get("recent_commits_count", 0)
        if commit_count < 5:
            flags.append("Suspiciously low commit count (< 5).")
            
        # Rule 2: Commits in a single day -> likely copied
        commits = repo_data.get("commits_sample", [])
        if commits:
            dates = set()
            for c in commits:
                date_str = c.get("date")
                if date_str:
                    # Extract just the YYYY-MM-DD part from ISO date
                    dates.add(date_str[:10])
            
            if len(dates) == 1 and commit_count >= 2:
                flags.append("All recent commits were made on a single day. Likely bulk-copied or tutorial project.")
                
        # Rule 3: No README -> low effort
        files = repo_data.get("file_structure", [])
        has_readme = any(f.lower() == 'readme.md' for f in files)
        if not has_readme:
            flags.append("No README.md found. Low effort or incomplete project.")
            
        return flags

    def analyze_code_complexity(self, source_files: Dict[str, str]) -> Dict[str, Any]:
        """
        Phase 4: Code Complexity Analysis
        Uses AST for Python, and fallback text-analysis for others.
        """
        import ast
        import re
        total_functions = 0
        total_classes = 0
        max_depth = 0
        ml_fit_calls = 0
        preprocessing_keywords = ['StandardScaler', 'MinMaxScaler', 'train_test_split', 'fillna', 'dropna']
        has_preprocessing = False
        
        for filename, code in source_files.items():
            if not code:
                continue
            
            # Rough depth estimation via indentation
            lines = code.split('\n')
            for line in lines:
                spaces = len(line) - len(line.lstrip(' '))
                depth = spaces // 4
                if depth > max_depth:
                    max_depth = depth

            if filename.endswith('.py'):
                try:
                    tree = ast.parse(code)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            total_functions += 1
                        elif isinstance(node, ast.ClassDef):
                            total_classes += 1
                        elif isinstance(node, ast.Call):
                            if isinstance(node.func, ast.Attribute) and node.func.attr == 'fit':
                                ml_fit_calls += 1
                        elif isinstance(node, ast.Name):
                            if node.id in preprocessing_keywords:
                                has_preprocessing = True
                except SyntaxError:
                    continue
            else:
                # Basic text analysis for non-Python languages
                func_matches = re.findall(r'\b(function|def|void|int|String|public|private)\s+\w+\s*\(', code)
                total_functions += len(func_matches)
                class_matches = re.findall(r'\bclass\s+\w+', code)
                total_classes += len(class_matches)
                
        # Calculate a score 0-100
        score = 0
        if total_functions > 2: score += 20
        if total_classes > 0: score += 20
        if max_depth >= 2: score += 20
        if total_functions > 10 or total_classes > 3: score += 20
        
        # ML specific logic
        if ml_fit_calls > 0:
            if has_preprocessing:
                score += 20
            else:
                pass # Shallow ML penalty
        else:
            if max_depth >= 3: score += 20
            
        return {
            "score": min(100, score),
            "total_functions": total_functions,
            "total_classes": total_classes,
            "max_depth": max_depth,
            "shallow_ml": ml_fit_calls > 0 and not has_preprocessing
        }

    def analyze_dataset(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 5: Dataset Analysis
        """
        pass
