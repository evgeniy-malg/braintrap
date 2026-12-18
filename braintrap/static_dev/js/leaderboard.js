const widget = document.getElementById('leaderboard-widget');
const dataEl = document.getElementById('leaderboards-data');

if (widget && dataEl) {
    const leaderboards = JSON.parse(dataEl.textContent);
    const isAuthenticated = widget.dataset.authenticated === 'true';
    const loginUrl = widget.dataset.loginUrl;
    const bodyEl = document.getElementById('leaderboard-body');
    const scopeBtns = widget.querySelectorAll('.lb-scope-btn');
    const catBtns = widget.querySelectorAll('.lb-cat-btn');
    let currentScope = 'global';
    let currentCat = 'accuracy';

    const percent = (value) => value.toLocaleString('ru-RU', {maximumFractionDigits: 2});

    const formatMetric = (row) => {
        if (currentCat === 'accuracy') {
            return `${percent(row.accuracy)}% <small class="text-secondary">(${row.solved_count}/${row.total_verdicts})</small>`;
        }
        if (currentCat === 'solved') {
            return `${row.solved_count} дел`;
        }
        return `${percent(row.confidence)}%`;
    };

    const {avatarUrl, wingUrl, crownUrl} = widget.dataset;

    const avatar = (look) => {
        const wings = look.wings
            ? `<img src="${wingUrl}" alt="" class="wing wing-left ${look.wings}">
               <img src="${wingUrl}" alt="" class="wing wing-right ${look.wings}">`
            : '';
        const crown = look.frame === 'frame-legend'
            ? `<img src="${crownUrl}" alt="" class="crown">`
            : '';
        return `
            <span class="avatar-wrap avatar-xs ${look.glow}">
                ${wings}
                <span class="avatar ${look.frame}"><img src="${avatarUrl}" alt=""></span>
                ${crown}
            </span>`;
    };

    const placeBadge = (place) => {
        const medal = place <= 3 ? ` place-${place}` : '';
        return `<span class="place-badge${medal}">${place}</span>`;
    };

    const render = () => {
        if (currentScope === 'friends' && !isAuthenticated) {
            bodyEl.innerHTML = `
                <div class="profile-trap-row text-center py-4">
                    <p class="mb-2">Войдите в аккаунт, чтобы приглашать друзей и следить за их прогрессом.</p>
                    <a href="${loginUrl}" class="case-start d-inline-block">Войти →</a>
                </div>`;
            return;
        }

        const list = leaderboards[currentScope][currentCat];
        if (!list.length) {
            const emptyMsg = currentScope === 'friends'
                ? 'В списке друзей пока нет решённых дел. Отправьте инвайт-ссылку другу из профиля!'
                : 'Пока никто не решил ни одного дела. Стань первым!';
            bodyEl.innerHTML = `<div class="profile-trap-row text-center py-3 text-secondary">${emptyMsg}</div>`;
            return;
        }

        bodyEl.innerHTML = list.map((row) => `
            <div class="profile-trap-row leader-row${row.is_me ? ' is-me' : ''}">
                <div class="leader-name">
                    ${placeBadge(row.place)}
                    ${avatar(row.look)}
                    <span class="fw-semibold">
                        ${row.username}${row.is_me ? ' <span class="me-badge">Вы</span>' : ''}
                        ${row.look.title ? `<span class="friend-title">«${row.look.title}»</span>` : ''}
                    </span>
                </div>
                <div class="fw-bold flex-shrink-0 ms-auto">${formatMetric(row)}</div>
            </div>`).join('');
    };

    const switchButtons = (buttons, active) => {
        buttons.forEach((btn) => btn.classList.toggle('active', btn === active));
    };

    scopeBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
            currentScope = btn.dataset.scope;
            switchButtons(scopeBtns, btn);
            render();
        });
    });

    catBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
            currentCat = btn.dataset.cat;
            switchButtons(catBtns, btn);
            render();
        });
    });

    render();
}
