const sliders = [...document.querySelectorAll('.confidence-slider')];
const submit = document.getElementById('confidence-submit');

const showValues = () => {
    sliders.forEach((slider) => {
        const row = slider.closest('.confidence-row');
        row.querySelector('.confidence-value').textContent = slider.value + '%';
    });

    const values = sliders.map((s) => Number(s.value));
    const top = Math.max(...values);
    submit.disabled = values.filter((v) => v === top).length > 1;
};

sliders.forEach((slider) => {
    slider.addEventListener('input', () => {
        const others = sliders.filter((s) => s !== slider);
        const rest = 100 - Number(slider.value);
        const othersSum = others.reduce((sum, s) => sum + Number(s.value), 0);

        others.forEach((s) => {
            const share = othersSum ? Number(s.value) / othersSum : 1 / others.length;
            s.value = Math.round(rest * share);
        });

        const total = sliders.reduce((sum, s) => sum + Number(s.value), 0);
        const biggest = others.reduce((a, b) => (Number(a.value) >= Number(b.value) ? a : b));
        biggest.value = Number(biggest.value) + (100 - total);

        showValues();
    });
});

showValues();
