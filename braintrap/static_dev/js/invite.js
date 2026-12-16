const copyButton = document.querySelector('[data-copy-invite]');
const inviteInput = document.getElementById('invite-link-input');

if (copyButton && inviteInput) {
    copyButton.addEventListener('click', () => {
        navigator.clipboard.writeText(inviteInput.value).then(() => {
            const oldText = copyButton.textContent;
            copyButton.textContent = 'Скопировано!';
            setTimeout(() => {
                copyButton.textContent = oldText;
            }, 2000);
        });
    });
}
