document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyze-form');
    const urlInput = document.getElementById('repo-url');
    const btnText = document.querySelector('.btn-text');
    const loader = document.getElementById('btn-loader');
    const resultsContainer = document.getElementById('results');
    const errorBanner = document.getElementById('error-banner');
    
    // Result elements
    const authScoreVal = document.getElementById('auth-score');
    const compScore = document.getElementById('comp-score');
    const verdictText = document.getElementById('verdict-text');
    const flagsList = document.getElementById('flags-list');
    const debugData = document.getElementById('debug-data');
    
    // Stats elements
    const statStars = document.getElementById('stat-stars');
    const statForks = document.getElementById('stat-forks');
    const statContributors = document.getElementById('stat-contributors');

    const showError = (message) => {
        errorBanner.innerHTML = '';
        
        const isRateLimit = message && (
            message.toLowerCase().includes('rate limit') || 
            message.toLowerCase().includes('403')
        );

        if (isRateLimit) {
            errorBanner.innerHTML = `
                <strong>GitHub API Rate Limit Exceeded</strong>
                <p>The unauthenticated GitHub API request limit has been reached. Please follow these steps to resolve this:</p>
                <ol style="margin-left: 1.25rem; margin-top: 0.5rem; display: flex; flex-direction: column; gap: 0.25rem;">
                    <li>Generate a Personal Access Token (PAT) on GitHub.</li>
                    <li>Set it as the environment variable <code>GITHUB_TOKEN</code> on your system.</li>
                    <li>Restart the web server.</li>
                </ol>
                <p style="margin-top: 0.5rem; font-size: 0.85rem; opacity: 0.8;">Details: ${message}</p>
            `;
        } else {
            errorBanner.innerHTML = `
                <strong>Error during analysis</strong>
                <p>${message || 'An unexpected error occurred. Please try again.'}</p>
            `;
        }
        
        errorBanner.classList.remove('hidden');
        resultsContainer.classList.add('hidden');
    };

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const url = urlInput.value.trim();
        if (!url) return;

        // UI Loading state
        btnText.style.display = 'none';
        loader.style.display = 'block';
        resultsContainer.classList.add('hidden');
        errorBanner.classList.add('hidden');
        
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
                showError(data.error || 'An error occurred during analysis.');
                return;
            }

            // Populate simple stats
            const stats = data.phase_1_debug_data || {};
            statStars.textContent = stats.stars !== undefined ? stats.stars : 0;
            statForks.textContent = stats.forks !== undefined ? stats.forks : 0;
            statContributors.textContent = stats.contributors_count !== undefined ? stats.contributors_count : 0;
            
            compScore.textContent = data.complexity_score !== undefined ? data.complexity_score : 0;
            authScoreVal.textContent = data.authenticity_score !== undefined ? data.authenticity_score : 0;
            
            // Verdict and Trust styling
            verdictText.textContent = data.verdict;
            
            if (data.authenticity_score >= 80) {
                verdictText.style.color = 'var(--success-text)';
            } else if (data.authenticity_score >= 50) {
                verdictText.style.color = 'var(--warning-text)';
            } else {
                verdictText.style.color = 'var(--danger-text)';
            }

            // Populate Flags
            flagsList.innerHTML = '';
            if (data.flags && data.flags.length > 0) {
                data.flags.forEach(flag => {
                    const li = document.createElement('li');
                    li.className = 'flag-red';
                    li.textContent = `⚠ ${flag}`;
                    flagsList.appendChild(li);
                });
            } else {
                const li = document.createElement('li');
                li.className = 'flag-green';
                li.textContent = '✓ Authentic repository. No typical red flags detected.';
                flagsList.appendChild(li);
            }
            
            // Raw JSON
            debugData.textContent = JSON.stringify(data, null, 2);
            
            // Show results
            resultsContainer.classList.remove('hidden');

            // Smooth scroll into results
            setTimeout(() => {
                resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }, 100);

        } catch (error) {
            showError('Failed to connect to the server. Check console for details.');
            console.error(error);
        } finally {
            // Restore button
            btnText.style.display = 'block';
            loader.style.display = 'none';
        }
    });
});
