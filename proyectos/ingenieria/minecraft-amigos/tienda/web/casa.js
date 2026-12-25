// Lo comun de las cinco pestanas (docs/28 §1): el mundo y el jugador elegidos en la ventana, los pedidos a la Casa y al programa, las
// opciones dibujadas desde opciones.json, el globito, el borrador que no se pierde y la barra de Guardar.
const $ = id => document.getElementById(id), Q = new URLSearchParams(location.search), web = window.chrome && window.chrome.webview;
const esc = t => String(t == null ? '' : t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const nodo = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const App = { op: null, es: {}, mundos: [], m: null, quien: Q.get('quien') || '', duenio: false, casa: null, casas: [] };

// --- pedidos ---
async function casa(ruta, cuerpo) {
  try {
    const r = await fetch(ruta, cuerpo ? { method: 'POST', body: JSON.stringify(Object.assign({ quien: App.quien }, cuerpo)) } : { cache: 'no-store' }), d = await r.json();
    return r.ok ? d : Object.assign({}, d, { ok: false, motivo: d.motivo || d.error || 'No pude: contestó ' + r.status + '.' });
  } catch { return { ok: false, motivo: 'La notebook no contesta.' }; }
}
let turno = 0; const esperan = {};
function exe(que, mas) {   // lo de esta compu lo hace Minecraft.exe: los archivos estan aca, no en la Casa
  if (!web) return Promise.resolve({ ok: false, sin_programa: true, motivo: 'Esto se cambia desde Minecraft.exe.' });
  return new Promise(r => { const n = ++turno; esperan[n] = r; web.postMessage('ajustes:' + JSON.stringify(Object.assign({ n, que, mundo: App.m ? App.m.id : '' }, mas))); });
}
if (web) web.addEventListener('message', e => { const d = JSON.parse(e.data); if (esperan[d.n]) { esperan[d.n](d); delete esperan[d.n]; } else if (d.evento && App.evento) App.evento(d); });
const irA = (pestana, mundo) => web ? web.postMessage('ir:' + pestana + ':' + (mundo || '')) : location.assign(pestana + '.html?quien=' + encodeURIComponent(App.quien) + '&mundo=' + (mundo || (App.m ? App.m.id : '')));

// --- el globito: Que hace, Tene en cuenta y, al pie, el nombre que tiene en Minecraft (docs/29 §3) ---
const GLOBOS = [];
function globo(o, de) {   // guarda el texto y devuelve el atributo; de: la opcion de un valor, que completa lo que el valor no dice
  if (!o) return '';
  const es = k => k && App.es[k];
  GLOBOS.push({ t: o.t, que: es(o.que_oficial) || (de && es(o.oficial)) || o.que || (de && de.que), ojo: o.ojo || (de && de.ojo), pie: !de && es(o.oficial) !== o.t && es(o.oficial) });
  return ` data-g="${GLOBOS.length - 1}"`;
}
const cosa = (id, mas) => globo(Object.assign({}, App.op.cosas[id], mas));
const globito = nodo('<div id="globito" role="tooltip"></div>');
let deQuien = null, relojG = 0;
function verGlobo(el) {
  const d = GLOBOS[+el.dataset.g]; if (!d) return;
  deQuien = el;
  globito.innerHTML = `<b class="t">${esc(d.t)}</b><p><span class="r">Qué hace:</span> ${esc(d.que)}</p><p><span class="o">Tené en cuenta:</span> ${esc(d.ojo)}</p>${d.pie ? `<p class="pie">En Minecraft: ${esc(d.pie)}</p>` : ''}`;
  const a = (el.classList.contains('fila') ? el.querySelector('.rotulo') : el).getBoundingClientRect(), g = globito.getBoundingClientRect(), pie = $('pie') && $('pie').classList.contains('si') ? 62 : 0;
  const x = Math.max(8, Math.min(a.left, document.documentElement.clientWidth - g.width - 8)), arriba = a.bottom + g.height + 14 > innerHeight - pie && a.top - g.height - 12 > 0;
  globito.style.transform = `translate(${x}px, ${arriba ? a.top - g.height - 11 : a.bottom + 11}px)`;
  globito.style.setProperty('--flecha', Math.max(10, Math.min(a.left - x + Math.min(a.width / 2, 40) - 6, g.width - 24)) + 'px');
  globito.classList.toggle('arriba', arriba); globito.classList.add('si'); el.setAttribute('aria-describedby', 'globito');
}
function sacarGlobo() { clearTimeout(relojG); globito.classList.remove('si'); if (deQuien) deQuien.removeAttribute('aria-describedby'); deQuien = null; }
document.addEventListener('mouseover', e => {
  if (globito.contains(e.target)) return clearTimeout(relojG);
  const el = e.target.closest && e.target.closest('[data-g]'); if (el === deQuien) return clearTimeout(relojG);
  clearTimeout(relojG); relojG = setTimeout(() => el ? verGlobo(el) : sacarGlobo(), el ? (deQuien ? 90 : 320) : 140);
});
document.addEventListener('focusin', e => { const el = e.target.closest('[data-g]'); if (el && e.target.matches(':focus-visible')) { clearTimeout(relojG); verGlobo(el); } });
document.addEventListener('focusout', sacarGlobo); document.addEventListener('click', sacarGlobo, true); addEventListener('scroll', sacarGlobo, true);
document.addEventListener('mouseleave', sacarGlobo); document.addEventListener('keydown', e => { if (e.key === 'Escape') sacarGlobo(); });

// --- una opcion: del archivo a la pantalla y de vuelta ---
const igual = (a, b) => String(a) === String(b) || (a !== '' && b !== '' && !isNaN(a) && !isNaN(b) && +a === +b);
function leerOp(o, crudo) {   // {clave: valor} como esta escrito -> el valor de la opcion; null: hoy tiene algo que la app no ofrece
  if (o.tipo === 'fijo') return '';
  if (!o.valores) return crudo[o.clave] === undefined ? undefined : +crudo[o.clave];
  const claves = v => v.mira || Object.keys(v.pone);
  if (claves(o.valores[0]).some(k => crudo[k] === undefined)) return undefined;   // ese juego no la tiene: no se ofrece
  const v = o.valores.find(v => claves(v).every(k => igual(crudo[k], v.pone[k]))); return v ? v.v : null;
}
function escribirOp(o, valor) {
  if (o.valores) return o.valores.find(v => v.v === valor).pone;
  return { [o.clave]: o.decimal ? (+valor).toFixed(Number.isInteger(+valor) ? 1 : 2) : String(valor) };
}
function decirOp(o, valor) {
  if (valor === null || valor === undefined) return 'no se sabe';
  if (o.tipo === 'fijo') return o.texto;
  if (o.valores) return (o.valores.find(v => v.v === valor) || { t: 'no se sabe' }).t;
  if (o.cero && +valor === 0) return o.cero;
  return o.pct ? Math.round(valor * 100) + ' %' : o.pct2 ? Math.round(valor * 200) + ' %' : o.divide ? Math.round(valor * o.divide + o.resta) + '°' : (valor * (o.por || 1)) + (o.unidad ? ' ' + o.unidad : '');
}
// cfg: { valor, cambiado, leer (sin controles), sinVale (lo dice el cartel de arriba), traba (motivo), nota(v), marca: {en, texto}, max } ; poner(valor)
function fila(o, cfg, poner) {
  const f = nodo(`<div class="fila${cfg.cambiado ? ' cambio' : ''}"${globo(o)}><span class="rotulo" id="r-${o.id}">${esc(o.t)}</span><div></div>${o.vale && !cfg.leer && !cfg.sinVale ? `<span class="vale">${o.vale === 'ya' ? 'vale ya' : esc(o.vale)}</span>` : '<span></span>'}</div>`);
  const d = f.children[1], nota = nodo('<div class="nota"></div>'), off = cfg.traba ? ' disabled' : '';
  const anotar = v => { const t = [cfg.traba, cfg.nota && cfg.nota(v), v === null && 'Hoy tiene un valor que no está en esta lista.'].filter(Boolean).join(' '); nota.textContent = t; t ? f.append(nota) : nota.remove(); };
  if (cfg.leer || o.tipo === 'fijo') { d.textContent = decirOp(o, cfg.valor); return f; }
  if (o.tipo === 'lista') {
    d.innerHTML = `<select aria-labelledby="r-${o.id}"${off}>${cfg.valor === null ? '<option selected disabled>otro valor</option>' : ''}${o.valores.map(v => `<option value="${v.v}"${v.v === cfg.valor ? ' selected' : ''}>${esc(v.t)}</option>`).join('')}</select>`;
    d.firstChild.onchange = e => poner(e.target.value);
  } else if (o.valores) {
    d.className = 'opciones'; d.setAttribute('role', 'group'); d.setAttribute('aria-labelledby', 'r-' + o.id);
    d.innerHTML = o.valores.map(v => `<button data-v="${v.v}"${off}${globo(v, o)} aria-pressed="${v.v === cfg.valor}" class="${v.v === cfg.valor ? 'si' : ''}">${esc(v.t)}</button>`).join('');
    d.onclick = e => { const b = e.target.closest('button'); if (!b) return; [...d.children].forEach(x => { x.classList.toggle('si', x === b); x.setAttribute('aria-pressed', x === b); }); poner(b.dataset.v); anotar(b.dataset.v); };
  } else {
    const deRaw = v => o.divide ? Math.round(v * o.divide + o.resta) : v, aRaw = v => o.divide ? (v - o.resta) / o.divide : v, max = cfg.max || o.max;
    d.className = 'rango'; d.innerHTML = `<div><input type="range" aria-labelledby="r-${o.id}" min="${o.min}" max="${max}" step="${o.paso}" value="${deRaw(cfg.valor)}"${off}></div><output>${decirOp(o, cfg.valor)}</output>`;
    if (cfg.marca && cfg.marca.en < max) d.firstChild.append(nodo(`<span class="marca" style="left:calc(8px + (100% - 16px) * ${(cfg.marca.en - o.min) / (max - o.min)} - 1px)"></span>`));
    d.querySelector('input').oninput = e => { const v = aRaw(+e.target.value); d.querySelector('output').textContent = decirOp(o, v); poner(v); anotar(v); };
  }
  anotar(cfg.valor); return f;
}

// --- el borrador (sobrevive a cambiar de pestana) y la barra de Guardar ---
const Borrador = {
  clave: '', d: {}, alGuardar: null, ocupado: false,
  abrir(pagina, alGuardar) { this.clave = `borrador:${pagina}:${App.m.id}`; this.alGuardar = alGuardar; try { this.d = JSON.parse(sessionStorage[this.clave] || '{}'); } catch { this.d = {}; } this.ver(); },
  poner(k, v, deAntes) { if (JSON.stringify(v) === JSON.stringify(deAntes)) delete this.d[k]; else this.d[k] = v; sessionStorage[this.clave] = JSON.stringify(this.d); this.ver(); },
  tiene(k) { return k in this.d; }, cuantos() { return Object.keys(this.d).length; },
  vaciar() { this.d = {}; sessionStorage.removeItem(this.clave); this.ver(); },
  ver() { const n = this.cuantos(); if (n && !this.ocupado) decir(n === 1 ? 'Cambiaste una cosa y todavía no la guardaste.' : `Cambiaste ${n} cosas y todavía no las guardaste.`); $('guardar').disabled = $('deshacer').disabled = !n || this.ocupado; $('guardar').hidden = $('deshacer').hidden = !n && !this.ocupado; $('pie').classList.toggle('si', !!n || this.ocupado); }
};
let relojD = 0;
function decir(t, clase, queda) {   // lo que paso, abajo; lo que salio bien se va solo
  $('dicho').textContent = t; $('dicho').className = clase || ''; clearTimeout(relojD); $('pie').classList.add('si');
  if (clase && !queda) relojD = setTimeout(() => { if (!Borrador.cuantos() && !Borrador.ocupado) $('pie').classList.remove('si'); }, clase === 'mal' ? 14000 : 6000);
}
async function mientras(t, hacer) {   // una accion: se dice que se esta haciendo, y despues como salio
  if (Borrador.ocupado) return { ok: false };
  Borrador.ocupado = true; Borrador.ver(); decir(t);
  const r = await hacer(); Borrador.ocupado = false; Borrador.ver();
  decir(r.motivo || (r.ok === false ? 'No pude.' : 'Listo.'), r.ok === false ? 'mal' : 'ok'); return r;
}
function confirmar(titulo, texto, boton, peligro) {
  return new Promise(r => {
    const d = nodo(`<dialog><h2>${esc(titulo)}</h2><p>${esc(texto)}</p><div class="linea"><button value="no">No, dejar como está</button><button value="si" class="${peligro ? 'peligro' : 'va'}">${esc(boton)}</button></div></dialog>`);
    d.onclick = e => { if (e.target.value) d.close(e.target.value); }; d.onclose = () => { d.remove(); r(d.returnValue === 'si'); };
    document.body.append(d); d.showModal();
  });
}

// --- las barras: la misma cuenta que aspectos.puntajes (probar_mods.py mide que den igual) ---
function contarBarras(info, cartas, ids) {   // info: aspectos.para_pagina; cartas: {id: {familia, sub, slugs, aporte, nombre}}
  const suma = {}, quien = {}, mods = new Set(info.nucleo), tipos = new Set();
  for (const b of info.barras) { suma[b.id] = 0; quien[b.id] = []; }
  for (const i of ids) { const c = cartas[i]; if (!c) continue; c.slugs.forEach(s => mods.add(s)); tipos.add(c.familia + '/' + c.sub); for (const [a, v] of Object.entries(c.aporte)) if (a in suma) { suma[a] += v; quien[a].push([c.nombre, v]); } }
  suma.peso += info.peso_por_mod * mods.size; suma.diversidad = tipos.size;
  return info.barras.map(b => {
    const p = b.id === 'minecraftidad' ? 10 * Math.exp(-Math.max(0, -suma[b.id]) / b.k) : 10 * (1 - Math.exp(-Math.max(0, suma[b.id]) / b.k)), o = quien[b.id].sort((x, y) => Math.abs(y[1]) - Math.abs(x[1]));
    return Object.assign({}, b, { puntaje: Math.round(p * 10) / 10, suben: o.filter(x => x[1] > 0).slice(0, 3), bajan: o.filter(x => x[1] < 0).slice(0, 3) });
  });
}
const cuantoEs = p => p < 1 ? 'casi nada' : p < 3.5 ? 'poco' : p < 6.5 ? 'medio' : p < 8.5 ? 'bastante' : 'muchísimo';
function verBarras(donde, barras, antes) {
  const abiertas = new Set([...donde.querySelectorAll('details[open]')].map(d => d.dataset.id));
  const nuevas = !donde.children.length;
  if (nuevas) donde.innerHTML = barras.map(b => `<details class="barra" data-id="${b.id}"><summary${globo({ t: b.nombre, que: b.que_es, ojo: App.op.barras[b.id] })}><b>${esc(b.nombre)}</b><span class="riel"><i></i></span><span class="cuanto"></span></summary><div class="mas"></div></details>`).join('');
  barras.forEach((b, i) => {
    const d = donde.children[i], a = antes && antes[i].puntaje; d.open = abiertas.has(b.id);
    requestAnimationFrame(() => d.querySelector('i').style.width = b.puntaje * 10 + '%'); d.querySelector('.cuanto').textContent = cuantoEs(b.puntaje);
    d.querySelector('u')?.remove(); if (a != null && Math.abs(a - b.puntaje) > .15) d.querySelector('.riel').append(nodo(`<u style="left:calc(${a * 10}% - 1px)"></u>`));
    const l = (t, x) => x.length ? `<div><b>${t}</b> ${x.map(y => esc(y[0])).join(', ')}.</div>` : '';
    d.querySelector('.mas').innerHTML = l('La sube:', b.suben) + l('La baja:', b.bajan) || 'No la mueve ningún mod en especial: suma la cantidad.';
  });
}

// --- arranque ---
const cuando = f => { const m = /^(\d{4})-(\d\d)-(\d\d)[ T](\d\d):(\d\d)/.exec(f || ''); return m ? `${+m[3]}/${+m[2]} ${m[4]}:${m[5]}` : f || 'no se sabe'; };
async function abrirPagina(pagina, cara) {
  const leer = f => fetch(f).then(x => x.ok ? x.json() : {}).catch(() => ({}));   // una parte que falta no frena a las demas
  const [op, es, r, ...partes] = await Promise.all([fetch('opciones.json').then(x => x.json()), leer('juego_es.json'), casa('/api/mundos'), ...['maquinas', 'mods', 'vida'].map(p => leer(`cosas-${p}.json`))]);
  Object.assign(op.cosas, ...partes);
  Object.assign(App, { op, es, casa: r.casa, casas: r.casas || [], libre_gb: r.libre_gb }); App.mundos = (r.mundos || []).filter(m => m.estado === 'vivo' || m.instancia);
  App.m = App.mundos.find(m => m.id === Q.get('mundo')) || App.mundos[0]; App.duenio = (r.duenios || []).some(d => d.toLowerCase() === App.quien.toLowerCase());
  App.vivo = App.m && App.m.estado === 'vivo'; pintarCara(caraDe(App.m));
  document.body.append(globito, nodo('<div id="pie"><div id="dicho" role="status"></div><button id="deshacer">Deshacer</button><button id="guardar" class="va">Guardar</button></div>'));
  $('deshacer').dataset.g = GLOBOS.push(op.cosas.deshacer) - 1; $('guardar').dataset.g = GLOBOS.push(op.cosas.guardar) - 1;
  $('guardar').onclick = () => Borrador.alGuardar && Borrador.alGuardar(); Borrador.clave = 'nada'; $('guardar').hidden = $('deshacer').hidden = true;
  if (!App.m) { document.body.prepend(nodo(`<main><h2>No llego a la notebook ni a la PC</h2><p class="de">${esc(r.motivo || 'Una de las dos tiene que estar prendida.')}</p></main>`)); return false; }
  if (cara) $('cara').innerHTML = dibujo(caraDe(App.m)) + `<h1>${esc(App.m.nombre)}</h1><p>${esc(cara === true ? App.m.concepto : cara)}</p>`;
  return true;
}
function indice(secciones, ver) {   // un tema por vez; se acuerda en cual estabas
  const n = $('indice'), k = 'seccion:' + location.pathname; let ahora = sessionStorage[k]; if (!secciones.some(s => s[0] === ahora)) ahora = secciones[0][0];
  const poner = id => { sessionStorage[k] = id; [...n.children].forEach(b => { b.classList.toggle('si', b.dataset.s === id); b.setAttribute('aria-current', b.dataset.s === id); }); scrollTo(0, 0); ver(id); };
  n.innerHTML = secciones.map(s => `<button data-s="${s[0]}">${esc(s[1])}</button>`).join(''); n.onclick = e => { const b = e.target.closest('button'); if (b) poner(b.dataset.s); }; poner(ahora);
}
