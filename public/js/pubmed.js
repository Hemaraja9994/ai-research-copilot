(function(){
  var q=document.getElementById('pq'),n=document.getElementById('pn'),b=document.getElementById('prun'),out=document.getElementById('pout'),open=document.getElementById('popen');
  var pre=new URLSearchParams(location.search).get('q'); if(pre){q.value=pre}
  function sync(){open.href='https://pubmed.ncbi.nlm.nih.gov/?term='+encodeURIComponent(q.value.trim())}
  q.addEventListener('input',sync); sync();
  b.addEventListener('click',function(){
    var term=q.value.trim(); if(!term){q.focus();return}
    b.disabled=true; out.innerHTML='<p class="small">Searching PubMed…</p>';
    fetch('/api/pubmed?q='+encodeURIComponent(term)+'&n='+n.value).then(readJSON).then(function(d){
      if(d.error){out.innerHTML='<p class="bad">'+esc(d.error)+'</p>';return}
      logSearch(d.query||term,d.total,d.records,'PubMed page, top '+n.value+' by relevance');out.innerHTML='<div class="card"><p class="small">'+Number(d.total).toLocaleString()+' records in PubMed for this search. Showing the top '+d.records.length+' by relevance.</p>'+renderRecords(d.records)+'</div>';var x=document.getElementById('pubmed-export');if(x)x.hidden=!(d.records&&d.records.length);
    }).catch(function(e){out.innerHTML='<p class="bad">'+esc(e&&e.message&&e.message.indexOf('AI service')>=0?e.message.replace('The AI service','The search service'):'Could not reach PubMed. Check your internet connection and try again.')+'</p>'}).finally(function(){b.disabled=false});
  });
})();
