document.getElementById('run-btn').addEventListener('click', async () => {
    const code = document.getElementById('code-editor').value;
    const consoleOut = document.getElementById('console');
    const loading = document.getElementById('loading');

    consoleOut.innerHTML = '';
    consoleOut.className = 'tab-content active';
    loading.classList.remove('hidden');

    try {
        const response = await fetch('/compile', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ code: code })
        });
        
        const data = await response.json();
        
        if (data.success) {
            consoleOut.textContent = data.output;
            consoleOut.classList.add('success');
        } else {
            consoleOut.textContent = (data.output ? data.output + "\n" : "") + data.error;
            consoleOut.classList.add('error');
        }
    } catch (err) {
        consoleOut.textContent = "Error connecting to the compiler backend: " + err.message;
        consoleOut.classList.add('error');
    } finally {
        loading.classList.add('hidden');
    }
});
