'use strict';
/* Google tag (Analytics), ID GT-WB5Q4FPF. The same block is in app.js, order.js and the */
/* main.js of en/, tr/, sr/ and mk/, so every page loads it once. */
(function(){if(window.__snGoogleTag)return;window.__snGoogleTag=true;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtm.js?id=GT-WB5Q4FPF';document.head.appendChild(s);window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments);};window.gtag('js',new Date());})();
const $=s=>document.querySelector(s);const euro=n=>new Intl.NumberFormat('de-DE',{style:'currency',currency:'EUR'}).format(n);const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));const flag=code=>/^[A-Z]{2}$/.test(code)?String.fromCodePoint(...[...code].map(c=>127397+c.charCodeAt(0))):'◎';
const visiblePlan=p=>p.purchasable===true||(p.purchasable==null&&!p.daily&&p.eur!=null);let allPlans;async function loadPlans(country){if(window.SOFORTNETZ_API){const c=country||document.querySelector('#country')?.value||'DE';const r=await fetch(window.SOFORTNETZ_API+'/api/catalog?country='+encodeURIComponent(c));const result=await r.json();if(!r.ok)throw Error(result.error||'Tarife nicht erreichbar');return result.plans.filter(visiblePlan);}if(allPlans)return allPlans;const r=await fetch('/plans.json');if(!r.ok)throw Error('Tarife nicht erreichbar');allPlans=(await r.json()).filter(visiblePlan);return allPlans;}
const menu=$('#menu');menu?.addEventListener('click',()=>{const open=$('header nav').classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Menü schließen':'Menü öffnen');menu.textContent=open?'×':'☰';});
const dialog=$('#purchase');dialog.querySelector('.close').addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
function renderCard(p){return `<article class="plan"><div class="plan-head"><span>${flag(p.code)} ${esc(p.country)}</span><span class="pill">eSIM</span></div><h3>${p.unlimited?'Unbegrenzt':p.data<1?Math.round(p.data*1024)+' MB':p.data+' <span>GB</span>'}${p.daily?'<small>pro Tag</small>':''}</h3><p class="duration">${p.daily?'Tagestarif':p.days?p.days+' Tage Laufzeit':esc(p.name)}</p><hr><ul><li>Digitales Datenpaket</li><li>${p.fup?(typeof p.fup==='string'?'FUP: '+esc(p.fup):'FUP: 1 Mbit/s laut Tarif'):'Ohne monatliches Abo'}</li><li>QR-Code per E-Mail</li></ul><div class="price">${p.eur==null?'Preis folgt':euro(p.eur)} <small>${p.daily?'/ Tag':'einmalig'}</small></div><button class="button outline" data-buy="${esc(p.slug)}" ${p.purchasable===false?'disabled':''}>${p.purchasable===false?'Noch nicht buchbar':'Paket ansehen'} <span>↗</span></button></article>`;}
const results=$('#results');if(results){let limit=12;const params=new URLSearchParams(location.search);const defaultCountry=results.dataset.country||params.get('land')||(window.SOFORTNETZ_API?'DE':'');const countrySelect=$('#country');for(const code of ['CB-24','CNHK-2','SGMY-2','SGMYVNTHID-5'])countrySelect.querySelector(`option[value="${code}"]`)?.remove();$('#type').querySelector('option[value="daily"]')?.remove();countrySelect.value=defaultCountry;const search=$('#search');if(search)search.value=params.get('suche')||'';let dataset=[];
function render(){const country=$('#country').value,type=$('#type').value,volume=$('#volume').value,duration=$('#duration').value,sort=$('#sort').value,q=(search?.value||'').trim().toLocaleLowerCase('de');let filtered=dataset.filter(p=>(!country||p.code===country)&&(!q||(p.country+' '+p.name+' '+p.slug).toLocaleLowerCase('de').includes(q))&&(type==='all'||(type==='daily'?p.daily:!p.daily))&&(volume==='all'||(volume==='small'?p.data<=3:volume==='medium'?p.data>=5&&p.data<=10:p.data>=20))&&(duration==='all'||(!p.daily&&(duration==='7'?p.days<=7:duration==='30'?p.days>7&&p.days<=30:p.days>30))));filtered.sort((a,b)=>sort==='data'?b.data-a.data||a.eur-b.eur:a.eur-b.eur||a.country.localeCompare(b.country,'de'));results.innerHTML=filtered.length?filtered.slice(0,limit).map(renderCard).join(''):'<div class="empty"><h3>Kein passendes Paket gefunden.</h3><p>Ändere die Suche oder setze die Filter zurück.</p></div>';$('#result-count').textContent=filtered.length+' Pakete · '+Math.min(limit,filtered.length)+' angezeigt';$('#more').hidden=limit>=filtered.length;}
async function reload(){results.innerHTML='<p class=\"loading\">Tarife werden geladen …</p>';try{dataset=await loadPlans();document.querySelector('#load-error').hidden=true;render();}catch{dataset=[];results.innerHTML='';document.querySelector('#load-error').hidden=false;document.querySelector('#more').hidden=true;}}
for(const el of document.querySelectorAll('.filters select'))el.addEventListener('change',()=>{limit=12;if(el.id==='country'&&window.SOFORTNETZ_API){if(!el.value)el.value='DE';reload();}else render()});search?.addEventListener('input',()=>{limit=12;render()});$('#more').addEventListener('click',()=>{limit+=12;render()});$('#reset').addEventListener('click',()=>{$('#country').value=results.dataset.country||'';$('#type').value='all';$('#volume').value='all';$('#duration').value='all';$('#sort').value='price';if(search)search.value='';limit=12;if(window.SOFORTNETZ_API){if(!document.querySelector('#country').value)document.querySelector('#country').value='DE';reload();}else render()});results.innerHTML='<p class="loading">Tarife werden geladen …</p>';loadPlans().then(data=>{dataset=data;render()}).catch(()=>{results.innerHTML='';$('#load-error').hidden=false;$('#more').hidden=true;});}

// Promotional prices use the same live catalogue as checkout.
(async function refreshPromotionalPrices(){
  if (!window.SOFORTNETZ_API) return;
  const money = n => new Intl.NumberFormat('de-DE',{style:'currency',currency:'EUR'}).format(n);
  const requests = new Map();
  const plans = country => {
    if (!requests.has(country)) requests.set(country,fetch(window.SOFORTNETZ_API+'/api/catalog?country='+encodeURIComponent(country)).then(async r=>{if(!r.ok)throw Error('catalog');return (await r.json()).plans;}));
    return requests.get(country);
  };
  const tasks=[];
  document.querySelectorAll('.plan [data-buy]').forEach(button=>{
    if(button.closest('#results'))return;
    const price=button.closest('.plan').querySelector('.price');
    button.disabled=true;
    tasks.push(plans(button.dataset.buy.split('_')[0]).then(list=>{
      const p=list.find(x=>x.slug===button.dataset.buy);
      if(!p || !p.purchasable || !Number.isFinite(p.eur))throw Error('unavailable');
      price.replaceChildren(document.createTextNode(money(p.eur)+' '));
      const small=document.createElement('small');small.textContent='einmalig';price.append(small);button.disabled=false;
    }).catch(()=>{price.textContent='Preis derzeit nicht verfügbar';}));
  });
  const regions={'europa':'EU-42','tuerkei':'TR','usa':'US','schweiz':'CH','bosnien-herzegowina':'BA','spanien':'ES'};
  document.querySelectorAll('.destination').forEach(card=>{
    const country=regions[card.getAttribute('href').split('/').filter(Boolean).pop()];
    if(!country)return;
    const price=card.querySelector('.dest-price');
    tasks.push(plans(country).then(list=>{
      const p=list.filter(x=>!x.daily&&x.data===1&&x.days===7&&x.purchasable&&Number.isFinite(x.eur)).sort((a,b)=>a.eur-b.eur)[0];
      price.textContent=p?money(p.eur)+' ↗':'Tarife ansehen ↗';
    }).catch(()=>{price.textContent='Tarife ansehen ↗';}));
  });
  const hero=document.querySelector('.sim-bottom b');
  if(hero)tasks.push(plans('DE').then(list=>{const p=list.find(x=>x.slug==='DE_20_30');hero.textContent=p&&p.purchasable?money(p.eur):'Tarife ansehen';}).catch(()=>{hero.textContent='Tarife ansehen';}));
  await Promise.allSettled(tasks);
})();

// Daily confirmed competitor prices. Own offer remains on the eSIM API.
(async function refreshComparison(){
 const section=document.querySelector('#preisvergleich');if(!section)return;
 const footer=section.querySelector('.comparison-footnote');
 const date=value=>new Intl.DateTimeFormat('de-DE',{timeZone:'Europe/Berlin',dateStyle:'short',timeStyle:'short'}).format(new Date(value));
 const money=n=>new Intl.NumberFormat('de-DE',{style:'currency',currency:'EUR'}).format(n);
 try{
  const response=await fetch('https://sofortnetz-price-monitor.interartmarketing.workers.dev/api/comparison',{signal:AbortSignal.timeout(12000)});
  if(!response.ok)throw Error('comparison_unavailable');const data=await response.json();
  if(!Array.isArray(data.providers)||data.providers.length!==5)throw Error('comparison_incomplete');
  for(const p of data.providers){
   const card=[...section.querySelectorAll('.comparison-card:not(.our-offer)')].find(c=>c.querySelector('h3').textContent.trim().toLowerCase()===p.id);
   if(!card||!Number.isFinite(p.eur)||p.eur<=0||!Number.isFinite(Date.parse(p.confirmed_at)))continue;
   card.querySelector('.price').textContent=(p.currency==='EUR'?'':'≈ ')+money(p.eur);
   const lines=[p.currency==='EUR'?'Direkter EUR-Preis.':`${p.amount.toLocaleString('de-DE',{minimumFractionDigits:2})} ${p.currency} · in EUR umgerechnet.`, 'Preisstand: '+date(p.confirmed_at)+' (Berlin).'];
   if(p.currency!=='EUR'&&p.fx_at)lines.push('Kursstand: '+date(p.fx_at)+'.');
   if(p.error)lines.push('Letzte Prüfung nicht erfolgreich; letzter bestätigter Preis.');
   else if(Date.now()-Date.parse(p.confirmed_at)>172800000)lines.push('Älterer Preisstand; bitte beim Anbieter prüfen.');
   card.querySelector('.compare-note').textContent=lines.join(' ');
  }
  let text='Automatische Prüfung täglich um 07:00 Uhr, Europe/Berlin (Sommer- und Winterzeit). Jede Karte zeigt den letzten erfolgreich bestätigten Preisstand. Bei fehlgeschlagener Prüfung bleibt dieser erhalten. SofortNetz wird aus dem API-Tarifkatalog geladen.';
  if(data.fx&&Number.isFinite(data.fx.usd_eur)&&Number.isFinite(Date.parse(data.fx.source_at)))text+=` Aktueller Referenzkurs: 1 USD = ${data.fx.usd_eur.toLocaleString('de-DE',{maximumFractionDigits:6})} EUR. Kursstand: ${date(data.fx.source_at)} (Berlin).`;
  text+=' ≈ kennzeichnet umgerechnete Preise, die vom EUR-Shoppreis abweichen können. Netzabdeckung, Zusatzleistungen, Aktionen und endgültige Zahlbeträge können sich unterscheiden. Keine Aussage zum gesamten Markt.';
  footer.textContent=text;
 }catch{
  footer.textContent+=' Der aktuelle Datenabruf ist vorübergehend nicht verfügbar; angezeigt wird der zuletzt gespeicherte Stand.';
 }
})();
