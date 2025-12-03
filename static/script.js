async function performSearch() {
    const queryInput = document.getElementById('queryInput');
    const resultsDiv = document.getElementById('results');
    const query = queryInput.value.trim();

    if (!query) return;    
    resultsDiv.innerHTML = '<div class="loading">Searching neural database...</div>';

    try{
        // Send request to backend API
        const response = await fetch(`http://127.0.0.1:8000/search?query=${encodeURIComponent(query)}`);

        if (!response.ok) {
            throw new Error(`Server error! status: ${response.status}`);
        }
        const data = await response.json();

        resultsDiv.innerHTML = ''; // Clear prev results message
        if (data.results.length === 0) {
            resultsDiv.innerHTML = '<div class="loading">No matching games found. Try adjusting your query.</div>';
            return;
        }
        // Display results
        data.results.forEach((item, index)=> {
            const card  = document.createElement('div');
            card.className = 'result-card';

            card.style.animationDelay = `${index * 0.1}s`;
            const score = (item.score * 100).toFixed(1) + '%';

            let displayTitle = "Game Result";
            const titleMatch = item.text.match(/Game Name: (.*?)\n/);
            if (titleMatch) displayTitle = titleMatch[1];
            const formattedText = formatText(item.text);

            card.innerHTML = `
                <div class="card-header">
                    <span class="game-title">${displayTitle}</span>
                    <span class="score-badge">Match: ${score}</span>
                </div>
                <div class="card-content">${formattedText}</div>
            `;
            resultsDiv.appendChild(card);
        });    
    } 
    catch (error) {
        console.error('Error:', error);
        resultsDiv.innerHTML = '<div style="color: #ff3939ff; text-align: center;">Error connecting to server. Is the backend running?</div>';
    }
}

function formatText(text) { // Format text for better readability
    // Remove title sicne alteady displayed
    let content = text.replace(/Game Name: .*?\n/, '');
    content = content.replace(/(Genres:|Community Tags:|Description:)/g, '<span class="label">$1</span>');

    return content;
}

function handleEnterKey(event) { // for better UX, trigger search on Enter key press
    if (event.key === 'Enter') {
        performSearch();
    }
}