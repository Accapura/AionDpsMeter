'use strict';
let S = null, status = {}, snap = null, records = {};
const $ = id => document.getElementById(id);
function setHtml(el, h) { if (el._h !== h) { el._h = h; el.innerHTML = h; } }
$('bMain').innerHTML = ICON.win; $('bMin').innerHTML = ICON.eyeOff; $('bRestore').innerHTML = ICON.eye;
$('bMin').onclick = () => api.set({ minimal: true });
$('bRestore').onclick = () => api.set({ minimal: false });
$('bHide').innerHTML = ICON.close; $('bReset').innerHTML = ICON.reset;
$('bShare').innerHTML = ICON.share;
$('bShare').onclick = () => api.share();
$('bHide').onclick = () => api.win('hide');
$('bReset').onclick = () => api.reset();
$('bLock').onclick = () => api.set({ clickThrough: !S.clickThrough });
$('bCompact').onclick = () => api.set({ compact: !S.compact });
$('bMain').onclick = () => api.open('main');
// Уголок изменения размера (прозрачные окна Windows не тянутся за край).
resizeGrip($('resize'));
const fit = () => { document.body.classList.toggle('narrow', innerWidth < 300); document.body.classList.toggle('short', innerHeight < 240); };
addEventListener('resize', fit); fit();

// Режим сменили (горячей клавишей или кнопкой) — коротко показываем его название.
let lastMode = null, flashT = null;
function flashMode() {
  if (lastMode !== null && lastMode !== S.mode) {
    const f = $('mflash'), m = MODES.find(x => x[0] === S.mode);
    f.textContent = m ? m[1] : S.mode;
    if (typeof translate === 'function') translate(f, S.lang);
    f.classList.add('on'); clearTimeout(flashT); flashT = setTimeout(() => f.classList.remove('on'), 1100);
  }
  lastMode = S.mode;
}
function chrome() {
  flashMode();
  applyTheme(S, S.opacity);
  $('nick').textContent = aliasOf(S.character) || '';
  document.body.classList.toggle('hasnick', !!S.character);
  document.body.classList.toggle('locked', !!S.clickThrough);
  document.body.classList.toggle('compact', !!S.compact);
  document.body.classList.toggle('minimal', !!S.minimal || COMPACT_VIEWS.includes(S.ovView));
  document.body.classList.toggle('nohead', S.showHeader === false);
  $('bLock').innerHTML = S.clickThrough ? ICON.lock : ICON.unlock;
  $('bLock').style.color = S.clickThrough ? 'var(--accent)' : '';
  const hk0 = Object.assign({ overlay: 'Ctrl+Shift+D', lock: 'Ctrl+Shift+L', reset: 'Ctrl+Shift+R', share: 'Ctrl+Shift+C' }, S.hotkeys || {});
  const hk = Object.fromEntries(Object.entries(hk0).map(([k, v]) => [k, hkLabel(v)]));
  $('bShare').title = 'Поделиться боем (' + hk.share + ')'; $('bShare').setAttribute('aria-label', 'Скопировать итог боя (' + hk.share + ')');
  $('bLock').setAttribute('aria-label', (S.clickThrough ? 'Снять закрепление (' : 'Закрепить: клики сквозь оверлей (') + hk.lock + ')');
  $('bLock').title = S.clickThrough ? 'Закреплён — ' + hk.lock : 'Закрепить (' + hk.lock + ')';
  $('bReset').title = 'Начать заново (' + hk.reset + ')'; $('bReset').setAttribute('aria-label', 'Начать подсчёт заново (' + hk.reset + ')');
  $('bHide').title = 'Скрыть (' + hk.overlay + ')'; $('bHide').setAttribute('aria-label', 'Скрыть оверлей (' + hk.overlay + ')');
  $('bMin').title = 'Только урон: скрыть кнопки (' + hkLabel((S.hotkeys || {}).minimal || 'Ctrl+Shift+U') + ')'; $('bMin').setAttribute('aria-label', 'Скрыть кнопки, оставить только урон');
  $('bCompact').innerHTML = S.compact ? ICON.chevDown : ICON.chevUp;
  $('bCompact').setAttribute('aria-label', S.compact ? 'Показать режимы' : 'Скрыть режимы');
  $('bCompact').title = S.compact ? 'Показать режимы' : 'Компактно';
  $('modes').innerHTML = MODES.map(([k, l]) => `<button type="button" data-m="${k}" class="${S.mode === k ? 'on' : ''}" aria-pressed="${S.mode === k}">${l}</button>`).join('');
  $('modes').querySelectorAll('button').forEach(b => b.onclick = () => api.set({ mode: b.dataset.m }));
  // «Только я» / «Группа»: переключатель кого показывать
  $('who').querySelectorAll('button').forEach(b => {
    const on = (b.dataset.w === 'me') === !!S.solo;
    b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on));
    b.onclick = () => api.set({ solo: b.dataset.w === 'me' });
  });
  document.body.dataset.mode = S.mode;
}

const fmtHp = n => Math.round(n).toLocaleString(LOC());
// Своя строка: если игра ещё не прислала имя, показываем ник персонажа.
const nm = p => (p.self && String(p.name).startsWith('#') && S.character ? S.character : p.name);

// Показываем только то, что выбрано в режиме.
function matches(s) {
  if (!s || !s.players || !s.players.length) return false;
  if (S.mode === 'boss') return !!s.boss; // подземелья отбирает мост: в других местах боя в этом режиме нет
  return true;
}

function empty() {
  const bad = ['no-npcap', 'no-dotnet', 'error', 'Error', 'disabled'].includes(status.state);
  const wait = S.mode === 'boss' ? 'Ждём босса подземелья' : S.mode === 'dummy' ? 'Ударьте по манекену' : 'Ждём боя';
  const msg = String(status.msg || '').split(' · ')[0];
  const noSelf = status.state === 'Capturing' && status.selfKnown === false && Date.now() - (status.since || Date.now()) > 30000;
  const text = bad ? (msg || 'Чтение не запущено') : noSelf ? 'Перезайдите на персонажа: счётчик пока не видит вас' : (status.state === 'Capturing' ? (status.selfKnown === false ? 'Определяем персонажа…' : wait) : (msg || 'Ждём игру'));
  return `<div class="empty"><div>${esc(text)}</div>${bad ? '<button type="button" class="primary" data-a="conn">Подробнее</button>' : ''}</div>`;
}

// Время до убийства: по скорости падения HP за последние ~15 секунд, а пока её не видно — по DPS группы.
// Берсерк босса: сколько секунд боя до него. Только значения, подтверждённые справочником (5:00); остальных боссов не угадываем.
const BERSERK_SEC = 300, BERSERK_BOSSES = ['Atiel', 'Атиэль', 'Executioner Nua', 'Эмиссар Нуа', 'Furious Feruk', 'Бешеный Ферк', 'Ultimate Berk', 'Завершенная форма Берка', 'Завершённая форма Берка', 'Divine Auldor', 'Священный Аулдор', 'Sealed Sura', 'Запечатанный сура', 'Enraged Reda', 'Разъяренная Леда', 'Разъярённая Леда'];
function berserkText(snap) {
  const n = snap.boss?.name; if (!n || !snap.active || !BERSERK_BOSSES.includes(n)) return '';
  const left = BERSERK_SEC * 1000 - (snap.combatMs || 0);
  if (left > 0) return `<span class="bers num${left < 30000 ? ' hot' : ''}" title="Время до берсерка босса (5:00 боя)">${clock(left)}</span>`;
  return '<span class="bers hot" title="Босс в берсерке">берсерк</span>';
}
let etaS = [], etaKey = '';
function etaText(snap, src) {
  if (!src || !(src.max > 0) || !(src.hp > 0)) { etaS = []; return ''; }
  const key = (snap.boss?.name || '') + '|' + (snap.target?.name || ''), now = Date.now();
  if (key !== etaKey || (etaS.length && src.hp > etaS[etaS.length - 1].hp * 1.05)) { etaS = []; etaKey = key; }
  if (!etaS.length || now - etaS[etaS.length - 1].t >= 900) etaS.push({ t: now, hp: src.hp });
  etaS = etaS.filter(x => now - x.t <= 15000);
  if ((snap.combatMs || 0) < 8000) return '';
  let rate = 0; // HP в секунду
  const a = etaS[0], b = etaS[etaS.length - 1];
  if (etaS.length >= 4 && b.t - a.t >= 5000 && a.hp > b.hp) rate = (a.hp - b.hp) / ((b.t - a.t) / 1000);
  else if (snap.partyDps > 0 && snap.boss?.maxHp) rate = snap.partyDps;
  if (!(rate > 0)) return '';
  const sec = Math.round(src.hp / rate);
  if (sec < 1 || sec > 3600) return '';
  return `<span class="eta num" title="Примерное время до убийства: по скорости падения HP босса">≈${clock(sec * 1000)}</span>`;
}

function render() {
  if (!S) return;
  const body = $('body');
  if (!matches(snap)) {
    body._h = null; body.innerHTML = empty();
    const b = body.querySelector('[data-a]');
    if (b) b.onclick = () => api.open('main', 'connect');
    $('stats').textContent = '';
    if (typeof translate === 'function') translate(body, S.lang);
    return;
  }
  const ps = snap.players, top = ps[0].dmg || 1;
  // Дополнительные колонки (включаются в настройках оверлея).
  let extra = [
    S.columns?.crit && { h: 'Крит', t: 'Доля критических ударов', w: '38px', v: p => p.crit != null ? Math.round(p.crit * 100) + '%' : '—' },
    S.columns?.hits && { h: 'Удары', t: 'Количество ударов', w: '40px', v: p => p.hits ?? '—' },
    S.columns?.maxHit && { h: 'Макс', t: 'Самый сильный удар', w: '46px', v: p => p.maxHit ? fmt(p.maxHit) : '—' },
    S.columns?.hps && { h: 'HPS', t: 'Лечение в секунду', w: '44px', v: p => p.hps ? fmt(p.hps) : '—' },
    S.columns?.taken && { h: 'Получ.', t: 'Полученный урон', w: '48px', v: p => p.taken ? fmt(p.taken) : '—' },
    S.columns?.gs && { h: 'ГС', t: 'Гир-скор (уровень экипировки): известен у игроков вашей группы', w: '40px', v: p => p.gs ? p.gs : '—' },
    S.columns?.cp && { h: 'БМ', t: 'Боевая мощь: известна у игроков вашей группы', w: '50px', v: p => p.cp ? fmt(p.cp) : '—' },
  ].filter(Boolean);
  // Колонкам хватает места, только если нику остаётся ≥ 90px: иначе сначала убираем «Урон», потом доп. колонки справа налево
  const avail = innerWidth - (document.body.dataset.hd === 'side' ? 38 : 0) - 24;
  const need = (tot, list) => 16 + 20 + 50 + (tot ? 50 : 0) + list.reduce((a, c) => a + parseInt(c.w), 0) + 38 + 5 * (4 + (tot ? 1 : 0) + list.length);
  let tot = innerWidth >= 300;
  if (avail - need(tot, extra) < 90) tot = false;
  while (extra.length && avail - need(tot, extra) < 90) extra = extra.slice(0, -1);
  const narrow = !tot;
  document.body.classList.toggle('notot', narrow);
  document.body.style.setProperty('--cols', (narrow ? '14px 20px minmax(0,1fr) 48px' : '16px 20px minmax(0,1fr) 50px 50px') + extra.map(c => ' ' + c.w).join('') + ' 38px');
  // Что показывать крупно: DPS, общий урон или долю. Остальные числа сдвигаются на соседние места.
  const ST = ['dps', 'dmg', 'pct'].includes(S.ovStat) ? S.ovStat : 'dps';
  const ORD = { dps: ['dps', 'dmg', 'pct'], dmg: ['dmg', 'dps', 'pct'], pct: ['pct', 'dps', 'dmg'] }[ST];
  const SV = { dps: p => fmt(p.dps), dmg: p => fmt(p.dmg), pct: p => ((p.share || 0) * 100).toFixed(1).replace('.', DEC()) + '%' };
  const SL = { dps: ['DPS', 'Урон в секунду'], dmg: ['Урон', 'Общий урон за бой'], pct: ['%', 'Доля от урона всей группы'] };
  const shown = ps.slice(0, S.count), rest = ps.length - shown.length;
  const restShare = ps.slice(S.count).reduce((a, p) => a + (p.share || 0), 0);
  const boss = snap.boss, tg = snap.target;
  // Цель: босс, иначе основная цель боя (больше всего урона).
  const tName = boss?.name || tg?.name || (tg && tg.count > 1 ? 'Несколько целей' : 'Цель без имени');
  const src = boss ? { hp: boss.hp, max: boss.maxHp } : (tg && tg.hp >= 0 && tg.maxHp > 0 ? { hp: tg.hp, max: tg.maxHp } : null);
  const hp = src ? Math.max(0, Math.min(1, src.hp / src.max)) * 100 : null;
  const more = tg && tg.count > 1 ? ` <span class="more-t">+${tg.count - 1}</span>` : '';
  // свой персонаж: по метке игры, иначе по нику персонажа, с которого запущен счётчик
  const meName = String(S.character || '').toLowerCase();
  const me = ps.find(p => p.self) || (meName ? ps.find(p => String(p.name).toLowerCase() === meName) : null);
  const rec = recordLine(me);
  const targetHtml = `
    <div class="target" title="${esc(snap.zone || '')}">
      <div class="trow"><div class="tname">${boss?.name || tg?.name ? nt(tName) : esc(tName)}${more}</div>
        ${hp != null && S.mode !== 'dummy' ? `<span class="hpp num">${hp.toFixed(1).replace('.', DEC())}%</span>${etaText(snap, src)}${berserkText(snap)}` : ''}
        <span class="timer num">${ICON.clock}${clock(snap.combatMs)}</span></div>
      ${hp != null && S.mode !== 'dummy' ? `<div class="hpbar"><i style="width:${hp.toFixed(2)}%"></i><span class="num">${fmtHp(src.hp)} / ${fmtHp(src.max)}</span></div>` : ''}
    </div>`;
  if (COMPACT_VIEWS.includes(S.ovView)) { // компактные виды: только ваш результат, без списка и заголовка цели
    const who = me || ps[0], val = SV[ST](who), place = ps.indexOf(who) + 1, best = me && boss?.name ? records[boss.name] : 0;
    const d = best && me.dps && (snap.combatMs || 0) >= 20000 ? me.dps / best - 1 : null;
    const lab = me ? `${SL[ST][0] === '%' ? 'доля' : SL[ST][0]}` : 'группа';
    const html = S.ovView === 'mini'
      ? `<div class="cv cv-mini"><b class="num">${val}</b><small>${lab} · ${me ? 'вы' + ' · ' : ''}#${place}${ps.length > 1 ? '/' + ps.length : ''}</small></div>`
      : S.ovView === 'strip'
        ? `<div class="cv cv-strip"><div class="cvt"><b class="num">${val}</b><small>${lab}</small><span class="pill num">#${place}</span></div><div class="cvb"><i style="width:${Math.max(3, who.dmg / top * 100).toFixed(1)}%"></i></div></div>`
        : `<div class="cv cv-line"><b class="num">${val}</b><span class="cvt num">${clock(snap.combatMs)}</span><span class="cvd num ${d == null ? '' : d >= 0 ? 'up' : 'dn'}" title="${d == null ? '' : 'К рекорду на этом боссе'}">${d == null ? ((who.share || 0) * 100).toFixed(0) + '%' : (d >= 0 ? '+' : '−') + Math.abs(d * 100).toFixed(1).replace('.', DEC()) + '%'}</span></div>`;
    setHtml(body, html); setHtml($('stats'), ''); return;
  }
  if (S.solo && !me) {
    // «Только я»: пока свой персонаж не нанёс урон — не показываем чужой список, ждём свой
    // ни HP моба, ни таймер, ни суммы чужого боя не показываем: бой «начинается» для оверлея, когда урон нанёс сам персонаж
    body._h = null; body.innerHTML = `<div class="solo"><div class="empty"><div>${esc(S.character ? 'Ждём ваш урон — ' : 'Ждём ваш урон')}${S.character ? `<b data-notr>${esc(aliasOf(S.character))}</b>` : ''}</div></div></div>`;
    $('stats')._h = null; $('stats').innerHTML = '';
    return;
  }
  if (S.solo && me) {
    const place = ps.indexOf(me) + 1;
    body._h = null; body.innerHTML = targetHtml + `<div class="solo"><div class="me1" data-id="${me.id ?? ''}" data-nick="${esc(nm(me))}" title="${S.lang === 'en' ? 'Click for a skill breakdown, right-click for the menu' : 'Нажмите — разбивка по навыкам, правая кнопка — меню'}">${classIcon(me.cls)}
      <div class="who"><span class="name" data-notr>${esc(aliasOf(nm(me)))}</span><span class="bigdps num">${SV[ST](me)}<small>${SL[ST][0] === '%' ? 'доля' : SL[ST][0]}</small></span></div>
      <div class="place num">#${place}<small> / ${ps.length}</small></div></div>
      <div class="kv num"><div><span>Урон</span><b>${fmt(me.dmg)}</b></div><div><span>Доля</span><b>${((me.share || 0) * 100).toFixed(1).replace('.', DEC())}%</b></div>
      <div><span>Крит</span><b>${me.crit != null ? Math.round(me.crit * 100) + '%' : '—'}</b></div><div><span>Макс. удар</span><b>${fmt(me.maxHit)}</b></div>
      ${me.hps ? `<div><span>HPS</span><b>${fmt(me.hps)}</b></div>` : ''}</div>${rec ? `<div style="text-align:center">${rec}</div>` : ''}</div>`;
    body.querySelector('.me1').onclick = () => { if (me.id != null) api.open('breakdown', +me.id); };
    $('stats')._h = null; $('stats').innerHTML = `<b>${fmt(snap.partyDps)}</b>/с · всего <b>${fmt(snap.total)}</b> · ${snap.fighting || ps.length} в бою`;
    return;
  }
  const alt = ALT_VIEWS.includes(S.ovView) ? altList(S.ovView, { shown, ps, me, top, SV, ST, SL }) : null;
  if (alt) setHtml(body, targetHtml + alt); else
  setHtml(body, targetHtml + `
    <div class="cols"><span class="r" title="Место по урону">#</span><span title="Класс">Кл.</span><span title="Ник игрока">Игрок</span><span class="r" title="${SL[ORD[0]][1]}">${SL[ORD[0]][0]}</span><span class="r c-total" title="${SL[ORD[1]][1]}">${SL[ORD[1]][0]}</span>${extra.map(c => `<span class="r" title="${c.t}">${c.h}</span>`).join('')}<span class="r" title="${SL[ORD[2]][1]}">${SL[ORD[2]][0]}</span></div>
    <div class="list">${shown.map((p, i) => {
      const c = CLASS_COLOR[p.cls] || CLASS_COLOR.Unknown;
      return `<div class="row${p === me ? ' me' : ''}" style="--c:${c}" data-id="${p.id ?? ''}" data-nick="${esc(nm(p))}" title="${S.lang === 'en' ? 'Click for a skill breakdown, right-click for the menu' : 'Нажмите — разбивка по навыкам, правая кнопка — меню'}"><div class="bar" style="--p:${(p.dmg / top * 100).toFixed(1)}%;width:${(p.dmg / top * 100).toFixed(1)}%;background:linear-gradient(90deg,rgba(${c},.55),rgba(${c},.22))"></div>
      <div class="grid num"><span class="rank">${i + 1}</span>${classIcon(p.cls)}<span class="name" data-notr title="${esc(aliasOf(nm(p)))}">${esc(aliasOf(nm(p)))}</span>
      <span class="r dps">${SV[ORD[0]](p)}</span><span class="r muted c-total">${SV[ORD[1]](p)}</span>${extra.map(c => `<span class="r muted">${c.v(p)}</span>`).join('')}<span class="r pct">${SV[ORD[2]](p).replace('%', '')}</span></div></div>`;
    }).join('')}${rest > 0 ? `<div class="more">+ ещё ${rest} · ${(restShare * 100).toFixed(1).replace('.', DEC())}%</div>` : ''}</div>`);
  body.querySelectorAll('.row[data-id], .ai[data-id]').forEach(r => r.onclick = () => { if (r.dataset.id) api.open('breakdown', +r.dataset.id); });
  setHtml($('stats'), `<b>${fmt(snap.partyDps)}</b>/с · всего <b>${fmt(snap.total)}</b> · ${snap.fighting || ps.length} в бою${snap.partial ? ' · неполные данные' : ''}`);
  if (rec) $('stats').insertAdjacentHTML('beforeend', ' ' + rec);
}


// Дополнительные виды списка (Оформление → вид списка игроков): своя вёрстка вместо строк.
const ALT_VIEWS = ['rings', 'podium', 'bars', 'console', 'nearby', 'donut'];
function altList(view, x) {
  const { shown, ps, me, top, SV, ST, SL } = x;
  const cc = p => CLASS_COLOR[p.cls] || CLASS_COLOR.Unknown;
  const at = p => `data-id="${p.id ?? ''}" data-nick="${esc(nm(p))}" title="${S.lang === 'en' ? 'Click for a skill breakdown, right-click for the menu' : 'Нажмите — разбивка по навыкам, правая кнопка — меню'}"`;
  const nmh = p => `<span class="name" data-notr>${esc(aliasOf(nm(p)))}</span>`;
  const rel = p => Math.max(2, Math.min(100, p.dmg / top * 100));
  const pc = p => ((p.share || 0) * 100).toFixed(0) + '%';
  if (view === 'rings') {
    return `<div class="list alt a-rings">${shown.map(p => `<div class="ai ring${p === me ? ' me' : ''}" style="--c:${cc(p)};--v:${rel(p).toFixed(1)}" ${at(p)}><div class="rc"><b class="num">${SV[ST](p)}</b></div>${nmh(p)}</div>`).join('')}</div>`;
  }
  if (view === 'podium') {
    const t = shown.slice(0, 3), medal = ['🥇', '🥈', '🥉'];
    const steps = [1, 0, 2].filter(i => t[i]).map(i => { const p = t[i];
      return `<div class="ai step s${i + 1}${p === me ? ' me' : ''}" style="--c:${cc(p)};height:${(38 + 62 * p.dmg / top).toFixed(0)}%" ${at(p)}><i>${medal[i]}</i>${nmh(p)}<b class="num">${SV[ST](p)}</b></div>`; }).join('');
    const more = shown.slice(3).map((p, i) => `<div class="ai pr${p === me ? ' me' : ''}" style="--c:${cc(p)}" ${at(p)}><span class="rank">${i + 4}</span>${nmh(p)}<b class="num">${SV[ST](p)}</b></div>`).join('');
    return `<div class="list alt a-podium"><div class="pod">${steps}</div>${more}</div>`;
  }
  if (view === 'bars') {
    return `<div class="list alt a-bars">${shown.slice(0, 12).map(p => `<div class="ai bcol${p === me ? ' me' : ''}" style="--c:${cc(p)}" ${at(p)}><b class="num">${SV[ST](p)}</b><div class="bt"><i style="height:${rel(p).toFixed(1)}%"></i></div>${nmh(p)}</div>`).join('')}</div>`;
  }
  if (view === 'console') {
    const cut = (s, n) => { const a = [...String(s)]; return (a.length > n ? a.slice(0, n - 1).join('') + '…' : a.join('')).padEnd(n); };
    const hd = ` # ${cut('ИГРОК', 11)}${SL[ST][0].toUpperCase().padStart(6)}  ${cut('', 10)} ${'ДОЛЯ'.padStart(4)}`;
    return `<div class="list alt a-console"><div class="ch">${esc(hd)}</div>${shown.map((p, i) => {
      const n = Math.round(rel(p) / 10);
      const line = `${String(i + 1).padStart(2)} ${cut(aliasOf(nm(p)), 11)}${SV[ST](p).padStart(6)}  ${'█'.repeat(n)}${'░'.repeat(10 - n)} ${pc(p).padStart(4)}`;
      return `<div class="ai cl${p === me ? ' me' : ''}" ${at(p)} data-notr>${esc(line)}</div>`; }).join('')}</div>`;
  }
  if (view === 'nearby') {
    const i = me ? ps.indexOf(me) : -1;
    if (i < 0) return null;
    const d = v => fmt(Math.abs(v));
    const row = (p, k, delta, cls) => `<div class="ai nr${p === me ? ' me' : ''}" style="--c:${cc(p)}" ${at(p)}><span class="rank">${k}</span>${classIcon(p.cls)}${nmh(p)}<b class="num ${cls || ''}">${delta != null ? delta : SV[ST](p)}</b></div>`;
    const a = ps[i - 1], b = ps[i + 1];
    let rows;
    if (i === 0) rows = row(me, 1) + (b ? row(b, 2, '+' + d(me.dps - b.dps), 'up') : '') + (ps[2] ? row(ps[2], 3, '+' + d(me.dps - ps[2].dps), 'up') : '');
    else rows = row(a, i, '−' + d(a.dps - me.dps), 'dn') + row(me, i + 1) + (b ? row(b, i + 2, '+' + d(me.dps - b.dps), 'up') : '');
    const info = i === 0 ? (b ? `вы лидер · отрыв ${d(me.dps - b.dps)}` : 'вы лидер') : `до лидера ${d(ps[0].dps - me.dps)} · вы ${((me.share || 0) * 100).toFixed(0)}% урона группы`;
    return `<div class="list alt a-nearby">${rows}<div class="ninfo">${info}</div></div>`;
  }
  if (view === 'donut') {
    let acc = 0;
    const st = shown.slice(0, 8).map(p => { const a = acc; acc = Math.min(100, acc + (p.share || 0) * 100); return `rgb(${cc(p)}) ${a.toFixed(2)}% ${acc.toFixed(2)}%`; });
    if (acc < 99.9) st.push(`rgba(255,255,255,.14) ${acc.toFixed(2)}% 100%`);
    return `<div class="list alt a-donut"><div class="dn" style="background:conic-gradient(${st.join(',')})"><b class="num">${fmt(snap.total)}<small>группа</small></b></div><div class="lg">${shown.slice(0, 8).map(p => `<div class="ai lgi${p === me ? ' me' : ''}" ${at(p)}><i style="background:rgb(${cc(p)})"></i>${nmh(p)}<b class="num">${pc(p)}</b></div>`).join('')}</div></div>`;
  }
  return null;
}

// Меню игрока по правой кнопке: скопировать ник (вставить в игре в поиск друзей, приглашение или чат) и разбивка по навыкам.
// Программа только читает трафик игры и ничего в неё не отправляет, поэтому «в друзья» и «пригласить» делаются в самой игре.
let pmenu = null;
function closeMenu() { if (pmenu) { pmenu.remove(); pmenu = null; } }
document.addEventListener('mousedown', e => { if (pmenu && !pmenu.contains(e.target)) closeMenu(); }, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
window.addEventListener('blur', closeMenu);
document.addEventListener('contextmenu', e => {
  const r = e.target.closest && e.target.closest('.row[data-nick], .me1[data-nick], .ai[data-nick]');
  e.preventDefault();
  closeMenu();
  const nick = r?.dataset.nick || '', known = nick && !nick.startsWith('#');
  const m = document.createElement('div');
  m.className = 'pmenu';
  m.innerHTML = (r ? `<div class="pm-h" data-notr>${esc(nick)}</div>
    <button type="button" data-a="copy"${known ? '' : ' disabled'}>${known ? 'Скопировать ник' : 'Ник пока неизвестен'}</button>
    <button type="button" data-a="skills"${r.dataset.id ? '' : ' disabled'}>Разбивка по навыкам</button>` : '') +
    '<button type="button" data-a="diag">Скопировать диагностику</button>';
  if (typeof translate === 'function') translate(m, S?.lang);
  document.body.appendChild(m);
  const x = Math.min(e.clientX, innerWidth - m.offsetWidth - 4), y = Math.min(e.clientY, innerHeight - m.offsetHeight - 4);
  m.style.left = Math.max(2, x) + 'px'; m.style.top = Math.max(2, y) + 'px';
  m.onclick = async ev => {
    const a = ev.target.closest('button[data-a]');
    if (!a || a.disabled) return;
    if (a.dataset.a === 'diag') {
      a.disabled = true;
      try {
        await api.copyDiag();
        if (pmenu === m) closeMenu();
      } catch {
        a.textContent = typeof tr === 'function' ? tr('Не удалось скопировать диагностику', S?.lang) : 'Не удалось скопировать диагностику';
        a.disabled = false;
      }
    }
    else if (a.dataset.a === 'copy') { api.copy(nick); a.textContent = 'Скопировано ✓'; setTimeout(closeMenu, 700); }
    else { api.open('breakdown', +r.dataset.id); closeMenu(); }
  };
  pmenu = m;
  setTimeout(() => { if (pmenu === m) closeMenu(); }, 8000);
});

// Сравнение своего DPS с рекордом на этом боссе (после первых 20 секунд боя — раньше цифры скачут).
function recordLine(me) {
  const best = me && snap.boss?.name ? records[snap.boss.name] : 0;
  if (!best || !me.dps || (snap.combatMs || 0) < 20000) return '';
  const d = me.dps / best - 1, pct = Math.round(Math.abs(d) * 100);
  return `<span class="rec ${d >= 0 ? 'up' : 'down'}" title="Ваш рекорд на этом боссе: ${fmt(best)} DPS">${d >= 0 ? '▲' : '▼'} ${pct}% к рекорду</span>`;
}

api.on('settings', s => { S = s; chrome(); render(); showLimit(); });
api.on('status', s => { status = s; if (!matches(snap)) render(); });
api.on('snap', s => { snap = s; render(); });
api.on('records', r => { records = r || {}; });
// Пинг до игрового сервера (считается по трафику игры): полоски сигнала и миллисекунды.
function showPing(ms, est, dbg) {
  const dt = dbg ? '\nОтветов игры на пинг: ' + (dbg.n | 0) + (dbg.jit > 0 ? '\nДжиттер (колебание задержки): ' + dbg.jit + ' мс' : '') : '';
  const el = $('ping');
  if (ms === -2) {
    // игра идёт через ускоритель/VPN: он сам подтверждает пакеты, настоящий пинг знает только он
    el.className = 'ping vpn';
    el.innerHTML = `<svg width="11" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l8 3v6c0 4.5-3.4 8-8 9c-4.6-1-8-4.5-8-9V6z"/></svg>VPN`;
    el.title = 'Игра идёт через ускоритель или VPN — пинг появится после первого ответа игры (до 10 секунд)' + dt;
    el.hidden = false; return;
  }
  if (ms == null || ms < 0) { el.hidden = true; return; }
  const q = ms < 80 ? 'good' : ms < 150 ? 'mid' : 'bad', n = ms < 80 ? 3 : ms < 150 ? 2 : 1;
  const bars = [0, 1, 2].map(i => `<rect x="${1 + i * 4}" y="${8 - i * 3}" width="2.6" height="${3 + i * 3}" rx="1" fill="currentColor" opacity="${i < n ? 1 : .28}"/>`).join('');
  el.className = 'ping ' + q;
  el.innerHTML = `<svg width="13" height="12" viewBox="0 0 13 12" aria-hidden="true">${bars}</svg>${est ? '~' : ''}${ms}<span class="u">мс</span>`;
  el.title = est ? 'Примерный пинг до адреса сервера: ' + ms + ' мс. Точный — по ответу игры на её пинг-запрос — появится в течение 10 секунд' + dt : 'Пинг до игрового сервера (весь путь, с ускорителем): ' + ms + ' мс. Точный замер игра даёт раз в 10 секунд, между ними число меняется вместе с задержкой соединения' + dt;
  el.hidden = false;
}
// Лимит времени подземелья или босса: считаем обратный отсчёт сами, раз в секунду.
let limitTimer = null, limitTick = 0;
function showLimit() {
  const el = $('limit'); if (!el) return;
  const t = limitTimer, left = t ? t.endMs - Date.now() : 0;
  if (!t || left <= -1500 || (S && S.ovLimit === false)) { el.hidden = true; clearInterval(limitTick); limitTick = 0; if (t && left <= -1500) limitTimer = null; return; }
  const s = Math.max(0, Math.ceil(left / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = s % 60;
  const clock = (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(ss).padStart(2, '0');
  const hot = left < 60000 || left < (t.endMs - t.startMs) / 10;
  const what = t.kind === 256 ? 'Время на босса' : t.kind === 1 ? 'Ожидание после входа' : 'Лимит времени подземелья';
  el.className = 'limit' + (hot ? ' hot' : '');
  el.innerHTML = `<svg width="11" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 3h14M5 21h14M7 3v4l5 5-5 5v4M17 3v4l-5 5 5 5v4"/></svg>${clock}`;
  el.title = what + ' закончится в ' + new Date(t.endMs).toLocaleTimeString('ru-RU');
  el.hidden = false;
  if (!limitTick) limitTick = setInterval(showLimit, 1000);
}
api.on('timer', t => { limitTimer = t; showLimit(); });
api.on('ping', p => showPing(p && p.ms, p && p.est, p && p.dbg));
api.on('lag', () => { const el = $('ping'); if (!el) return; el.classList.add('spike'); setTimeout(() => el.classList.remove('spike'), 9000); });
api.state().then(st => { limitTimer = st.timer || null; showPing(st.ping, st.pingEst, st.pingDbg); records = st.records || {}; S = st.settings; status = st.status; snap = st.snap; chrome(); render(); showLimit(); });
