// SofortNetz AI support chat. Loaded on every page by partner.js; shows itself only when the API says the chat is enabled.
(() => {
  'use strict';
  if (window.__snChat) return;
  window.__snChat = true;
  const en = !(document.documentElement.lang || 'de').toLowerCase().startsWith('de');
  const T = en ? {
    open: 'Questions? Chat with us', title: 'SofortNetz assistant', ai: 'AI assistant · answers can contain mistakes',
    hello: 'Hi! I can help with plans, prices, coupons, installation and compatibility. What would you like to know?',
    ph: 'Type your question…', send: 'Send', close: 'Close chat', wait: 'Typing…',
    err: 'Sorry, that did not work. Please try again or write to support@sofortnetz.de.',
    note: 'Please do not enter personal data. ', privacy: 'Privacy', reset: 'New chat'
  } : {
    open: 'Fragen? Chatte mit uns', title: 'SofortNetz Assistent', ai: 'KI-Assistent · Antworten können Fehler enthalten',
    hello: 'Hallo! Ich helfe dir bei Tarifen, Preisen, Gutscheincodes, Installation und Kompatibilität. Was möchtest du wissen?',
    ph: 'Deine Frage…', send: 'Senden', close: 'Chat schließen', wait: 'Schreibt…',
    err: 'Das hat leider nicht geklappt. Bitte versuche es noch einmal oder schreib an support@sofortnetz.de.',
    note: 'Bitte keine persönlichen Daten eingeben. ', privacy: 'Datenschutz', reset: 'Neuer Chat'
  };
  const KEY = 'sn_chat';
  const load = () => { try { return JSON.parse(sessionStorage.getItem(KEY)) || []; } catch (e) { return []; } };
  const save = (h) => { try { sessionStorage.setItem(KEY, JSON.stringify(h.slice(-16))); } catch (e) { /* storage blocked */ } };
  let history = load();

  const css = `
#sn-chat-btn{position:fixed;right:22px;bottom:22px;z-index:2147482999;width:62px;height:62px;border:0;border-radius:50%;padding:0;display:grid;place-items:center;background:radial-gradient(circle at 30% 25%,#7DD3FC 0,#38BDF8 45%,#0284C7 100%);color:#fff;box-shadow:0 10px 28px #0284c766,0 0 0 4px #38bdf826;cursor:pointer;transition:transform .2s,box-shadow .2s}#sn-chat-btn:hover{transform:scale(1.07);box-shadow:0 14px 34px #0284c788,0 0 0 6px #38bdf833}#sn-chat-btn svg{width:32px;height:32px}#sn-chat-btn .dot{position:absolute;top:3px;right:3px;width:14px;height:14px;border-radius:50%;background:#22C55E;border:2.5px solid #0A1020}#sn-chat-btn .lbl{position:absolute;right:74px;top:50%;transform:translateY(-50%) translateX(6px);white-space:nowrap;background:#fff;color:#0A1020;font:600 13px 'DM Sans',Arial,sans-serif;padding:8px 13px;border-radius:999px;box-shadow:0 6px 20px #0005;opacity:0;pointer-events:none;transition:opacity .2s,transform .2s}#sn-chat-btn:hover .lbl,#sn-chat-btn.hint .lbl{opacity:1;transform:translateY(-50%)}#sn-chat-btn::after{content:'';position:absolute;inset:0;border-radius:50%;border:2px solid #38BDF8;animation:snpulse 2.4s ease-out 3}@keyframes snpulse{0%{transform:scale(1);opacity:.8}100%{transform:scale(1.6);opacity:0}}#sn-chat .av{width:36px;height:36px;flex:0 0 36px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 30% 25%,#7DD3FC 0,#38BDF8 45%,#0284C7 100%);color:#fff}#sn-chat .av svg{width:20px;height:20px}
#sn-chat{position:fixed;right:20px;bottom:20px;z-index:2147483000;width:min(380px,calc(100vw - 24px));height:min(560px,calc(100vh - 40px));height:min(560px,calc(100dvh - 40px));display:none;flex-direction:column;background:#0F172A;color:#F8FAFC;border:1px solid #2A3E5E;border-radius:16px;box-shadow:0 20px 60px #000a;overflow:hidden;font:14px/1.55 'DM Sans',Arial,sans-serif}
#sn-chat.open{display:flex}
#sn-chat header{position:static;display:flex;align-items:center;gap:10px;padding:14px 14px 12px 16px;background:#172554;border-bottom:1px solid #2A3E5E}
#sn-chat header b{font-family:Manrope,Arial,sans-serif;font-size:15px;display:block}#sn-chat header small{display:block;font-size:11px;color:#AFC1D9}
#sn-chat header div{flex:1}#sn-chat header button{background:none;border:0;color:#AFC1D9;cursor:pointer;font:inherit;font-size:12px;padding:4px 6px}#sn-chat header button.x{font-size:22px;line-height:1}
#sn-chat .log{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px}
#sn-chat .m{max-width:86%;padding:9px 12px;border-radius:13px;white-space:pre-wrap;word-wrap:break-word}
#sn-chat .m.a{background:#1E293B;align-self:flex-start;border-bottom-left-radius:4px}
#sn-chat .m.u{background:#38BDF8;color:#0A1020;align-self:flex-end;border-bottom-right-radius:4px}
#sn-chat .m a{color:#7DD3FC;text-decoration:underline;word-break:break-all}#sn-chat .m a.plan-link{display:inline-block;margin:3px 0;padding:3px 10px;border-radius:999px;background:#38BDF8;color:#0A1020;text-decoration:none;font-weight:600;font-size:12.5px;word-break:normal}#sn-chat .m b{color:#fff}#sn-chat .m.u b{color:inherit}
#sn-chat .m.w{opacity:.7;font-style:italic}
#sn-chat form{display:flex;gap:8px;padding:10px;border-top:1px solid #2A3E5E}
#sn-chat textarea{flex:1;resize:none;height:42px;max-height:110px;border:1px solid #2A3E5E;border-radius:10px;background:#0A1020;color:#F8FAFC;padding:10px 12px;font:inherit;outline:0}
#sn-chat textarea:focus{border-color:#38BDF8}
#sn-chat form button{border:0;border-radius:10px;background:#38BDF8;color:#0A1020;font:600 13px inherit;padding:0 14px;cursor:pointer}
#sn-chat form button:disabled{opacity:.5;cursor:wait}
#sn-chat .note{margin:0;padding:0 12px 9px;font-size:10.5px;color:#8DA2BF}#sn-chat .note a{color:#AFC1D9;text-decoration:underline}
@media(max-width:600px){#sn-chat{left:8px;right:8px;width:auto;top:max(8px,env(safe-area-inset-top));bottom:max(8px,env(safe-area-inset-bottom));height:auto;border-radius:14px}#sn-chat header button.x{font-size:30px;padding:2px 10px}#sn-chat textarea{font-size:16px}#sn-chat-btn{right:16px;bottom:16px;width:56px;height:56px}#sn-chat-btn .lbl{display:none}}`;

  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  // Text with **bold** and bare URLs: only sofortnetz.de links become clickable (plan links as a small button),
  // everything else stays plain text. Built with DOM nodes only, never innerHTML.
  const linkLabel = (url) => /[?&]plan=/.test(url) ? (en ? 'View plan ↗' : 'Tarif ansehen ↗') : url.replace('https://sofortnetz.de', 'sofortnetz.de') + ' ↗';
  const inline = (node, text) => {
    const parts = text.split(/\*\*(.+?)\*\*/g);
    parts.forEach((part, i) => { if (i % 2) node.appendChild(el('b', null, part)); else if (part) node.append(part); });
  };
  const rich = (node, text) => {
    const re = /https:\/\/sofortnetz\.de\/[^\s)<>"']*/g;
    let last = 0, m;
    while ((m = re.exec(text))) {
      const url = m[0].replace(/[.,;:!?]+$/, '');
      inline(node, text.slice(last, m.index));
      const a = el('a', /[?&]plan=/.test(url) ? 'plan-link' : null, linkLabel(url));
      a.href = url;
      node.append(a);
      last = m.index + url.length;
    }
    inline(node, text.slice(last));
  };

  function build(api) {
    const style = el('style'); style.textContent = css; document.head.appendChild(style);
    const btn = el('button'); btn.id = 'sn-chat-btn'; btn.type = 'button';
    const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 13v-1a8 8 0 0 1 16 0v1"/><rect x="2.5" y="12.5" width="4" height="6" rx="1.6" fill="currentColor" stroke="none"/><rect x="17.5" y="12.5" width="4" height="6" rx="1.6" fill="currentColor" stroke="none"/><path d="M19.5 18.5v.5a3 3 0 0 1-3 3H13"/><circle cx="12" cy="22" r="1.3" fill="currentColor" stroke="none"/><path d="M9.2 10.8h5.6M9.2 13.4h3.6" stroke-width="1.6"/></svg>';
    btn.innerHTML = ICON + '<span class="dot" aria-hidden="true"></span>';
    btn.appendChild(el('span', 'lbl', T.open));
    // Show the label once, briefly, so visitors know what the round button is.
    setTimeout(() => { btn.classList.add('hint'); setTimeout(() => btn.classList.remove('hint'), 4000); }, 2500);
    btn.setAttribute('aria-label', T.open);
    const box = el('section'); box.id = 'sn-chat'; box.setAttribute('aria-label', T.title); box.setAttribute('role', 'dialog');
    const head = el('header');
    const av = el('span', 'av'); av.innerHTML = ICON;
    const info = el('div'); info.append(el('b', null, T.title), el('small', null, T.ai));
    const reset = el('button', null, T.reset); reset.type = 'button';
    const x = el('button', 'x', '×'); x.type = 'button'; x.setAttribute('aria-label', T.close);
    head.append(av, info, reset, x);
    const log = el('div', 'log'); log.setAttribute('aria-live', 'polite');
    const form = el('form');
    const ta = el('textarea'); ta.placeholder = T.ph; ta.maxLength = 1500; ta.rows = 1; ta.setAttribute('aria-label', T.ph);
    const send = el('button', null, T.send); send.type = 'submit';
    form.append(ta, send);
    const note = el('p', 'note', T.note);
    const pl = el('a', null, T.privacy); pl.href = '/datenschutz'; note.appendChild(pl);
    box.append(head, log, form, note);
    document.body.append(btn, box);

    const add = (role, text, cls) => { const m = el('div', 'm ' + (role === 'user' ? 'u' : 'a') + (cls ? ' ' + cls : '')); rich(m, text); log.appendChild(m); log.scrollTop = log.scrollHeight; return m; };
    const render = () => { log.replaceChildren(); add('assistant', T.hello); for (const h of history) add(h.role, h.content); };
    const open = () => { if (matchMedia('(max-width:600px)').matches) document.documentElement.style.overflow = 'hidden'; box.classList.add('open'); btn.style.display = 'none'; btn.classList.remove('hint'); render(); setTimeout(() => ta.focus(), 50); };
    const close = () => { document.documentElement.style.overflow = ''; box.classList.remove('open'); btn.style.display = ''; };
    btn.addEventListener('click', open);
    x.addEventListener('click', close);
    reset.addEventListener('click', () => { history = []; save(history); render(); ta.focus(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && box.classList.contains('open')) close(); });
    ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
    ta.addEventListener('input', () => { ta.style.height = '42px'; ta.style.height = Math.min(ta.scrollHeight, 110) + 'px'; });
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const q = ta.value.trim();
      if (!q || send.disabled) return;
      ta.value = ''; ta.style.height = '42px';
      history.push({ role: 'user', content: q }); save(history);
      add('user', q);
      const w = add('assistant', T.wait, 'w');
      send.disabled = true;
      try {
        const r = await fetch(api + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ messages: history.slice(-16), page: location.pathname }) });
        const d = await r.json().catch(() => ({}));
        w.remove();
        if (r.ok && d.reply) { history.push({ role: 'assistant', content: d.reply }); save(history); add('assistant', d.reply); }
        else { add('assistant', (d && d.error && r.status === 429) ? d.error : T.err); history.pop(); save(history); }
      } catch (err) { w.remove(); add('assistant', T.err); history.pop(); save(history); }
      send.disabled = false; ta.focus();
    });
  }

  async function start() {
    if (!window.SOFORTNETZ_API) {
      const s = document.createElement('script'); s.src = '/api-config.js?v=20261017';
      await new Promise((ok) => { s.onload = s.onerror = ok; document.head.appendChild(s); });
    }
    const api = window.SOFORTNETZ_API;
    if (!api || !/^https:\/\//.test(api)) return;
    try {
      const r = await fetch(api + '/api/chat', { cache: 'no-store' });
      if (!r.ok || !(await r.json()).enabled) return;
    } catch (e) { return; }
    build(api);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(start, 400));
  else setTimeout(start, 400);
})();
