/* 年度提问年鉴 2026 · 设计升级版首页逻辑 */
(function () {
  'use strict';
  const AG = Object.fromEntries(window.AGENTS.map(a => [a.key, a]));
  const ORDER = window.AGENTS.map(a => a.key);
  const num = n => (n || 0).toLocaleString();
  const fmtW = n => n >= 10000 ? (n / 10000).toFixed(1) + ' 万' : num(n);
  const hrs = ms => (ms / 3600000).toFixed(1);
  const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const pad2 = n => String(n).padStart(2, '0');
  const dayKey = d => d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
  const $ = id => document.getElementById(id);
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 浅色主题（body.light-theme）与深色年鉴共用同一套逻辑，仅图表色板不同
  const LIGHT = document.body.classList.contains('light-theme');
  const PAL = LIGHT ? {
    accent: '#FF6B3F',
    cal: ['#E8E1D4', '#F7D9C8', '#F2B590', '#EB8B5D', '#E06133', '#B93A12'],
    hm: ['#E8E1D4', '#F6D9C8', '#F1B694', '#EA8C60', '#E06133', '#C4481D', '#9B3311'],
    periods: ['#4F6FE8', '#E8461F', '#128F6B', '#D99A00']
  } : {
    accent: '#D9FF43',
    cal: ['#1b1f27', '#33461a', '#4f6b20', '#7a9c26', '#a8cf2e', '#d9ff43'],
    hm: ['#1b1f27', '#2a3a17', '#3e571c', '#597a21', '#7c9e27', '#a9ce2f', '#d9ff43'],
    periods: ['#7AA2FF', '#D9FF43', '#49C6A8', '#FF9F5A']
  };

  if (!window.STATS) {
    document.querySelector('main').insertAdjacentHTML('afterbegin',
      '<div style="padding:120px 20px;text-align:center;color:#7C8291;font-size:14px">还没有数据。<br><br>先在 pipeline/ 目录运行 python run_all.py，再刷新本页。</div>');
    const veil = $('veil'); if (veil) veil.remove();
    return;
  }

  const S = window.STATS, T = S.total, E = S.extra || {};
  const firstDate = T.first.slice(0, 10), lastDate = T.last.slice(0, 10);

  /* ---------- 0. 顶层文案与动态数字 ---------- */
  $('heroDate').textContent = firstDate.replace(/-/g, '.') + ' — ' + lastDate.slice(5).replace(/-/g, '.');
  $('heroSub').innerHTML = `${T.spanDays} 天里，我在 Windows 本机留下 <b>${num(T.sessions)} 场会话</b>、<b>${hrs(T.effMs)} 小时</b>有效对话，把 <b>${fmtW(T.userChars)} 字</b>的问题交给了 <b>${ORDER.length} 个 AI</b>。`;
  $('ctaTurns').textContent = num(T.turns);
  const six = document.querySelector('.hero-lead .six') || document.querySelector('.six'); if (six) six.textContent = ORDER.length;

  function fmtCount(n, div, dec, sep) {
    let s = (n / (div || 1)).toFixed(dec || 0);
    if (sep) {
      const p = s.split('.');
      p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
      s = p.join('.');
    }
    return s;
  }
  function setCount(el, v, opt) {
    opt = opt || {};
    el.dataset.count = v;
    if (opt.div) el.dataset.div = opt.div;
    if (opt.dec) el.dataset.dec = opt.dec;
    if (opt.sep) el.dataset.sep = '1';
    el.textContent = fmtCount(v, opt.div || 1, opt.dec || 0, !!opt.sep);
  }
  const heroNum = document.querySelector('.hero-num');
  setCount(heroNum, T.turns, { sep: true });
  setCount(document.querySelector('.hc-big b'), T.spanDays);
  const hcRows = document.querySelectorAll('.hc-rows > div i');
  [ [T.sessions], [T.userChars, { div: 10000, dec: 1 }], [T.tools, { sep: true }], [T.thinks, { sep: true }], [T.effMs, { div: 3600000, dec: 1 }], [T.activeDays] ]
    .forEach((x, i) => { if (hcRows[i]) setCount(hcRows[i], x[0], x[1] || {}); });

  // 顶部平台胶囊
  $('heroPlats').innerHTML = ORDER.map(k => `<span class="pchip"><img src="${AG[k].icon}" alt="">${esc(AG[k].name)}</span>`).join('');

  // 跑马灯
  const tkItems = [
    [num(T.turns), '次提问'], [num(T.sessions), '场会话'], [fmtW(T.userChars), '字输入'],
    [num(T.tools), '次工具调用'], [num(T.thinks), '个思考块'], [ORDER.length, '个 Agent 平台'],
    [T.spanDays, '天跨度'], [hrs(T.effMs), '小时有效对话']
  ];
  const tkHtml = tkItems.map(x => `<span class="tk"><b>${x[0]}</b><i>${x[1]}</i></span><em>✦</em>`).join('');
  $('tickerTrack').innerHTML = tkHtml + tkHtml;

  /* ---------- 工具函数：tooltip 数据仓库 ---------- */
  let TIPS = [];
  const tipIdx = html => { TIPS.push(html); return TIPS.length - 1; };

  /* ---------- 日期序列（补齐无提问日） ---------- */
  const daily = S.daily || {};
  const dayList = [];
  {
    const d0 = new Date(firstDate + 'T00:00:00'), d1 = new Date(lastDate + 'T00:00:00');
    for (let d = new Date(d0); d <= d1; d.setDate(d.getDate() + 1)) dayList.push(dayKey(d));
  }
  const totByDay = dayList.map(d => ORDER.reduce((s, k) => s + ((daily[d] || {})[k] || 0), 0));
  const maxDay = Math.max(1, ...totByDay);
  const peakDate = dayList[totByDay.indexOf(maxDay)];
  const dayTotalMap = {};
  dayList.forEach((d, i) => { dayTotalMap[d] = totByDay[i]; });

  /* ============================================================
     01 全景 Bento
     ============================================================ */
  const kpis = [
    { k: '会话总数', v: num(T.sessions), unit: '场', s: ORDER.length + ' 个 Agent 合计', raw: T.sessions },
    { k: '我的输入', v: (T.userChars / 10000).toFixed(1), unit: '万字', s: '提问文本字符数，均 ' + Math.round(T.userChars / T.turns) + ' 字/次', raw: T.userChars, div: 10000, dec: 1, unit: '万字' },
    { k: 'AI 输出', v: (T.aiChars / 10000).toFixed(1), unit: '万字', s: '回答正文，不含工具参数与结果', raw: T.aiChars, div: 10000, dec: 1 },
    { k: '工具调用', v: num(T.tools), unit: '次', s: '按 AI 消息中的 tool 调用统计', raw: T.tools },
    { k: '思考块', v: num(T.thinks), unit: '个', s: '模型推理过程（可折叠查看）', raw: T.thinks },
    { k: '有效对话时长', v: hrs(T.effMs), unit: '小时', s: '相邻消息 ≤15 分钟累加', raw: T.effMs, div: 3600000, dec: 1 },
    { k: '时间跨度', v: num(T.spanDays), unit: '天', s: firstDate + ' 起 · 活跃 ' + T.activeDays + ' 天 · 覆盖 ' + Math.round(T.activeDays / T.spanDays * 100) + '%', raw: T.spanDays, wide: true }
  ];
  // 迷你面积图
  const sparkW = 520, sparkH = 64;
  const sPts = totByDay.map((v, i) => [(i / Math.max(1, totByDay.length - 1) * sparkW), sparkH - 6 - (v / maxDay) * (sparkH - 12)]);
  const sLine = sPts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
  const sArea = sLine + ` L${sparkW},${sparkH} L0,${sparkH} Z`;
  const sparkSvg = `<svg viewBox="0 0 ${sparkW} ${sparkH}" preserveAspectRatio="none" aria-hidden="true">
    <defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${PAL.accent}" stop-opacity=".32"/><stop offset="1" stop-color="${PAL.accent}" stop-opacity="0"/></linearGradient></defs>
    <path d="${sArea}" fill="url(#sg)"></path>
    <path d="${sLine}" fill="none" stroke="${PAL.accent}" stroke-width="1.6" vector-effect="non-scaling-stroke" stroke-linejoin="round" stroke-linecap="round"></path>
  </svg>`;

  const featHtml = `
    <div class="kpi kpi-feat" data-reveal>
      <div class="k">我的提问 · MY QUESTIONS</div>
      <div class="v"><span data-count="${T.turns}" data-sep="1">${num(T.turns)}</span><small>次</small></div>
      <div class="s">每问一次算一次，含追问、插话与纠正</div>
      <div class="feat-stats">
        <div><span>全期日均</span><b>${(T.turns / T.spanDays).toFixed(1)}<em>次 / 天</em></b></div>
        <div><span>活跃日均</span><b>${(T.turns / T.activeDays).toFixed(1)}<em>次 / 活跃日</em></b></div>
        <div><span>单日峰值</span><b>${num(maxDay)}<em>次 · ${peakDate.slice(5)}</em></b></div>
      </div>
      <div class="spark">${sparkSvg}</div>
    </div>`;
  const kpiHtml = kpis.map((x, i) => `
    <div class="kpi${x.wide ? ' kpi-wide' : ''}" data-reveal style="--d:${60 + i * 55}ms">
      <div class="k">${x.k}</div>
      <div class="v"><span data-count="${x.raw}"${x.div ? ` data-div="${x.div}"` : ''}${x.dec ? ` data-dec="${x.dec}"` : ''}${x.raw >= 1000 && !x.div ? ' data-sep="1"' : ''}>${x.v}</span><small>${x.unit}</small></div>
      <div class="s">${x.s}</div>
    </div>`).join('');
  $('kpis').innerHTML = featHtml + kpiHtml;

  /* ============================================================
     02 六端
     ============================================================ */
  const maxTurns = Math.max(...ORDER.map(k => S.agents[k].turns), 1);
  $('agentsGrid').innerHTML = ORDER.map((k, i) => {
    const a = S.agents[k], m = AG[k];
    const share = (a.turns / T.turns * 100);
    return `<a class="agent" href="detail.html?agent=${k}" style="--c:${m.color};--w:${(a.turns / maxTurns * 100).toFixed(2)}%;--d:${i * 70}ms" data-reveal>
      <div class="agent-top">
        <span class="ico"><img src="${m.icon}" alt=""></span>
        <div><div class="nm">${esc(m.name)}</div><div class="ds">${esc(m.desc)}</div></div>
        <span class="arw">↗</span>
      </div>
      <div class="agent-big"><b>${num(a.turns)}</b><small>次提问</small><span class="share">占比 ${share.toFixed(1)}%</span></div>
      <div class="agent-bar"><i></i></div>
      <div class="agent-rows">
        <div class="ar"><span>会话</span><b>${num(a.sessions)} 场</b></div>
        <div class="ar"><span>我的输入 / AI 输出</span><b>${fmtW(a.userChars)} / ${fmtW(a.aiChars)} 字</b></div>
        <div class="ar"><span>工具调用</span><b>${num(a.tools)} 次</b></div>
        <div class="ar"><span>思考块</span><b>${num(a.thinks)} 个</b></div>
        <div class="ar"><span>有效对话</span><b>${hrs(a.effMs)} 小时 · 活跃 ${a.activeDays} 天</b></div>
      </div>
      <div class="agent-go"><span>进入 ${esc(m.name)} 会话记录</span><i>→</i></div>
    </a>`;
  }).join('');

  /* ============================================================
     03 横向对照
     ============================================================ */
  const mrows = [
    { label: '我的提问（次）', val: k => S.agents[k].turns, txt: k => num(S.agents[k].turns) },
    { label: '会话数', val: k => S.agents[k].sessions, txt: k => num(S.agents[k].sessions) + ' 场' },
    { label: '平均每场提问', val: k => S.agents[k].avgTurns, txt: k => S.agents[k].avgTurns + ' 次' },
    { label: '平均每次输入', val: k => S.agents[k].avgCharsPerTurn, txt: k => num(S.agents[k].avgCharsPerTurn) + ' 字' },
    { label: '我的输入字数', val: k => S.agents[k].userChars, txt: k => num(S.agents[k].userChars) },
    { label: 'AI 输出字数', val: k => S.agents[k].aiChars, txt: k => num(S.agents[k].aiChars) },
    { label: '工具调用', val: k => S.agents[k].tools, txt: k => num(S.agents[k].tools) + ' 次' },
    { label: '思考块', val: k => S.agents[k].thinks, txt: k => num(S.agents[k].thinks) + ' 个' },
    { label: '有效对话时长', val: k => S.agents[k].effMs, txt: k => hrs(S.agents[k].effMs) + ' h' },
    { label: '活跃天数', val: k => S.agents[k].activeDays, txt: k => S.agents[k].activeDays + ' 天' },
    { label: '首条 / 末条', txt: k => S.agents[k].first.slice(0, 10) + ' → ' + S.agents[k].last.slice(0, 10) },
    { label: '单场最多提问', val: k => S.agents[k].longest ? S.agents[k].longest.turns : -1, txt: k => S.agents[k].longest ? S.agents[k].longest.turns + ' 次' : '—' }
  ];
  $('table').innerHTML = `
    <thead><tr><th>指标</th>${ORDER.map(k => `<th><span class="thdot" style="--c:${AG[k].color}"></span>${esc(AG[k].name)}</th>`).join('')}</tr></thead>
    <tbody>${mrows.map(r => {
      let bestK = null;
      if (r.val) {
        let bv = -Infinity;
        ORDER.forEach(k => { const v = r.val(k); if (v > bv) { bv = v; bestK = k; } });
        if (bv <= 0) bestK = null;
      }
      return `<tr><td>${r.label}</td>${ORDER.map(k => `<td class="${k === bestK ? 'best' : ''}">${r.txt(k)}</td>`).join('')}</tr>`;
    }).join('')}</tbody>
    <tfoot><tr><td>合计</td><td>${num(T.turns)} 次提问 · ${num(T.sessions)} 场</td>${ORDER.slice(1).map(() => '<td>—</td>').join('')}</tr></tfoot>`;

  /* ============================================================
     04 轨迹：每日堆叠柱
     ============================================================ */
  const ymax = Math.max(10, Math.ceil(maxDay / 50) * 50);
  $('dayAxis').innerHTML = [0, ymax / 2, ymax].map(v => `<span style="bottom:${(v / ymax * 100).toFixed(1)}%">${num(v)}</span>`).join('');
  $('bars').innerHTML = dayList.map((d, i) => {
    const tot = totByDay[i], row = daily[d] || {};
    const segs = ORDER.map(k => {
      const v = row[k] || 0; if (!v) return '';
      const t = `${AG[k].name} · ${num(v)} 次`;
      return `<span style="height:${(v / ymax * 100).toFixed(2)}%;background:${AG[k].color}" data-tip-idx="${tipIdx(`<span class="tdim">${d}</span> · <b>${esc(AG[k].name)}</b> · ${num(v)} 次`)}"></span>`;
    }).join('');
    let tipHtml = `<b>${d}</b> · ${num(tot)} 次提问`;
    if (tot) {
      tipHtml += ORDER.filter(k => row[k]).sort((a, b) => row[b] - row[a]).map(k => `<div class="trow"><span><i style="background:${AG[k].color}"></i>${esc(AG[k].name)}</span><b>${num(row[k])}</b></div>`).join('');
    } else {
      tipHtml += '<div class="tdim">这一天没有提问</div>';
    }
    return `<div class="dcol${tot ? '' : ' zero'}" style="--i:${i}" data-tip-idx="${tipIdx(tipHtml)}">${segs}</div>`;
  }).join('');
  // x 轴月份刻度
  const mTicks = [];
  let prevM = null;
  dayList.forEach((d, i) => { const m = d.slice(5, 7); if (m !== prevM) { mTicks.push({ i, label: (+m) + ' 月' }); prevM = m; } });
  $('dayX').innerHTML = mTicks.map((t, j) => `<span style="left:${((t.i + .5) / dayList.length * 100).toFixed(2)}%;${j === 0 ? 'transform:none' : ''}">${t.label}</span>`).join('');
  $('legend').innerHTML = ORDER.map(k => `<span><i style="background:${AG[k].color}"></i>${esc(AG[k].name)}</span>`).join('');
  $('dayChips').innerHTML = `
    <div class="chip"><span>PEAK DAY</span><b><em>${num(maxDay)}</em> 次 · ${peakDate.slice(5)}</b></div>
    <div class="chip"><span>DAILY AVG</span><b><em>${(T.turns / T.spanDays).toFixed(1)}</em> 次 / 天</b></div>
    <div class="chip"><span>ACTIVE</span><b><em>${T.activeDays}</em> / ${T.spanDays} 天</b></div>`;

  /* 活跃日历 */
  const calObj = dayList.map(k => { const dt = new Date(k + 'T00:00:00'); return { key: k, v: dayTotalMap[k] || 0, day: dt.getDate(), month: dt.getMonth() + 1 }; });
  const firstDateObj = new Date(firstDate + 'T00:00:00');
  const startPad = (firstDateObj.getDay() + 6) % 7;
  const cellsArr = [];
  for (let i = 0; i < startPad; i++) cellsArr.push(null);
  calObj.forEach(x => cellsArr.push(x));
  while (cellsArr.length % 7) cellsArr.push(null);
  const weeks = [];
  for (let i = 0; i < cellsArr.length; i += 7) weeks.push(cellsArr.slice(i, i + 7));
  const calLv = v => v === 0 ? PAL.cal[0] : v <= 3 ? PAL.cal[1] : v <= 10 ? PAL.cal[2] : v <= 25 ? PAL.cal[3] : v <= 60 ? PAL.cal[4] : PAL.cal[5];
  let prevMonth = null;
  $('calMonths').innerHTML = weeks.map(w => {
    const c = w.find(Boolean); if (!c) return '<span></span>';
    if (c.month !== prevMonth) { prevMonth = c.month; return `<span>${c.month} 月</span>`; }
    return '<span></span>';
  }).join('');
  let ci = 0;
  $('heat').innerHTML = weeks.map(w => `<div class="wcol">${w.map(x => {
    if (!x) return '<div class="cd" style="background:transparent"></div>';
    const idx = ci++;
    const tip = x.v ? `<b>${x.key}</b> · ${num(x.v)} 次提问` : `<b>${x.key}</b> · <span class="tdim">无提问</span>`;
    return `<div class="cd" style="background:${calLv(x.v)};--i:${idx}" data-tip-idx="${tipIdx(tip)}"></div>`;
  }).join('')}</div>`).join('');
  $('heatAxis').innerHTML = `<span>${firstDate}</span><span style="margin-left:auto">${lastDate}</span>`;
  $('heatSub').textContent = `每列一周（周一在上），每格一天；颜色越深代表当日提问越多（最深 ${maxDay} 次）`;

  // 连续活跃
  let bestStreak = 1, bestFrom = dayList[0], bestTo = dayList[0], run = 1, runFrom = dayList[0];
  const activeDays = dayList.filter(d => dayTotalMap[d] > 0);
  if (activeDays.length) {
    bestStreak = 1; bestFrom = bestTo = runFrom = activeDays[0]; run = 1;
    for (let i = 1; i < activeDays.length; i++) {
      const gap = (new Date(activeDays[i] + 'T00:00:00') - new Date(activeDays[i - 1] + 'T00:00:00')) / 86400000;
      if (gap === 1) run++; else { run = 1; runFrom = activeDays[i]; }
      if (run > bestStreak) { bestStreak = run; bestFrom = runFrom; bestTo = activeDays[i]; }
    }
  }
  const peakRow = daily[peakDate] || {};
  const peakDesc = ORDER.filter(k => peakRow[k]).sort((a, b) => peakRow[b] - peakRow[a]).slice(0, 2)
    .map(k => `${AG[k].short} ${num(peakRow[k])}`).join(' · ');
  const clock = E.clock || {};
  $('calStats').innerHTML = `
    <div class="cs"><div class="csk">活跃天数</div><div class="csv">${T.activeDays}<small> / ${T.spanDays} 天</small></div><div class="css">覆盖率 ${Math.round(T.activeDays / T.spanDays * 100)}% · 日均 ${(T.turns / T.activeDays).toFixed(1)} 次/活跃日</div></div>
    <div class="cs"><div class="csk">最长连续活跃</div><div class="csv">${bestStreak}<small> 天</small></div><div class="css">${bestFrom.slice(5)} → ${bestTo.slice(5)}</div></div>
    <div class="cs"><div class="csk">单日峰值</div><div class="csv">${num(maxDay)}<small> 次</small></div><div class="css">${peakDate} · ${peakDesc}</div></div>
    <div class="cs"><div class="csk">最晚提问时刻</div><div class="csv">${clock.latest ? clock.latest.hm : '—'}</div><div class="css">${clock.latest ? clock.latest.date + '（最早 ' + (clock.earliest ? clock.earliest.hm : '—') + '）' : ''}</div></div>`;

  /* ============================================================
     05 节律：星期 × 小时
     ============================================================ */
  const hourWd = E.hourWd || [];
  const hourly = E.hourly || [];
  const wdNames = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];
  const maxCell = Math.max(1, ...hourWd.flat());
  const hmLv = v => {
    if (!v) return PAL.hm[0];
    const r = v / maxCell;
    return r <= .05 ? PAL.hm[1] : r <= .12 ? PAL.hm[2] : r <= .25 ? PAL.hm[3] : r <= .45 ? PAL.hm[4] : r <= .7 ? PAL.hm[5] : PAL.hm[6];
  };
  $('hmDays').innerHTML = wdNames.map((n, i) => `<span>${n}<em>${num((E.weekday || [])[i] || 0)}</em></span>`).join('');
  let hi = 0;
  $('hmGrid').innerHTML = hourWd.map((row, wi) => `<div class="hrow">${row.map((v, h) => {
    const tip = v ? `<b>${wdNames[wi]} ${h}:00–${h}:59</b> · ${num(v)} 次提问` : `<b>${wdNames[wi]} ${h}:00–${h}:59</b> · <span class="tdim">无提问</span>`;
    return `<div class="hc" style="background:${hmLv(v)};--i:${hi++}" data-tip-idx="${tipIdx(tip)}"></div>`;
  }).join('')}</div>`).join('');
  $('hmHours').innerHTML = Array.from({ length: 24 }, (_, h) => `<span>${h}</span>`).join('');
  const maxHour = Math.max(1, ...hourly);
  $('hm24').innerHTML = hourly.map((v, h) => {
    const tip = `<b>${h}:00–${h}:59</b> · ${num(v)} 次提问`;
    const hp = Math.max(v ? 4 : 1, v / maxHour * 100);
    return `<div class="h24" style="--i:${h}" data-tip-idx="${tipIdx(tip)}"><i style="--h:${hp.toFixed(1)}%;background:${hmLv(v)}"></i></div>`;
  }).join('');
  (() => {
    let bi = 0, bh = 0, bv = -1;
    hourWd.forEach((row, wi) => row.forEach((v, h) => { if (v > bv) { bv = v; bi = wi; bh = h; } }));
    $('hmNote').textContent = `颜色越深提问越密；最密集的一格是 ${wdNames[bi]} ${bh}:00–${bh}:59 · ${num(bv)} 次，灰格 = 该时段没有提问`;
  })();

  const periodSum = (a, b) => hourly.slice(a, b).reduce((x, y) => x + y, 0);
  const periods = [
    { n: '上午 6–12', v: periodSum(6, 12), c: PAL.periods[0] },
    { n: '下午 12–18', v: periodSum(12, 18), c: PAL.periods[1] },
    { n: '晚间 18–24', v: periodSum(18, 24), c: PAL.periods[2] },
    { n: '深夜 0–6', v: periodSum(0, 6), c: PAL.periods[3] }
  ].map(p => ({ ...p, pct: T.turns ? p.v / T.turns * 100 : 0 }));
  $('periodBar').innerHTML = periods.map((p, i) => `<i style="--i:${i};width:${p.pct.toFixed(2)}%;background:${p.c}" data-tip-idx="${tipIdx(`<b>${p.n}</b> · ${num(p.v)} 次（${p.pct.toFixed(1)}%）`)}"></i>`).join('');
  $('periodLegend').innerHTML = periods.map(p => `<span><i style="background:${p.c}"></i>${p.n} <b>${p.v && p.pct < 1 ? '<1' : p.pct.toFixed(0)}%</b></span>`).join('');
  const topHours = hourly.map((v, h) => ({ h, v })).sort((a, b) => b.v - a.v).slice(0, 3);
  const wd = E.weekday || [0, 0, 0, 0, 0, 0, 0];
  const wdMax = Math.max(...wd);
  const weekend = wd[5] + wd[6];
  const weekendPct = T.turns ? weekend / T.turns * 100 : 0;
  $('hmKv').innerHTML = `
    <div class="kv"><span>最集中的 3 个时段</span><b>${topHours.map(x => x.h + ':00').join(' · ')}</b><em>${topHours.map(x => num(x.v) + ' 次').join(' / ')}</em></div>
    <div class="kv"><span>下午（12–18 时）</span><b>${num(periods[1].v)} 次 · ${periods[1].pct.toFixed(0)}%</b><em>一天里最主要的开工时段</em></div>
    <div class="kv"><span>一周里最忙的那天</span><b>${wdNames[wd.indexOf(wdMax)]} · ${num(wdMax)} 次</b><em>${wdNames.map((n, i) => n + ' ' + wd[i]).join(' · ')}</em></div>
    <div class="kv"><span>周末 vs 工作日</span><b>周末 ${weekendPct.toFixed(0)}% · ${num(weekend)} 次</b><em>周六 ${num(wd[5])} 次，周日 ${num(wd[6])} 次；深夜（0–6 时）仅 ${num(periods[3].v)} 次</em></div>`;

  /* ============================================================
     06 工具 / 精力
     ============================================================ */
  $('toolKinds').textContent = num(E.toolNames || 0);
  $('groupCount').textContent = num(E.groupCount || 0);
  const toolsTop = E.toolsTop || [];
  const maxTool = Math.max(1, ...toolsTop.map(t => t.total));
  $('toolBars').innerHTML = toolsTop.map((t, i) => {
    const pct = t.total / maxTool * 100;
    const inner = ORDER.filter(k => t.by[k]).map(k => {
      const tip = `<b>${esc(AG[k].name)}</b> · ${esc(t.name)} · ${num(t.by[k])} 次`;
      return `<i style="width:${(t.by[k] / t.total * 100).toFixed(2)}%;background:${AG[k].color}" data-tip-idx="${tipIdx(tip)}"></i>`;
    }).join('');
    return `<div class="hb" style="--i:${i}">
      <div class="hbl" title="${esc(t.name)}">${esc(t.name)}</div>
      <div class="hbt" data-tip-idx="${tipIdx(`<b>${esc(t.name)}</b> · 共 ${num(t.total)} 次`)}"><div class="hbf" style="--w:${pct.toFixed(2)}%">${inner}</div></div>
      <div class="hbv">${num(t.total)} 次</div>
    </div>`;
  }).join('');
  $('toolLegend').innerHTML = ORDER.map(k => `<span><i style="background:${AG[k].color}"></i>${esc(AG[k].name)}</span>`).join('');

  const groupsTop = E.groupsTop || [];
  const maxGroup = Math.max(1, ...groupsTop.map(g => g.turns));
  $('groupBars').innerHTML = groupsTop.map((g, i) => {
    const m = AG[g.agent] || { name: g.agent, short: g.agent, color: '#888' };
    const pct = g.turns / maxGroup * 100;
    const tip = `<b>${esc(m.name)} · ${esc(g.group)}</b><br>${num(g.turns)} 次提问 · ${num(g.sessions)} 场会话`;
    return `<div class="hb" style="--i:${i}">
      <div class="hbl" title="${esc(g.group)}"><span class="gtag" style="background:${m.color}"></span>${esc(g.group)}<em>${esc(m.short)}</em></div>
      <div class="hbt" data-tip-idx="${tipIdx(tip)}"><div class="hbf" style="--w:${pct.toFixed(2)}%"><i style="width:100%;background:${m.color}"></i></div></div>
      <div class="hbv">${num(g.turns)} 次 · ${g.sessions} 场</div>
    </div>`;
  }).join('');

  /* ============================================================
     07 深度：Top 10
     ============================================================ */
  const topSessions = E.topSessions || [];
  $('topList').innerHTML = topSessions.map((x, i) => {
    const href = `detail.html?agent=${x.agent}&id=${encodeURIComponent(x.id)}`;
    const m = AG[x.agent] || { name: x.agent, short: x.agent, color: '#888', icon: '' };
    return `<a class="ts" href="${href}">
      <div class="ts-r">${pad2(i + 1)}</div>
      <div class="ts-main">
        <div class="ts-title" title="${esc(x.title)}">${esc(x.title)}</div>
        <div class="ts-meta">
          <span class="ptag" style="--c:${m.color}"><img src="${m.icon}" alt="">${esc(m.short)}</span>
          <span class="ts-proj">${esc(x.group || '—')}</span>
          <span class="ts-date">${esc((x.start || '').slice(0, 10))}</span>
        </div>
      </div>
      <div class="ts-stats">
        <div class="st-main"><span>提问</span><b>${num(x.turns)}</b></div>
        <div><span>工具</span><b>${num(x.tools)}</b></div>
        <div><span>思考</span><b>${num(x.thinks)}</b></div>
        <div><span>输入</span><b>${fmtW(x.userChars)}</b></div>
        <div><span>AI 输出</span><b>${fmtW(x.aiChars)}</b></div>
        <span class="ts-arrow">↗</span>
      </div>
    </a>`;
  }).join('');

  function vbars(el, labels, counts, cls) {
    const max = Math.max(1, ...counts);
    const sum = counts.reduce((a, b) => a + b, 0) || 1;
    el.innerHTML = counts.map((c, i) => `<div class="vb" style="--i:${i}">
      <div class="vbv">${num(c)}</div>
      <div class="vbtrack"><i style="--h:${Math.max(1.5, c / max * 100).toFixed(1)}%"></i></div>
      <div class="vbl">${labels[i]}<small>${(c / sum * 100).toFixed(1)}%</small></div>
    </div>`).join('');
  }
  if (E.turnDist) {
    const c = E.turnDist.counts, s = c.reduce((a, b) => a + b, 0) || 1;
    const longestEver = Math.max(...ORDER.map(k => S.agents[k].longest ? S.agents[k].longest.turns : 0));
    vbars($('turnDist'), E.turnDist.labels, c, 'turn');
    $('turnSub').textContent = `${num(c[0] + c[1])} 场（${Math.round((c[0] + c[1]) / s * 100)}%）在 5 次提问内结束，${num(c.slice(3).reduce((a, b) => a + b, 0))} 场超过 15 次；最长一场 ${longestEver} 次提问`;
  }
  if (E.promptLen) {
    const c = E.promptLen.counts, s = c.reduce((a, b) => a + b, 0) || 1;
    vbars($('lenDist'), E.promptLen.labels, c, 'len');
    $('lenSub').textContent = `${num(c[0])} 次是 10 字以内的短指令；${num(c[3] + c[4])} 次（${Math.round((c[3] + c[4]) / s * 100)}%）是超过 200 字的长交代`;
  }

  /* ============================================================
     08 时间线
     ============================================================ */
  const gStart = new Date(firstDate + 'T00:00:00'), gEnd = new Date(lastDate + 'T00:00:00');
  const gSpan = Math.round((gEnd - gStart) / 86400000) + 1;
  const dayOff = s => Math.round((new Date(s + 'T00:00:00') - gStart) / 86400000);
  const orderG = ORDER.slice().sort((a, b) => S.agents[a].first.slice(0, 10) < S.agents[b].first.slice(0, 10) ? -1 : 1);
  $('gantt').innerHTML = orderG.map((k, i) => {
    const a = S.agents[k], m = AG[k];
    const l = dayOff(a.first.slice(0, 10)), r = dayOff(a.last.slice(0, 10));
    return `<div class="gt-row">
      <div class="gt-name"><img src="${m.icon}" alt=""><span>${esc(m.name)}</span></div>
      <div class="gt-track"><div class="gt-bar" style="--i:${i};--c:${m.color};left:${(l / gSpan * 100).toFixed(2)}%;width:${((r - l + 1) / gSpan * 100).toFixed(2)}%" data-tip-idx="${tipIdx(`<b>${esc(m.name)}</b> · ${a.first.slice(0, 10)} → ${a.last.slice(0, 10)}<br>活跃 ${a.activeDays} 天 · ${num(a.turns)} 次提问`)}"></div></div>
      <div class="gt-val">${a.first.slice(5, 10)} → ${a.last.slice(5, 10)} · 活跃 ${a.activeDays} 天 · ${num(a.turns)} 次</div>
    </div>`;
  }).join('');
  const ticks = [];
  for (let d = new Date(gStart.getFullYear(), gStart.getMonth() + 1, 1); d <= gEnd; d.setMonth(d.getMonth() + 1)) {
    ticks.push({ t: dayKey(d).slice(5), left: dayOff(dayKey(d)) / gSpan * 100 });
  }
  $('ganttAxis').innerHTML = `<span class="gt-left"></span><div class="gt-ticks">${ticks.map(x => `<span style="left:${x.left.toFixed(2)}%">${x.t}</span>`).join('')}</div><span class="gt-right"></span>`;

  /* ============================================================
     09 明细入口
     ============================================================ */
  $('pcount').textContent = `查看全部 ${num(T.turns)} 条提问（可检索）`;
  $('agentlinks').innerHTML = ORDER.map(k => `<a class="alink" href="detail.html?agent=${k}">${esc(AG[k].name)} 会话记录</a>`).join('');
  $('updated').textContent = 'Windows 本机 · 数据已本地汇总 · ' + new Date().toLocaleDateString('zh-CN');

  /* ============================================================
     页脚口径
     ============================================================ */
  const fps = [
    ['我的提问', `= 你每一次真实输入（含同一会话里的追问、插话、纠正）；字数 = 文本字符数（中英标点均计 1），AI 输出只统计正文，不含工具参数与工具结果。`],
    ['活跃日历 / 作息画像', `按每条“我的提问”的本地时间戳归属日期、星期（周一起算）与小时，共 ${num(T.turns)} 次全部按时间戳归属、无补值；日历色阶按单日提问次数分档（0 / ≤3 / ≤10 / ≤25 / ≤60 / >60），热力色阶按全表最大格（${maxCell} 次）的相对深浅。`],
    ['工具使用 Top 12', `统计 AI 消息里 tool 调用的名称与平台归属，共 ${num(E.toolNames || 0)} 种、${num(T.tools)} 次，与上方“工具调用”同源；未进入 Top 12 的工具可在各平台详情内查看。`],
    ['精力投向 Top 12', `按会话文件所在项目目录 / 工作区分组（共 ${num(E.groupCount || 0)} 组），同一项目名在不同平台分开计；条形长度为“我的提问”次数。`],
    ['最深度会话 Top 10', `按单场提问次数排序，点击可跳到对应平台的会话原文；开始日期为首条消息日期。`],
    ['提问形态', `单场提问次数按 ${num(T.sessions)} 场会话归档；单次提字数按每条用户消息正文文本长度归档（≤10 / 11–50 / 51–200 / 201–500 / >500 字）。`],
    ['有效对话时长', `= 会话内相邻消息间隔 ≤ 15 分钟的部分累加；会话跨度（首条到末条，含挂机）合计 ${hrs(T.durationMs)} 小时，不作为“对话时长”呈现。`],
    ['数据来源（均为只读提取，不写入客户端）', `WorkBuddy <code>~/.workbuddy/projects</code>；豆包 <code>%LOCALAPPDATA%/Doubao/.../agent_mode/workspace/.sessions</code> 任务轨迹；千问办公 <code>%APPDATA%/QwenWorkCN/data/agents.db</code>；Qoder CN <code>~/.qoder-cn/projects</code>；商汤小浣熊 <code>%APPDATA%/office-raccoon/local-chat.sqlite3</code>；Hermes <code>%LOCALAPPDATA%/hermes/state.db</code>。`],
    ['覆盖范围', `豆包只统计本机落盘的 Agent 模式任务轨迹，普通聊天在字节服务端（本地库加密），未计入；DeepSeek 桌面端本地无会话明文；Qoder 部分会话记录有压缩断链，已按文件顺序全量重建。`],
    ['离线说明', `本页面和六个会话详情页均为本地离线 HTML，数据全部来自这台 Windows 电脑，不联网、不上传。`, 1]
  ];
  $('foot').innerHTML = fps.map(f => `<p class="fp${f[2] ? ' wide' : ''}"><b>${f[0]}</b>${f[1]}</p>`).join('');

  /* ============================================================
     交互与动效
     ============================================================ */
  const veil = $('veil');
  let veilClosed = false;
  const closeVeil = () => {
    if (veilClosed || !veil) return;
    veilClosed = true;
    veil.classList.add('done');
    setTimeout(() => veil.remove(), 900);
  };
  if (document.readyState === 'complete') setTimeout(closeVeil, 620);
  else window.addEventListener('load', () => setTimeout(closeVeil, 480));
  setTimeout(closeVeil, 1800);

  // 滚动进度 + 导航高亮
  const progress = $('progress');
  const links = Array.from(document.querySelectorAll('#navLinks a'));
  const secs = Array.from(document.querySelectorAll('main section[id]'));
  let ticking = false;
  function onScroll() {
    ticking = false;
    const doc = document.documentElement;
    const max = doc.scrollHeight - window.innerHeight;
    const p = max > 0 ? window.scrollY / max : 0;
    if (progress) progress.style.width = (p * 100).toFixed(2) + '%';
    let cur = '';
    for (const s of secs) { if (s.getBoundingClientRect().top <= 150) cur = s.id; }
    links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + cur));
  }
  window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  // 滚动进入动画
  const revealEls = Array.from(document.querySelectorAll('[data-reveal],[data-anim]'));
  if ('IntersectionObserver' in window && !reduced) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -6% 0px' });
    revealEls.forEach(el => io.observe(el));
  } else {
    revealEls.forEach(el => el.classList.add('in'));
  }

  // 数字滚动
  function animateCount(el) {
    const target = parseFloat(el.dataset.count);
    if (isNaN(target)) return;
    const div = parseFloat(el.dataset.div) || 1;
    const dec = parseInt(el.dataset.dec, 10) || 0;
    const sep = el.dataset.sep === '1';
    if (reduced) { el.textContent = fmtCount(target, div, dec, sep); return; }
    const dur = 1500, t0 = performance.now();
    function step(now) {
      const p = Math.min(1, (now - t0) / dur);
      const e = 1 - Math.pow(1 - p, 4);
      el.textContent = fmtCount(target * e, div, dec, sep);
      if (p < 1) requestAnimationFrame(step); else el.textContent = fmtCount(target, div, dec, sep);
    }
    requestAnimationFrame(step);
  }
  const counters = Array.from(document.querySelectorAll('[data-count]'));
  if ('IntersectionObserver' in window && !reduced) {
    const cio = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) { animateCount(en.target); cio.unobserve(en.target); }
      });
    }, { threshold: 0.2 });
    counters.forEach(el => cio.observe(el));
  } else {
    counters.forEach(el => { el.textContent = fmtCount(parseFloat(el.dataset.count), parseFloat(el.dataset.div) || 1, parseInt(el.dataset.dec, 10) || 0, el.dataset.sep === '1'); });
  }

  // 悬浮提示
  const tipEl = $('tip');
  function placeTip(e) {
    const w = tipEl.offsetWidth, h = tipEl.offsetHeight;
    let x = e.clientX + 16, y = e.clientY + 16;
    if (x + w > window.innerWidth - 10) x = e.clientX - w - 14;
    if (y + h > window.innerHeight - 10) y = e.clientY - h - 14;
    tipEl.style.left = Math.max(6, x) + 'px';
    tipEl.style.top = Math.max(6, y) + 'px';
  }
  document.addEventListener('mouseover', e => {
    const el = e.target.closest && e.target.closest('[data-tip-idx]');
    if (!el) return;
    tipEl.innerHTML = TIPS[+el.dataset.tipIdx];
    tipEl.classList.add('on');
    placeTip(e);
  });
  document.addEventListener('mousemove', e => { if (tipEl.classList.contains('on')) placeTip(e); });
  document.addEventListener('mouseout', e => {
    const el = e.target.closest && e.target.closest('[data-tip-idx]');
    if (el && !(e.relatedTarget && el.contains(e.relatedTarget))) tipEl.classList.remove('on');
  });
  window.addEventListener('scroll', () => tipEl.classList.remove('on'), { passive: true });

  // 首页光斑跟随 + 视差
  const hero = document.querySelector('.hero');
  const glow = $('heroGlow'), ghost = $('ghost');
  if (hero && !reduced) {
    hero.addEventListener('mousemove', e => {
      const r = hero.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
      glow.style.setProperty('--mx', (px * 100).toFixed(1) + '%');
      glow.style.setProperty('--my', (py * 100).toFixed(1) + '%');
      ghost.style.transform = `translate(${((px - .5) * -28).toFixed(1)}px,${((py - .5) * -18).toFixed(1)}px)`;
    });
  }
})();