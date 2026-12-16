const radarData = document.getElementById('trap-stats-data');
const svg = document.getElementById('radarChart');

const trapData = JSON.parse(radarData.textContent);
const cx = 380;
const cy = 310;
const maxR = 200;
const count = trapData.length;
const ns = 'http://' + 'www.w3.org/2000/svg';

const createEl = (tag, attrs) => {
    const el = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) {
        el.setAttribute(k, v);
    }
    return el;
};

const splitName = (name) => {
    const words = name.split(' ');
    if (words.length < 2) return [name];

    let best = 1;
    for (let k = 1; k < words.length; k++) {
        const left = words.slice(0, k).join(' ').length;
        const right = words.slice(k).join(' ').length;
        const bestLeft = words.slice(0, best).join(' ').length;
        const bestRight = words.slice(best).join(' ').length;
        if (Math.max(left, right) < Math.max(bestLeft, bestRight)) best = k;
    }
    return [words.slice(0, best).join(' '), words.slice(best).join(' ')];
};

const getPoint = (index, radius) => {
    const angle = (Math.PI * 2 * index) / count - Math.PI / 2;
    return {
        x: cx + radius * Math.cos(angle),
        y: cy + radius * Math.sin(angle),
        angle: angle,
    };
};

[0.25, 0.5, 0.75, 1].forEach((level) => {
    const pts = trapData
        .map((_, i) => {
            const p = getPoint(i, maxR * level);
            return `${p.x},${p.y}`;
        })
        .join(' ');

    svg.appendChild(
        createEl('polygon', {
            points: pts,
            fill: 'none',
            stroke: 'rgba(236, 235, 230, 0.25)',
            'stroke-width': '1',
        })
    );
});

trapData.forEach((item, i) => {
    const edge = getPoint(i, maxR);
    svg.appendChild(
        createEl('line', {
            x1: cx,
            y1: cy,
            x2: edge.x,
            y2: edge.y,
            stroke: 'rgba(236, 235, 230, 0.25)',
            'stroke-width': '1',
        })
    );

    const labelPos = getPoint(i, maxR + 24);
    const cos = Math.cos(labelPos.angle);
    const anchor = cos > 0.1 ? 'start' : cos < -0.1 ? 'end' : 'middle';

    const lines = [...splitName(item.name), `${item.resistance}%`];
    const label = createEl('text', {
        x: labelPos.x,
        y: labelPos.y - ((lines.length - 1) * 21) / 2,
        fill: '#ecebe6',
        'font-size': '18',
        'font-weight': '600',
        'font-family': 'inherit',
        'dominant-baseline': 'middle',
        'text-anchor': anchor,
    });
    lines.forEach((text, n) => {
        const line = createEl('tspan', {x: labelPos.x, dy: n ? 21 : 0});
        if (n === lines.length - 1) {
            line.setAttribute('fill', '#f2c94c');
            line.setAttribute('font-weight', '800');
        }
        line.textContent = text;
        label.appendChild(line);
    });
    svg.appendChild(label);
});

const dataPts = trapData
    .map((item, i) => {
        const p = getPoint(i, maxR * (item.resistance / 100));
        return `${p.x},${p.y}`;
    })
    .join(' ');

svg.appendChild(
    createEl('polygon', {
        points: dataPts,
        fill: 'rgba(242, 201, 76, 0.28)',
        stroke: '#f2c94c',
        'stroke-width': '3',
    })
);

trapData.forEach((item, i) => {
    const p = getPoint(i, maxR * (item.resistance / 100));
    svg.appendChild(
        createEl('circle', {
            cx: p.x,
            cy: p.y,
            r: '6',
            fill: '#f2c94c',
        })
    );
});
