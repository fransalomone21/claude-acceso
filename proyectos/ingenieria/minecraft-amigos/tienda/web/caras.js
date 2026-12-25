// La cara de cada mundo (colores, dibujo y animacion corta) y el icono de cada tipo de mod. Todo SVG propio, sin imagenes ajenas ni
// nada de internet, con el mismo trazo de tinta que los logos de tienda/iconos/dibujar.py. Los colores los lleva tambien Minecraft.exe.
const TINTA = '#1c1622';
const CARAS = {
  conejitos: { t: 'Conejitos', mundo: '#ff9db5', mundo2: '#2b2455' },
  gatito: { t: 'Gatito', mundo: '#ffb35c', mundo2: '#4a2338' },
  vegeta: { t: 'Vegeta', mundo: '#ffcf3f', mundo2: '#16276b' },
  espacio: { t: 'Espacio', mundo: '#7fd8ff', mundo2: '#15204a' },
  castillo: { t: 'Castillo', mundo: '#c9b0ff', mundo2: '#332a55' },
  granja: { t: 'Granja', mundo: '#c3dd62', mundo2: '#2c4726' }
};
function caraDe(m) {   // la elegida; si no, por el nombre de los mundos de siempre
  if (m && CARAS[m.icono]) return m.icono;
  const n = ((m && (m.id + ' ' + m.nombre)) || '').toLowerCase();
  return n.includes('conejit') ? 'conejitos' : n.includes('apretundo') ? 'gatito' : n.includes('vegeta') ? 'vegeta' : 'granja';
}
function pintarCara(id) { const c = CARAS[id], r = document.documentElement.style; r.setProperty('--mundo', c.mundo); r.setProperty('--mundo2', c.mundo2); }

// --- las fiestas: una fila por fecha (mes-dia, de y a inclusive; puede cruzar el anio). Para sacarlas todas: FIESTAS = [] ---
// cae: lo que cae sobre la cara; gorro: lo que llevan puesto; luces: guirnalda; fuegos: fuegos artificiales. Para mirar otra fecha: ?hoy=2026-12-31
const FIESTAS = [
  { de: '12-08', a: '01-06', cae: 'nieve', gorro: 'navidad', luces: true },
  { de: '12-31', a: '01-01', fuegos: true },
  { de: '02-14', a: '02-14', cae: 'corazones' },
  { de: '10-31', a: '10-31', gorro: 'bruja' }
];
function fiesta() {   // todo lo que toca hoy, junto; se mira en cada dibujo, asi cambia solo si la app quedo abierta
  const p = /^\d{4}-(\d\d-\d\d)$/.exec(new URLSearchParams(location.search).get('hoy') || ''), d = new Date();
  const hoy = p ? p[1] : String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  return Object.assign({}, ...FIESTAS.filter(f => f.de <= f.a ? f.de <= hoy && hoy <= f.a : hoy >= f.de || hoy <= f.a));
}

const T = `stroke="${TINTA}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"`;
const GORROS = {   // apoyado en (0,0), de unos 30 de ancho
  navidad: `<path d="M-13 -2q1 -24 17 -25q14 0 17 15q-8 -7 -11 -4q3 6 3 14z" fill="#e4413d" ${T} style="stroke-width:3"/><rect x="-16" y="-6" width="32" height="9" rx="4.5" fill="#fff" ${T} style="stroke-width:3"/><circle cx="22" cy="-10" r="5.5" fill="#fff" ${T} style="stroke-width:3"/>`,
  bruja: `<path d="M-11 -3l9 -30l12 5l-4 4l6 21z" fill="#5b3f9a" ${T} style="stroke-width:3"/><path d="M-10 -8h20l1 5h-22z" fill="#ff9a3d"/><ellipse cx="0" cy="0" rx="21" ry="5" fill="#5b3f9a" ${T} style="stroke-width:3"/>`
};
const gorro = (x, y, e = 1, gira = 0) => { const g = fiesta().gorro; return g ? `<g class="gorro" transform="translate(${x} ${y}) rotate(${gira}) scale(${e})">${GORROS[g]}</g>` : ''; };
const LUCES = ['#ff5c57', '#ffcf3f', '#6fdc6a', '#6cc9ff'];
const luces = cables => !fiesta().luces ? '' : cables.map(([x, y, x2, y2]) => {   // cada cable cuelga un poco entre sus dos puntas
  const n = Math.round(Math.hypot(x2 - x, y2 - y) / 13), cx = (x + x2) / 2, cy = (y + y2) / 2 + 18, en = t => [(1 - t) ** 2 * x + 2 * t * (1 - t) * cx + t * t * x2, (1 - t) ** 2 * y + 2 * t * (1 - t) * cy + t * t * y2];
  return `<path d="M${x} ${y}Q${cx} ${cy} ${x2} ${y2}" fill="none" stroke="${TINTA}" stroke-width="2"/>` + Array.from({ length: n - 1 }, (_, i) => { const [a, b] = en((i + 1) / n); return `<circle cx="${a.toFixed(1)}" cy="${(b + 3).toFixed(1)}" r="3.6" fill="${LUCES[i % 4]}" class="late" style="animation-delay:${-(i % 4) * .6}s"/>`; }).join('');
}).join('');
const estrellas = (n, semilla, alto) => Array.from({ length: n }, (_, i) => {
  const x = (i * 97 + semilla * 53) % 600, y = (i * 61 + semilla * 29) % alto, r = 1 + (i * 7 + semilla) % 3 * .6;
  return `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" class="late" style="animation-delay:${(i % 7) * -.5}s"/>`;
}).join('');
const conejo = (x, y, color, oreja, espera, espejo) => `<g transform="translate(${x} ${y}) scale(${espejo ? -1 : 1} 1)"><ellipse cx="0" cy="2" rx="27" ry="5" fill="#0004"/><g class="salta" style="animation-delay:${espera}s">
  <circle cx="-27" cy="-17" r="9" fill="#fff" ${T}/><ellipse cx="-4" cy="-19" rx="26" ry="19" fill="${color}" ${T}/>
  <g transform="rotate(-14 14 -50)"><ellipse cx="12" cy="-70" rx="7.5" ry="20" fill="${color}" ${T}/><ellipse cx="12" cy="-68" rx="2.5" ry="12" fill="${oreja}"/></g>
  <g transform="rotate(12 22 -50)"><ellipse cx="25" cy="-70" rx="7.5" ry="20" fill="${color}" ${T}/><ellipse cx="25" cy="-68" rx="2.5" ry="12" fill="${oreja}"/></g>
  <circle cx="19" cy="-41" r="18" fill="${color}" ${T}/><path d="M21 -44q3.5 -4.5 7 0" fill="none" ${T} style="stroke-width:3"/><circle cx="17" cy="-35" r="4" fill="${oreja}"/><path d="M34 -39l4 0l-2 3z" fill="${TINTA}"/>${gorro(20, -57, .85, 8)}
  <ellipse cx="-15" cy="-4" rx="12" ry="5.5" fill="${color}" ${T}/><ellipse cx="13" cy="-4" rx="8" ry="5" fill="${color}" ${T}/></g></g>`;
const cohete = (x, y, e, clase) => `<g transform="translate(${x} ${y}) scale(${e})"><g class="${clase}"><g transform="rotate(24)"><path d="M-7 27q7 26 14 0z" fill="#ffcf3f" class="late" style="animation-duration:.35s"/><path d="M-11 13l-11 15l13 -4zM11 13l11 15l-13 -4z" fill="#e4574f" ${T}/>
  <path d="M0 -38q17 17 13 58h-26q-4 -41 13 -58z" fill="#f2f4fa" ${T}/><path d="M0 -38q9 9 11 21h-22q2 -12 11 -21z" fill="#e4574f" ${T}/><circle cx="0" cy="-3" r="6" fill="#7fd8ff" ${T}/>${gorro(0, -31, .62)}</g></g></g>`;
const luna = (x, y, r, c) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/><g fill="#0002"><circle cx="${x - r * .35}" cy="${y - r * .3}" r="${r * .2}"/><circle cx="${x + r * .3}" cy="${y + r * .1}" r="${r * .27}"/><circle cx="${x - r * .2}" cy="${y + r * .45}" r="${r * .14}"/></g>`;
const lomas = (a, b) => { if (fiesta().cae === 'nieve') { a = '#a9b8da'; b = '#eef3fb'; } return `<path d="M0 172q90 -38 190 -10t200 -8t210 4v70h-600z" fill="${a}"/><path d="M0 192q140 -22 300 -4t300 -8v40h-600z" fill="${b}"/>`; };
const flor = (x, y, c) => `<path d="M${x} ${y}v-11" stroke="#3c7a3a" stroke-width="3"/><circle cx="${x}" cy="${y - 14}" r="4.5" fill="${c}"/><circle cx="${x}" cy="${y - 14}" r="1.8" fill="#ffcf3f"/>`;
const bloque = (x, y, arriba, lado, extra = '') => `<g transform="translate(${x} ${y})"><path d="M0 0l24 -12l24 12l-24 12z" fill="${arriba}" ${T}/><path d="M0 0v28l24 12v-28z" fill="${lado}" ${T}/><path d="M48 0v28l-24 12v-28z" fill="${lado}" ${T}/><path d="M48 0v28l-24 12v-28z" fill="#0003"/>${extra}</g>`;
const trigo = (x, y, i) => `<g class="mece" style="animation-delay:${-i * .3}s"><path d="M${x} ${y}q2 -16 0 -30" fill="none" stroke="#c79a2e" stroke-width="3"/><ellipse cx="${x}" cy="${y - 31}" rx="4" ry="9" fill="#ffd45c"/></g>`;

const DIBUJOS = {
  conejitos: () => estrellas(34, 3, 140) + luna(505, 66, 40, '#ffe3ec') + `<g class="flota"><ellipse cx="322" cy="52" rx="29" ry="7" fill="none" stroke="#c9b0ff" stroke-width="4" transform="rotate(-18 322 52)"/><circle cx="322" cy="52" r="15" fill="#8f7be0"/></g>`
    + cohete(415, 92, .82, 'sube') + lomas('#46588f', '#5b9a58') + flor(300, 196, '#fff') + flor(386, 203, '#ff9db5') + flor(566, 200, '#fff') + flor(252, 205, '#ffcf3f')
    + conejo(455, 200, '#fbf7f4', '#ff9db5', 0) + conejo(534, 206, '#e8893a', '#ffd0a8', -1.1, true),
  gatito: () => `<circle cx="470" cy="92" r="58" fill="#ff8d5c"/><circle cx="470" cy="92" r="76" fill="#ff8d5c" opacity=".25" class="late"/>` + lomas('#7a3550', '#543048')
    + bloque(372, 162, '#7ac555', '#8d5f3c') + bloque(420, 162, '#5fe0dc', '#48b7bd') + bloque(468, 162, '#e8584f', '#c8433d', `<path d="M4 12l20 10v9l-20 -10zM44 12l-20 10v9l20 -10z" fill="#fff"/>`) + bloque(444, 122, '#ffcf3f', '#dca52a')
    + `<g transform="translate(468 116)"><g class="cola"><path d="M20 -2q34 -2 26 -30" fill="none" stroke="${TINTA}" stroke-width="15" stroke-linecap="round"/><path d="M20 -2q34 -2 26 -30" fill="none" stroke="#8d6b4c" stroke-width="8" stroke-linecap="round"/></g>
       <path d="M-22 4q-4 -42 22 -42t24 42z" fill="#8d6b4c" ${T}/><path d="M-22 -50l-3 -24l17 11h16l17 -11l-3 24q0 21 -22 21t-22 -21z" fill="#8d6b4c" ${T}/><g class="pestanea"><circle cx="-9" cy="-48" r="5" fill="#a9e23f"/><circle cx="9" cy="-48" r="5" fill="#a9e23f"/><path d="M-9 -52v8M9 -52v8" stroke="${TINTA}" stroke-width="3"/></g><path d="M-3 -40h6l-3 4z" fill="#ff9db5"/>${gorro(0, -61, .95, -6)}</g>`,
  vegeta: () => `<g class="late" style="animation-duration:.9s" opacity=".5"><path d="M470 6l24 46l34 -30l-6 50l44 -8l-30 44l36 32l-46 6l10 60h-132l10 -60l-46 -6l36 -32l-30 -44l44 8l-6 -50l34 30z" fill="#ffcf3f"/></g>` + estrellas(16, 5, 90)
    + `<path d="M0 186l70 -30l60 18l90 -26l80 28l70 -14l90 16l140 -20v62h-600z" fill="#8a4a2c"/><path d="M0 204l160 -14l170 12l270 -10v28h-600z" fill="#a85f34"/>
       <g transform="translate(470 196)"><path d="M-34 0l6 -46l28 -12l28 12l6 46z" fill="#2442a0" ${T}/><path d="M-20 0l2 -40l18 -8l18 8l2 40z" fill="#f2f4fa" ${T}/><path d="M-16 -14h32" stroke="#ecb628" stroke-width="7"/><path d="M-22 -62q0 -28 22 -28t22 28q-4 20 -22 22q-18 -2 -22 -22z" fill="#f4c498" ${T}/>
       <path d="M-25 -66l-16 -34l19 8l-9 -36l20 21l11 -34l11 34l20 -21l-9 36l19 -8l-16 34l-9 -14l-16 13l-16 -13z" fill="#16121c" ${T}/><path d="M-15 -66l11 6M15 -66l-11 6" ${T}/><circle cx="-8" cy="-59" r="2.5" fill="${TINTA}"/><circle cx="8" cy="-59" r="2.5" fill="${TINTA}"/><path d="M-6 -47l12 -2" ${T} style="stroke-width:3"/>${gorro(1, -121, .95, 10)}</g>`,
  espacio: () => estrellas(48, 2, 190) + `<g class="flota"><circle cx="500" cy="62" r="42" fill="#3f8fe0"/><path d="M468 50q18 -20 36 -10t20 10q-8 14 -26 8t-30 -8zM480 84q20 -10 40 2q-18 18 -40 -2z" fill="#6fcf6a"/><circle cx="500" cy="62" r="50" fill="#7fd8ff" opacity=".16"/>${gorro(473, 31, 1.05, -38)}</g>`
    + cohete(392, 92, 1.1, 'sube') + `<path d="M0 190q300 -52 600 -8v40h-600z" fill="#b9bfd4"/><g fill="#0002"><ellipse cx="330" cy="192" rx="28" ry="7"/><ellipse cx="452" cy="201" rx="40" ry="8"/><ellipse cx="556" cy="190" rx="18" ry="5"/></g>`,
  castillo: () => estrellas(26, 4, 130) + luna(380, 52, 26, '#efe6ff') + gorro(374, 30, .95, -12) + lomas('#4b3f7a', '#3c5b4c')
    + `<g ${T} fill="#9a92b8"><path d="M412 200v-92h26v-12h12v12h14v-12h12v12h28v-12h12v12h14v-12h12v12h26v92z"/><path d="M400 200v-124h-6v-16h10v8h10v-8h12v8h10v-8h10v16h-6v124z"/><path d="M524 200v-124h-6v-16h10v8h10v-8h12v8h10v-8h10v16h-6v124z"/></g><path d="M466 200v-32q16 -22 32 0v32z" fill="#4a2f22" ${T}/>
       <g fill="#ffcf3f" class="late"><path d="M415 116v-14q5 -6 10 0v14zM539 116v-14q5 -6 10 0v14z"/></g><path d="M420 60v-34M544 60v-34" ${T}/><g fill="#e4574f"><path class="ondea" d="M421 27q14 -7 28 1q-12 7 -28 11z"/><path class="ondea" d="M545 27q14 -7 28 1q-12 7 -28 11z"/></g>` + luces([[448, 76, 518, 76], [410, 108, 440, 150], [554, 108, 524, 150]]),
  granja: () => `<circle cx="352" cy="50" r="24" fill="#ffd45c"/><circle cx="352" cy="50" r="36" fill="#ffd45c" opacity=".22" class="late"/><g fill="#fff" opacity=".7" class="pasea"><ellipse cx="440" cy="34" rx="30" ry="9"/><ellipse cx="458" cy="27" rx="18" ry="10"/></g>` + lomas('#4c7a43', '#6a9a45')
    + `<path d="M452 190v-62l42 -32l42 32v62z" fill="#c8433d" ${T}/><path d="M444 132l50 -40l50 40" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><path d="M476 190v-36h36v36z" fill="#8c2c2a" ${T}/><path d="M476 154l36 36M512 154l-36 36" stroke="#fff" stroke-width="4"/><circle cx="494" cy="124" r="9" fill="#ffe9b8" ${T}/>` + luces([[446, 134, 494, 96], [494, 96, 542, 134]]) + gorro(494, 93, 1)
    + Array.from({ length: 15 }, (_, i) => trigo(250 + i * 13, 206 + (i % 3) * 3, i)).join('') + Array.from({ length: 4 }, (_, i) => trigo(556 + i * 12, 206, i)).join('')
};
const dibujo = id => `<svg class="dibujo" viewBox="0 0 600 220" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">${DIBUJOS[id]()}</svg>` + encima();

// Lo que va encima de cualquier cara. Lo que cae son dos capas con un dibujito repetido que bajan un azulejo justo: las mueve la placa
// de video sin redibujar nada, para una compu sin placa. Quien pidio menos movimiento en Windows lo ve quieto (casa.css).
const COPO = (x, y, r, o) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" opacity="${o}"/>`;
const CORAZON = (x, y, e) => `<path transform="translate(${x} ${y}) scale(${e})" d="M0 5q-9 -6 -6 -11q4 -4 6 1q2 -5 6 -1q3 5 -6 11z" fill="#ff6f91" opacity=".85"/>`;
const CAE = {
  nieve: [[[12, 20], [74, 62], [38, 118], [96, 158], [20, 190], [140, 32], [186, 96], [128, 134], [212, 176], [246, 48], [168, 186], [228, 128]].map(([x, y], i) => COPO(x, y, 2 + i % 3 * .5, .92)).join(''),
          [[30, 14], [88, 44], [10, 88], [58, 134], [102, 92], [44, 182], [150, 70], [118, 166], [196, 22], [174, 118], [236, 84], [214, 150], [250, 12], [140, 108]].map(([x, y], i) => COPO(x, y, 1.1 + i % 3 * .25, .65)).join('')],
  corazones: [CORAZON(24, 40, 1.1) + CORAZON(104, 150, .9) + CORAZON(200, 80, 1), CORAZON(56, 90, .6) + CORAZON(150, 30, .5) + CORAZON(226, 170, .55)]
};
const azulejo = d => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="260" height="200">${d}</svg>`)}")`;
const FUEGOS = [[430, 48, '#ffcf3f', 0], [545, 66, '#ff6f91', -.9], [350, 72, '#7fd8ff', -1.7], [488, 100, '#a9e27a', -2.3]];
function encima() {
  const f = fiesta();
  return (f.cae ? `<i class="cae" aria-hidden="true">${CAE[f.cae].map(d => `<i style='background-image:${azulejo(d)}'></i>`).join('')}</i>` : '')
    + (f.fuegos ? `<svg class="fuegos" viewBox="0 0 600 220" preserveAspectRatio="xMaxYMin meet" aria-hidden="true">${FUEGOS.map(([x, y, c, e]) => `<g transform="translate(${x} ${y})"><g class="fuego" style="animation-delay:${e}s">${Array.from({ length: 12 }, (_, i) => `<path transform="rotate(${i * 30})" d="M0 -${i % 2 ? 14 : 18}v-${i % 2 ? 12 : 20}" stroke="${i % 2 ? '#fff' : c}" stroke-width="3.5" stroke-linecap="round"/>`).join('')}<circle r="4" fill="#fff"/></g></g>`).join('')}</svg>` : '');
}
document.head.append(Object.assign(document.createElement('style'), { textContent: `
  .cae { position:absolute; inset:0; overflow:hidden; pointer-events:none; -webkit-mask-image:linear-gradient(90deg, #0005, #000 42%); } .cae > i { position:absolute; inset:-200px -20px 0; background-size:260px 200px; animation:cae 9s linear infinite, vaiven 5s ease-in-out infinite alternate; will-change:transform, translate; }
  .cae > i + i { animation-duration:17s, 8s; } @keyframes cae { to { transform:translateY(200px); } } @keyframes vaiven { from { translate:-16px 0; } to { translate:16px 0; } }
  svg.fuegos { position:absolute; right:0; top:0; width:600px; max-width:100%; height:100%; pointer-events:none; } .fuego { animation:fuego 2.8s ease-out infinite; }
  @keyframes fuego { 0% { transform:scale(.05); opacity:0; } 12% { opacity:1; } 55% { transform:scale(1); opacity:1; } 80%, 100% { transform:scale(1.12) translateY(6px); opacity:0; } }` }));

// El tipo de mod: las familias de las cartas y el «en que impacta» de las fichas. 24 x 24, con el color del mundo.
const I = 'fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"';
const ICONOS = {
  dimensiones: `<g ${I}><rect x="5" y="3" width="14" height="18" rx="1"/><path d="M9 7h6v10h-6z" fill="currentColor" fill-opacity=".35"/></g>`,
  estructuras: `<g ${I}><path d="M4 21v-9h3v-3h3v-4h4v4h3v3h3v9z"/><path d="M10 21v-5h4v5"/></g>`,
  dungeons: `<g ${I}><path d="M4 10q0 -5 8 -5t8 5v9h-16z"/><path d="M4 12h16M10 12v3h4v-3"/></g>`,
  jefes: `<g ${I}><path d="M5 11q0 -7 7 -7t7 7q0 4 -2 5v4h-10v-4q-2 -1 -2 -5z"/><path d="M10 20v-2M14 20v-2"/><circle cx="9.5" cy="11.5" r="1.5" fill="currentColor"/><circle cx="14.5" cy="11.5" r="1.5" fill="currentColor"/></g>`,
  animales: `<g ${I}><path d="M8 11q-3 -8 1 -9q2.500 1 2 8M16 11q3 -8 -1 -9q-2.500 1 -2 8"/><circle cx="12" cy="15.5" r="6"/><path d="M9.7 14.5v.1M14.3 14.5v.1M11 17.500l1 1l1 -1"/></g>`,
  minerales: `<g ${I}><path d="M7 4h10l4 6l-9 11l-9 -11z"/><path d="M3 10h18M9 10l3 11l3 -11l-3 -6z"/></g>`,
  mecanismos: `<g ${I}><circle cx="12" cy="12" r="4"/><path d="M12 2.500v4M12 17.500v4M2.500 12h4M17.500 12h4M5.300 5.300l2.800 2.800M15.900 15.900l2.800 2.800M18.700 5.300l-2.800 2.800M8.100 15.900l-2.800 2.800"/></g>`,
  mundo: `<g ${I}><path d="M2 20l7 -12l4 6l2.500 -3.500l6.500 9.500z"/><circle cx="17" cy="5.500" r="2"/></g>`,
  vida: `<g ${I}><path d="M3 11l9 -7l9 7M5.500 9.500v11h13v-11"/><path d="M12 18q-4 -3 -2 -5q1.500 -1 2 .7q.5 -1.700 2 -.7q2 2 -2 5z" fill="currentColor"/></g>`,
  terror: `<g ${I}><path d="M5 21v-10q0 -8 7 -8t7 8v10l-2.500 -2l-2.200 2l-2.300 -2l-2.300 2l-2.200 -2z"/><circle cx="9.500" cy="10.500" r="1.400" fill="currentColor"/><circle cx="14.500" cy="10.500" r="1.400" fill="currentColor"/></g>`
};
Object.assign(ICONOS, { dimension: ICONOS.dimensiones, terreno: ICONOS.mundo, biomas: ICONOS.mundo, monstruos: ICONOS.jefes, lugares: ICONOS.estructuras });
const icono = id => `<svg class="icono" viewBox="0 0 24 24" aria-hidden="true">${ICONOS[id] || ICONOS.mecanismos}</svg>`;
