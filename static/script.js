document.addEventListener('DOMContentLoaded', () => {
    const registerBtn = document.getElementById('registerBtn');
    const faceNameInput = document.getElementById('faceName');
    const messageArea = document.getElementById('messageArea');

    registerBtn.addEventListener('click', async () => {
        const name = faceNameInput.value.trim();
        if (!name) {
            showMessage("Please enter a name first.", "error");
            return;
        }

        // feedback UI
        const originalText = registerBtn.querySelector('.btn-text').textContent;
        registerBtn.querySelector('.btn-text').textContent = "Scanning...";
        registerBtn.disabled = true;

        try {
            const response = await fetch('/register_face', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ name: name })
            });

            const data = await response.json();

            if (data.success) {
                showMessage(`Success! Registered ${name}.`, "success");
                faceNameInput.value = '';
            } else {
                showMessage(`Error: ${data.message}`, "error");
            }
        } catch (error) {
            showMessage("System error. Check console.", "error");
            console.error(error);
        } finally {
            registerBtn.querySelector('.btn-text').textContent = originalText;
            registerBtn.disabled = false;
        }
    });

    function showMessage(msg, type) {
        messageArea.textContent = msg;
        messageArea.className = 'message-area ' + type;

        // Clear after 3 seconds
        setTimeout(() => {
            messageArea.textContent = '';
            messageArea.className = 'message-area';
        }, 5000);
    }
});
