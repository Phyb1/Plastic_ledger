let chapters=[], currentSlug=null;
function renderMd(md){
  const esc=md.replace(/&/g,'&amp;').replace(/</g,'&lt;');
  return esc.split(/\n\s*\n/).map(block=>{
    let b=block.trim(); if(!b) return '';
    b=b.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>');
    if(/^#{1,3} /.test(b)) return `<h3>${b.replace(/^#{1,3} /,'')}</h3>`;
    if(b.startsWith('&gt;')) return `<blockquote>${b.replace(/^&gt; ?/gm,'')}</blockquote>`;
    if(b==='---') return '<hr>';
    return `<p>${b.replace(/\n/g,'<br>')}</p>`;
  }).join('');
}
async function loadChapters(){
  chapters=await (await fetch('api/chapters')).json();
  const unlocked=!!localStorage.getItem('pl_token');
  chapterBtns.innerHTML=chapters.map(c=>
    `<button onclick="loadChapter('${c.slug}')">${c.title}${c.free||unlocked?'':' 🔒'}</button>`).join('');
}
async function loadChapter(slug){
  const headers={}; const h=localStorage.getItem('pl_hash'), t=localStorage.getItem('pl_token');
  if(h&&t){headers['X-Payment-Hash']=h;headers['X-Unlock-Token']=t;}
  const res=await fetch(`api/chapters/${slug}`,{headers});
  if(res.status===402){ reader.innerHTML='<p>🔒 Locked. Generate the 340-sat invoice on the Hearth tab; this room opens automatically once paid.</p>'; return; }
  const d=await res.json(); currentSlug=slug;
  localStorage.setItem('pl_last_chapter',slug);
  reader.innerHTML=renderMd(d.markdown);
  const words=d.markdown.split(/\s+/).length;
  readMeta.textContent=`${d.title} · ${words} words · ~${Math.max(1,Math.round(words/200))} min read`;
  finishBtn.style.display=slug.startsWith('chapter-')&&slug!=='chapter-1-excerpt'?'block':'none';
  if(slug==='prologue') done('read-prologue');
  if(slug==='chapter-1-excerpt') done('read-excerpt');
  const saved=parseFloat(localStorage.getItem('pl_pos_'+slug)||'0');
  window.scrollTo({top:saved,behavior:'smooth'});
}
function finishChapter(){ if(currentSlug) done('finish-'+currentSlug); nextChapter(); }
function stepChapter(dir){ const i=chapters.findIndex(c=>c.slug===currentSlug);
  const n=chapters[i+dir]; if(n) loadChapter(n.slug); }
function prevChapter(){ stepChapter(-1); }
function nextChapter(){ stepChapter(1); }
function fontSize(dir){ const r=document.documentElement;
  const cur=parseFloat(getComputedStyle(r).getPropertyValue('--reader-size'))||1.08;
  r.style.setProperty('--reader-size',Math.min(1.5,Math.max(.9,cur+dir*.08))+'rem'); }
window.addEventListener('scroll',()=>{
  const max=document.body.scrollHeight-innerHeight;
  const pct=max>0?scrollY/max*100:0;
  const bar=document.getElementById('readBar'); if(bar) bar.style.width=pct+'%';
  if(currentSlug) localStorage.setItem('pl_pos_'+currentSlug,scrollY);
});
