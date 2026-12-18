// Shared helpers: copy buttons, "open in" links, filters.
(function(){
  function copy(text, btn){
    var done=function(){var t=btn.textContent;btn.textContent='Copied';setTimeout(function(){btn.textContent=t},1500)};
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(done,function(){fallback(text);done()})}else{fallback(text);done()}
  }
  function fallback(text){var a=document.createElement('textarea');a.value=text;document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(e){}document.body.removeChild(a)}
  window.copyText=copy;
  var targets={chatgpt:'https://chatgpt.com/?q=',claude:'https://claude.ai/new?q=',perplexity:'https://www.perplexity.ai/search?q='};
  document.querySelectorAll('.card.prompt').forEach(function(card){
    var text=card.querySelector('.ptext').textContent;
    var c=card.querySelector('.copy'); if(c) c.addEventListener('click',function(){copy(text,c)});
    card.querySelectorAll('a.open').forEach(function(a){a.href=targets[a.dataset.to]+encodeURIComponent(text);a.target='_blank';a.rel='noopener'});
  });
  document.querySelectorAll('.copyfile').forEach(function(b){
    b.addEventListener('click',function(){fetch(b.dataset.file).then(function(r){return r.text()}).then(function(t){copy(t,b)})});
  });
  var f=document.getElementById('filter');
  if(f){f.addEventListener('input',function(){var q=f.value.trim().toLowerCase();
    document.querySelectorAll('[data-text]').forEach(function(el){el.classList.toggle('hidden',q&&el.dataset.text.indexOf(q)<0)});
    document.querySelectorAll('main section[id]').forEach(function(s){var any=s.querySelector('[data-text]:not(.hidden)');s.classList.toggle('hidden',!!q&&!any&&!!s.querySelector('[data-text]'))});
  })}
})();
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function renderRecords(recs){
  if(!recs||!recs.length) return '<p class="bad">No records found. Try fewer terms or remove a filter.</p>';
  return recs.map(function(r){
    var ab=r.abstract?'<details><summary>Abstract</summary><p>'+esc(r.abstract)+'</p></details>':'<p class="meta">No abstract in PubMed.</p>';
    var key=r.doi||r.title||'';
    var look='<div class="meta look">Look it up: <a href="https://www.semanticscholar.org/search?q='+encodeURIComponent(r.title||'')+'" target="_blank" rel="noopener">Semantic Scholar</a> · <a href="https://scite.ai/search?q='+encodeURIComponent(key)+'" target="_blank" rel="noopener">scite</a> · <a href="https://app.litmaps.com/" target="_blank" rel="noopener" title="Paste the DOI as a seed">Litmaps</a>'+(r.doi?' · DOI '+esc(r.doi):'')+'</div>';
    return '<div class="rec"><h4><a href="https://pubmed.ncbi.nlm.nih.gov/'+esc(r.pmid)+'/" target="_blank" rel="noopener">'+esc(r.title)+'</a></h4><div class="meta">PMID '+esc(r.pmid)+' · '+esc(r.journal)+' · '+esc(r.year)+(r.types&&r.types.length?' · '+esc(r.types.join(', ')):'')+'</div>'+look+ab+'</div>';
  }).join('');
}
// Read a server reply as JSON, and turn empty or non-JSON replies into a plain message.
function readJSON(r){
  return r.text().then(function(t){
    var d=null; try{d=t?JSON.parse(t):null}catch(e){}
    if(d) return d;
    if(r.status===404||r.status===405||/^\s*</.test(t||''))
      throw new Error('The AI service on this site is not running yet: the server part was not deployed. Ask the site owner to check the Cloudflare setup.');
    throw new Error('The AI service sent an empty reply (code '+r.status+'). Please try again in a minute.');
  });
}

// Search log: one CSV row per search actually run, for the methods section.
window.searchLog=[];
function logSearch(term,total,recs,note){
  var d=new Date();
  window.searchLog.push({date:d.toISOString().slice(0,10),time:d.toTimeString().slice(0,5),term:term,total:total,shown:(recs||[]).length,pmids:(recs||[]).map(function(r){return r.pmid}).join(' '),note:note||''});
}
function downloadSearchLog(){
  if(!window.searchLog.length){alert('Run a search first.');return}
  var q=function(v){v=String(v==null?'':v);return '"'+v.replace(/"/g,'""')+'"'};
  var rows=[['database','date_searched','time','interface','exact_search_string','filters','number_of_results','records_shown','pmids_shown','notes']];
  window.searchLog.forEach(function(e){rows.push(['PubMed',e.date,e.time,'E-utilities via '+location.host,e.term,'none',e.total,e.shown,e.pmids,e.note])});
  var csv=rows.map(function(r){return r.map(q).join(',')}).join('\r\n');
  var a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv'}));
  a.download='search_log_'+window.searchLog[0].date+'.csv';document.body.appendChild(a);a.click();a.remove();
}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('#agent-log,#pubmed-log');if(b){e.preventDefault();downloadSearchLog()}});
