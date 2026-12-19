const toggle = document.querySelector('[data-unsolved-toggle]');
const list = document.querySelector('[data-unsolved-list]');
const note = document.querySelector('.all-solved');
const storageKey = 'unsolved:' + location.pathname;

function readState() {
    try {
        return localStorage.getItem(storageKey) === '1';
    } catch {
        return false;
    }
}

function saveState(on) {
    try {
        localStorage.setItem(storageKey, on ? '1' : '0');
    } catch {
        // браузер может запретить хранилище — тогда фильтр просто не запомнится
    }
}

function apply(on) {
    toggle.classList.toggle('active', on);
    list.classList.toggle('hide-solved', on);
    const cards = list.querySelectorAll('.col');
    const hidden = list.querySelectorAll('.col[data-solved]');
    note.hidden = !(on && cards.length && cards.length === hidden.length);
}

if (toggle && list) {
    let on = readState();
    apply(on);
    toggle.addEventListener('click', () => {
        on = !on;
        saveState(on);
        apply(on);
    });
}
