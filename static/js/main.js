document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyze-form');
    const urlInput = document.getElementById('repo-url');
    const btnText = document.querySelector('.btn-text');
    const loader = document.getElementById('btn-loader');
    const resultsContainer = document.getElementById('results');
    
    // Result elements
    const authScore = document.getElementById('auth-score');
    const compScore = document.getElementById('comp-score');
    const verdictText = document.getElementById('verdict-text');
    const flagsList = document.getElementById('flags-list');
    const debugData = document.getElementById('debug-data');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const url = urlInput.value.trim();
        if (!url) return;

        // UI Loading state
        btnText.style.display = 'none';
        loader.style.display = 'block';
        resultsContainer.classList.add('hidden');
        
        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ repo_url: url })
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                alert(data.error || 'An error occurred during analysis.');
                return;
            }

            // Populate UI
            authScore.textContent = data.authenticity_score;
            compScore.textContent = data.complexity_score;
            verdictText.textContent = data.verdict;
            
            flagsList.innerHTML = '';
            if (data.flags && data.flags.length > 0) {
                data.flags.forEach(flag => {
                    const li = document.createElement('li');
                    li.textContent = flag;
                    flagsList.appendChild(li);
                });
            } else {
                const li = document.createElement('li');
                li.textContent = 'No red flags detected.';
                li.className = 'no-flags';
                flagsList.appendChild(li);
            }
            
            debugData.textContent = JSON.stringify(data.phase_1_debug_data, null, 2);
            
            resultsContainer.classList.remove('hidden');

        } catch (error) {
            alert('Failed to connect to the server. Check console for details.');
            console.error(error);
        } finally {
            // Restore button
            btnText.style.display = 'block';
            loader.style.display = 'none';
        }
    });
});
