// Rich listing pages. Content lives in src/data/enrich.json, keyed by listing slug; only filled-in parts are shown.
const GROUP = { restaurants: "food", "things-to-do": "visit", parks: "visit", arts: "visit", nearby: "visit", kids: "visit", shopping: "shop", home: "hire", services: "hire", realestate: "hire", pets: "care", health: "care", beauty: "care", fitness: "care", schools: "care" };
const ORDERS = {
  food: [["glance", "st", "week", "fit", "know", "alt", "check"], ["st", "week", "glance", "check", "alt", "fit", "know"], ["week", "st", "know", "fit", "glance", "check", "alt"]],
  visit: [["glance", "st", "check", "know", "week", "fit", "alt"], ["st", "know", "glance", "week", "alt", "check", "fit"], ["fit", "st", "glance", "know", "check", "alt", "week"]],
  shop: [["st", "glance", "week", "alt", "check", "fit", "know"], ["glance", "fit", "st", "know", "week", "alt", "check"]],
  hire: [["glance", "st", "check", "fit", "alt", "know", "week"], ["st", "fit", "glance", "know", "check", "week", "alt"]],
  care: [["st", "glance", "check", "week", "fit", "know", "alt"], ["glance", "fit", "st", "week", "check", "alt", "know"]]
};
const HEADS = {
  glance: { food: ["The short version", "At the table", "Quick facts"], visit: ["The quick facts", "Plan around this", "The basics"], shop: ["The quick facts", "Before you drive over"], hire: ["The quick facts", "Who you're dealing with"], care: ["The quick facts", "The basics"] },
  st: { food: ["What stands out to me", "Why it's interesting", "The good stuff"], visit: ["What makes it worth the trip", "What stands out to me", "The parts I'd point out"], shop: ["What sets it apart", "What caught my eye"], hire: ["What stands out to me", "What they're known for"], care: ["What stands out to me", "What's different here"] },
  know: { food: ["Know before you go", "A few practical things", "Parking, tables and timing"], visit: ["Know before you go", "The practical stuff", "Parking, crowds and timing"], shop: ["Know before you go", "A few practical things"], hire: ["Know before you call", "Before you hire anyone"], care: ["Know before you book", "Before your first visit"] },
  check: { food: ["Before you head over", "Your pre-dinner checklist", "Quick checklist"], visit: ["Pack and plan checklist", "Before you leave the house", "Your visit checklist"], shop: ["Before you head over", "Quick checklist"], hire: ["Ask these before you say yes", "Your hiring checklist"], care: ["Ask these when you call", "Your first-visit checklist"] },
  fit: { food: ["Is it your kind of place?", "Who it suits", "Go here if, skip it if"], visit: ["Who it suits", "Is it right for your day?", "Go if, skip if"], shop: ["Who it suits", "Worth your trip?"], hire: ["Good match or not?", "When I'd call them"], care: ["Good match or not?", "Who it suits"] },
  alt: { food: ["How it compares nearby", "If you can't get a table", "Other spots I'd weigh"], visit: ["How it compares nearby", "Pair it with, or swap it for", "Other places to look at"], shop: ["How it compares nearby", "Other stores to look at"], hire: ["Others worth a quote", "How it compares locally"], care: ["Others worth a call", "How it compares nearby"] },
  week: { food: ["When it's open", "The week at a glance", "Hours"], visit: ["When it's open", "Opening hours", "The week at a glance"], shop: ["When it's open", "Store hours"], hire: ["When you can reach them", "Office hours"], care: ["When it's open", "Hours"] }
};
const hash = (s) => { let x = 7; for (const c of s) x = (x * 31 + c.charCodeAt(0)) >>> 0; return x; };
const WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

// [[name](slug)] links inside text go to another listing; everything else is escaped.
export function enrichArticle(p, E, h) {
  const { esc, places, weekHours, toMin, DAY_FULL, siteName, posts, areaHTML, tz } = h;
  const g = GROUP[p.cat] || "hire", n = hash(p.slug);
  const by = (sl) => places.find(x => x.slug === sl);
  const txt = (s) => esc(s).replace(/\[([^\]]+)\]\(([a-z0-9-]+)\)/g, (m, a, b) => by(b) ? `<a href="/places/${b}/">${a}</a>` : a);
  const H = (k, i) => esc((E.heads && E.heads[k]) || HEADS[k][g][(n >>> i) % HEADS[k][g].length]);
  const sec = (k, i, inner, cls = "") => `<section class="pl-section en-sec ens-${k}${cls}" data-rv><h2>${H(k, i)}</h2>${inner}</section>`;
  const S = {};
  if (E.glance) S.glance = sec("glance", 1, `<div class="table-wrap"><table class="en-facts"><tbody>${E.glance.map(([a, b]) => `<tr><th scope="row">${esc(a)}</th><td>${txt(b)}</td></tr>`).join("")}</tbody></table></div>`);
  if (E.st) S.st = `<section class="pl-section en-sec en-st" data-rv><h2>${H("st", 2)}</h2>${E.st.map(([a, b]) => `<div class="en-pt"><h3>${esc(a)}</h3><p>${txt(b)}</p></div>`).join("")}</section>`;
  if (E.for || E.skip) S.fit = sec("fit", 3, `<div class="en-fit">${E.for ? `<div class="en-yes"><h3>${esc(E.forH || "Good fit")}</h3><ul>${E.for.map(t => `<li>${txt(t)}</li>`).join("")}</ul></div>` : ""}${E.skip ? `<div class="en-no"><h3>${esc(E.skipH || "Look elsewhere")}</h3><ul>${E.skip.map(t => `<li>${txt(t)}</li>`).join("")}</ul></div>` : ""}</div>`);
  if (E.know) S.know = sec("know", 4, `<dl class="en-know">${E.know.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${txt(b)}</dd></div>`).join("")}</dl>`);
  if (E.check) S.check = sec("check", 5, `<div class="en-check" data-key="${p.slug}"><p class="en-prog" aria-live="polite"><span class="en-track"><i></i></span><b>0 of ${E.check.length}</b></p>${E.check.map((t, i) => `<label><input type="checkbox" data-i="${i}"><span>${txt(t)}</span></label>`).join("")}</div>`);
  const alts = (E.alt || []).map(([sl, why]) => [by(sl), why]).filter(a => a[0]);
  if (alts.length) S.alt = sec("alt", 6, `<div class="table-wrap"><table class="compare-table en-alt"><thead><tr><th>Place</th><th>What it is</th><th>How I'd choose</th></tr></thead><tbody><tr class="is-current"><td><strong>${esc(p.name)}</strong></td><td>${esc(p.cuisine || p.type)}</td><td>${txt(E.pick || "This page")}</td></tr>${alts.map(([x, why]) => `<tr><td><a href="/places/${x.slug}/">${esc(x.name)}</a></td><td>${esc(x.cuisine || x.type)}</td><td>${txt(why)}</td></tr>`).join("")}</tbody></table></div>`);
  const rows = weekHours(p.hours);
  if (rows) {
    const spans = rows.map(([d, v]) => [d, v, !v || v === "closed" ? [] : v.split(",").map(r => { const [a, b] = r.split("-").map(x => toMin(x && x.trim().replace(/^midnight$/i, "12am").replace(/^noon$/i, "12pm"))); return a == null || b == null ? null : [a, b <= a ? b + 1440 : b]; }).filter(Boolean)]);
    const all = spans.flatMap(s => s[2]);
    if (all.length) {
      const lo = Math.floor((Math.min(...all.map(s => s[0])) - 30) / 60) * 60, hi = Math.ceil((Math.max(...all.map(s => s[1])) + 30) / 60) * 60, w = hi - lo;
      S.week = sec("week", 7, `<div class="en-week" data-tz="${tz}" data-h='${JSON.stringify(spans.map(s => s[2]))}'><p class="en-now" hidden></p>${spans.map(([d, v, sp]) => `<div class="en-day" data-d="${WD.indexOf(d)}"><span class="en-d">${DAY_FULL[d]}</span><span class="en-bar" aria-hidden="true">${sp.map(([a, b]) => `<i style="left:${((a - lo) / w * 100).toFixed(1)}%;width:${((b - a) / w * 100).toFixed(1)}%"></i>`).join("")}</span><span class="en-h">${v ? (v === "closed" ? "Closed" : esc(v)) : "Not listed"}</span></div>`).join("")}</div>${E.hoursNote ? `<p>${txt(E.hoursNote)}</p>` : `<p class="hint">Holiday hours can differ${p.phone ? `, so call ${esc(p.phone)} if you're going around one` : ""}.</p>`}`);
    }
  }
  const order = ORDERS[g][n % ORDERS[g].length];
  return `<section class="pl-section en-ben" data-rv><p class="en-by">Ben's take</p><h2>${esc(E.h)}</h2>${E.ben.map((t, i) => `<p${i ? "" : ' class="pl-lede"'}>${txt(t)}</p>`).join("")}<p class="en-sign"><strong>Ben Siegel</strong>, ${esc(siteName)}<span>${p.premium ? "Featured placement is paid. The opinion is still mine." : "My own opinion, put together from public information. Nobody pays for it."}</span></p></section>
    ${p.status ? `<p class="pl-lede"><strong>Status:</strong> ${esc(p.status)}</p>` : ""}
    ${order.map(k => S[k] || "").join("\n    ")}
    ${areaHTML || (posts && posts.length) ? `<section class="pl-section en-sec" data-rv><h2>Keep exploring</h2>${areaHTML || ""}${posts && posts.length ? `<ul class="tips">${posts.slice(0, 5).map(x => `<li><a href="/blog/${x.slug}/">${esc(x.h1)}</a></li>`).join("")}</ul>` : ""}</section>` : ""}
    ${E.faq && E.faq.length ? `<section class="pl-section en-sec" data-rv><h2>Questions people ask</h2><div class="faq" style="margin-top:0">${E.faq.map(([q, a]) => `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join("")}</div></section>` : ""}
    <script>${ENRICH_JS}</script>`;
}
const ENRICH_JS = `(function(){var D=document,rm=matchMedia("(prefers-reduced-motion: reduce)").matches,s=D.querySelectorAll("[data-rv]");if(!rm&&"IntersectionObserver" in window){D.documentElement.classList.add("en-js");var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");o.unobserve(e.target)}})},{rootMargin:"0px 0px -6% 0px"});s.forEach(function(x){o.observe(x)})}
var c=D.querySelector(".en-check");if(c){var k="chk-"+c.dataset.key,b=[].slice.call(c.querySelectorAll("input")),v=[];try{v=JSON.parse(localStorage.getItem(k)||"[]")}catch(e){}var u=function(){var d=b.filter(function(x){return x.checked}).length;c.querySelector(".en-track i").style.width=d/b.length*100+"%";c.querySelector(".en-prog b").textContent=d===b.length?"All set":d+" of "+b.length};b.forEach(function(x,i){x.checked=v.indexOf(i)>-1;x.addEventListener("change",function(){u();try{localStorage.setItem(k,JSON.stringify(b.map(function(y,j){return y.checked?j:-1}).filter(function(j){return j>-1})))}catch(e){}})});u()}
var w=D.querySelector(".en-week");if(w){try{var H=JSON.parse(w.dataset.h),t=new Date(new Date().toLocaleString("en-US",{timeZone:w.dataset.tz})),d=(t.getDay()+6)%7,m=t.getHours()*60+t.getMinutes(),f=function(x){x%=1440;var h=Math.floor(x/60),q=x%60;return(h%12||12)+(q?":"+("0"+q).slice(-2):"")+(h<12?"am":"pm")},n=w.querySelector(".en-now"),r="";(H[(d+6)%7]||[]).forEach(function(a){if(a[1]>1440&&m<a[1]-1440)r="Open now until "+f(a[1])});H[d].forEach(function(a){if(m>=a[0]&&m<a[1])r="Open now until "+f(a[1])});var op=!!r;if(!r){var nx=H[d].filter(function(a){return a[0]>m})[0];r=nx?"Closed right now, opens at "+f(nx[0])+" today":"Closed right now"}n.textContent=r;n.className="en-now "+(op?"on":"off");n.hidden=false;var y=w.querySelector('[data-d="'+d+'"]');if(y)y.classList.add("is-today")}catch(e){}}})();`;
export const ENRICH_CSS = `
/* Rich listing pages */
.en-by{font-size:13px!important;font-weight:700;color:var(--green-700);margin:0 0 4px!important}
.en-ben h2{font-size:32px;line-height:1.15;text-wrap:balance}
.en-ben .pl-lede{font-size:19px;line-height:1.6}
.pl-section p.en-sign{font-size:14.5px;color:var(--muted);border-top:1px solid var(--line);padding-top:12px;margin-top:20px;line-height:1.5}
.en-sign strong{color:var(--ink,inherit)}.en-sign span{display:block}
.en-sec h3{font-size:18px;margin:0 0 4px}
.en-pt{padding:0 0 0 18px;border-left:3px solid var(--line);margin:0 0 18px;transition:border-color .4s .25s}.en-pt:last-child{margin-bottom:0}.en-pt p{margin:0}
.in .en-pt{border-color:var(--green-700)}
.en-facts{border-collapse:collapse;width:100%;font-size:16px}.en-facts th,.en-facts td{padding:11px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;line-height:1.5}.en-facts th{width:32%;font-weight:600;color:var(--muted);font-size:14.5px}.en-facts tr:last-child>*{border-bottom:0}
.en-fit{display:grid;grid-template-columns:1fr 1fr;gap:14px}.en-fit>div{border:1px solid var(--line);border-radius:12px;padding:18px 20px;background:#fff}.en-fit .en-yes{border-top:4px solid var(--green-700)}.en-fit .en-no{border-top:4px solid var(--muted)}.en-fit ul{margin:8px 0 0;padding:0 0 0 18px}.en-fit li{margin:0 0 7px;font-size:16px;line-height:1.5}
.en-know{margin:0}.en-know>div{display:grid;grid-template-columns:130px 1fr;gap:16px;padding:12px 0;border-bottom:1px solid var(--line)}.en-know>div:last-child{border:0}.en-know dt{font-weight:700;font-size:15.5px}.en-know dd{margin:0;font-size:16.5px;line-height:1.6}
.en-check{border:1px solid var(--line);border-radius:12px;background:#fff;padding:16px 18px 8px}.en-check label{display:flex;gap:12px;align-items:flex-start;padding:11px 0;border-top:1px solid var(--line);cursor:pointer;font-size:16.5px;line-height:1.45}.en-check input{appearance:none;-webkit-appearance:none;flex:none;width:24px;height:24px;margin:0;border:2px solid var(--green-700);border-radius:6px;display:grid;place-items:center;transition:background .15s,transform .15s;cursor:pointer}.en-check input::after{content:"";width:12px;height:6px;border-left:3px solid #fff;border-bottom:3px solid #fff;transform:rotate(-45deg) scale(0);margin-top:-3px;transition:transform .18s}.en-check input:checked{background:var(--green-700);transform:scale(1.06)}.en-check input:checked::after{transform:rotate(-45deg) scale(1)}.en-check input:checked+span{color:var(--muted);text-decoration:line-through}.en-check input:focus-visible{outline:3px solid var(--green-700);outline-offset:3px}
.pl-section .en-prog{display:flex;align-items:center;gap:12px;font-size:14px;margin:0 0 12px}.en-track{flex:1;height:6px;border-radius:6px;background:var(--line);overflow:hidden}.en-track i{display:block;height:100%;width:0;background:var(--green-700);transition:width .3s}
.en-week{margin:0 0 12px}.en-day{display:grid;grid-template-columns:96px 1fr 168px;gap:14px;align-items:center;padding:7px 8px;border-radius:8px;font-size:15px}.en-day.is-today{background:var(--green-100);font-weight:700;color:var(--green-900)}.en-bar{position:relative;height:10px;border-radius:10px;background:var(--line);overflow:hidden}.en-bar i{position:absolute;top:0;bottom:0;border-radius:10px;background:var(--green-700);transform-origin:left;transition:transform .7s cubic-bezier(.2,.7,.2,1)}.en-h{text-align:right;font-variant-numeric:tabular-nums}
.pl-section .en-now{display:inline-block;font-size:14.5px;font-weight:700;border-radius:8px;padding:6px 12px;margin:0 0 10px}.en-now[hidden]{display:none!important}.en-now.on{background:var(--green-100);color:var(--green-900)}.en-now.off{background:var(--line)}
.compare-table.en-alt td:last-child{white-space:normal}.en-alt td{line-height:1.5}
.en-js [data-rv]{opacity:0;transform:translateY(14px);transition:opacity .5s,transform .5s}.en-js [data-rv].in{opacity:1;transform:none}.en-js [data-rv]:not(.in) .en-bar i{transform:scaleX(0)}
@media(max-width:640px){.en-ben h2{font-size:27px}.en-ben .pl-lede{font-size:18px}.en-fit{grid-template-columns:1fr}.en-know>div{grid-template-columns:1fr;gap:2px}.en-day{grid-template-columns:82px 1fr;gap:4px 10px}.en-h{grid-column:2;text-align:left;font-size:14px}.en-facts th{width:36%}.en-alt thead{display:none}.en-alt tr{display:block;padding:12px 10px;border-bottom:1px solid var(--line)}.compare-table.en-alt td{display:block;border:0;padding:1px 0}.en-alt td:nth-child(2){color:var(--muted);font-size:13.5px}}
@media(prefers-reduced-motion:reduce){.en-sec *,.en-ben *{transition:none!important}}
@media print{.en-js [data-rv]{opacity:1;transform:none}}
`;
