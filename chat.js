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
#sn-chat-btn{position:fixed;right:20px;bottom:20px;z-index:60;display:flex;align-items:center;gap:9px;border:0;border-radius:999px;padding:13px 18px;background:#38BDF8;color:#0A1020;font:600 14px 'DM Sans',Arial,sans-serif;box-shadow:0 10px 30px #0008;cursor:pointer}
#sn-chat-btn:hover{transform:translateY(-2px)}#sn-chat-btn svg{width:20px;height:20px}
#sn-chat{position:fixed;right:20px;bottom:20px;z-index:61;width:min(380px,calc(100vw - 24px));height:min(560px,calc(100vh - 40px));display:none;flex-direction:column;background:#0F172A;color:#F8FAFC;border:1px solid #2A3E5E;border-radius:16px;box-shadow:0 20px 60px #000a;overflow:hidden;font:14px/1.55 'DM Sans',Arial,sans-serif}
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
@media(max-width:600px){#sn-chat{right:12px;bottom:12px;height:calc(100vh - 24px)}#sn-chat-btn{right:14px;bottom:14px;padding:12px 15px}#sn-chat-btn span{display:none}}`;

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
    btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>';
    btn.appendChild(el('span', null, T.open));
    btn.setAttribute('aria-label', T.open);
    const box = el('section'); box.id = 'sn-chat'; box.setAttribute('aria-label', T.title); box.setAttribute('role', 'dialog');
    const head = el('header');
    const info = el('div'); info.append(el('b', null, T.title), el('small', null, T.ai));
    const reset = el('button', null, T.reset); reset.type = 'button';
    const x = el('button', 'x', '×'); x.type = 'button'; x.setAttribute('aria-label', T.close);
    head.append(info, reset, x);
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
    const open = () => { box.classList.add('open'); btn.style.display = 'none'; render(); setTimeout(() => ta.focus(), 50); };
    const close = () => { box.classList.remove('open'); btn.style.display = ''; };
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
