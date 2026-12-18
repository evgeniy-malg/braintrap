const range = document.getElementById('guess-range');
const display = document.getElementById('guess-value');

if (range && display) {
    range.addEventListener('input', () => {
        display.textContent = `${range.value}%`;
    });
}
