const OBJECTIVES = [
  ['sim','Audit your terminal state in the Simulator'],
  ['chat','Ask Sera or Brask a question'],
  ['read-prologue','Read the Prologue'],
  ['read-excerpt','Read the Chapter 1 excerpt'],
  ['subscribe','Join the transmission list'],
  ['unlock','Unlock Chapters 1–3 (340 sats)'],
  ['finish-chapter-1','Finish Chapter 1'],
  ['finish-chapter-2','Finish Chapter 2'],
  ['finish-chapter-3','Finish Chapter 3'],
];
function done(id){ const s=JSON.parse(localStorage.getItem('pl_obj')||'[]');
  if(!s.includes(id)){s.push(id);localStorage.setItem('pl_obj',JSON.stringify(s));} renderObjectives(); }
function renderObjectives(){
  const s=JSON.parse(localStorage.getItem('pl_obj')||'[]');
  const el=document.getElementById('objectives'); if(!el) return;
  el.innerHTML=OBJECTIVES.map(([id,label])=>
    `<div class="objective ${s.includes(id)?'done':''}"><span>${s.includes(id)?'✓':'○'}</span><span>${label}</span></div>`).join('');
  document.getElementById('objBar').style.width=(s.length/OBJECTIVES.length*100)+'%';
  document.getElementById('objCount').textContent=`${s.length}/${OBJECTIVES.length} objectives complete`;
}
async function loadViews(){
  for(const name of ['hearth','simulator','terminal','reader']){
    const res=await fetch(`static/views/${name}.html?v=5`,{cache:'no-store'});
    document.getElementById('view-'+name).innerHTML=await res.text();
  }
  renderObjectives(); loadChapters();
  const last=localStorage.getItem('pl_last_chapter');
  if(last) document.getElementById('readMeta').textContent='Resume available: tap the chapter to continue where you left off.';
}
function showView(name){
  document.querySelectorAll('.view').forEach(v=>v.classList.toggle('active',v.id==='view-'+name));
  document.querySelectorAll('nav.tabs button').forEach(b=>b.classList.toggle('active',b.dataset.view===name));
  window.scrollTo({top:0});
}
function toggleHearth(){ document.body.classList.toggle('unscanned'); }
async function syncBlock(){
  try{ const r=await fetch('https://mempool.space/api/blocks/tip/height');
    if(r.ok) document.getElementById('blockBadge').textContent=`HALVING 48 // TIP #${await r.text()}`;
  }catch(_){ document.getElementById('blockBadge').textContent='HALVING 48 // LOCAL LEDGER'; }
}
async function runSim(){
  const payload={focused_hours:parseFloat(focusHrs.value),drift_hours:parseFloat(driftHrs.value),
    savings_sats:parseInt(sats.value,10),debt_credits:parseInt(debt.value,10),
    lock_days:parseInt(lockDays.value,10),ledger_trap_mode:trapMode.checked};
  const res=await fetch('api/simulate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const d=await res.json();
  simOut.textContent=`CIRCLE : ${d.state_circle} (${d.verdict_title})\nSCORE  : ${d.sovereignty_score}/100 | LADDER: ${d.growth_ladder_stage}\nSERA   : ${d.sera_diagnosis}\nRULE   : ${d.maxim}`;
  done('sim');
}
async function sendChat(){
  const res=await fetch('api/chat',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({mode:chatMode.value,message:chatMsg.value})});
  const d=await res.json();
  chatOut.textContent=`${d.speaker}:\n${d.reply}`; done('chat');
}
async function createInvoice(){
  const res=await fetch('api/invoice',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({reader_label:'Web Reader'})});
  const d=await res.json();
  invOut.textContent=`AMOUNT : ${d.amount_sats} sats (mock=${d.mock_mode})\nHASH   : ${d.payment_hash}\nINVOICE: ${d.payment_request}\nWaiting for payment...`;
  document.getElementById('qrBox').innerHTML=
    `<a href="lightning:${d.payment_request}"><img alt="Lightning invoice QR" style="max-width:260px;width:100%;background:#fff;border-radius:10px;padding:8px" src="api/qr?text=${encodeURIComponent(d.payment_request)}"></a>
     <p class="telemetry">Scan, or tap the QR on mobile to open your wallet.</p>
     <button onclick="navigator.clipboard.writeText('${d.payment_request}');this.textContent='Copied ✓'">Copy invoice</button>`;
  pollInvoice(d.payment_hash);
}
async function pollInvoice(hash){
  for(let i=0;i<100;i++){
    const d=await (await fetch(`api/invoice/${hash}/status`)).json();
    if(d.paid){ localStorage.setItem('pl_hash',hash); localStorage.setItem('pl_token',d.unlock_token);
      invOut.textContent+='\nPAID ✓ Chapters 1–3 unlocked.'; done('unlock');
      showView('reader'); loadChapter('chapter-1'); return; }
    await new Promise(r=>setTimeout(r,3000));
  }
  invOut.textContent+='\nStill unpaid. Generate a fresh invoice when ready.';
}
loadViews(); syncBlock();
async function subscribe(){
  const email=document.getElementById('subEmail').value.trim();
  const res=await fetch('api/subscribe',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({email})});
  const d=await res.json();
  document.getElementById('subOut').textContent=res.ok
    ? (d.already ? 'Already on the list. The ledger remembers.' : '✓ Subscribed. Welcome to the valley.')
    : 'That email looks invalid, check it and retry.';
  if(res.ok) done('subscribe');
}
