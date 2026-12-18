// Research agent: four steps, shown one by one.
(function(){
  var q=document.getElementById('q'),run=document.getElementById('run'),codeEl=document.getElementById('code');
  var needsCode=false, agentOn=true;
  fetch('/api/status').then(readJSON).then(function(s){
    agentOn=s.agent==='on'; needsCode=!!s.needsCode;
    if(!agentOn){
      var box=document.getElementById('agent-off');
      box.hidden=false;
    }
    if(needsCode){codeEl.hidden=false}
  }).catch(function(e){
    agentOn=false; var box=document.getElementById('agent-off');
    box.textContent=e.message+' Meanwhile you can use the prompt library in any AI tool.'; box.hidden=false;
  });
  var pre=new URLSearchParams(location.search).get('q'); if(pre){q.value=pre.slice(0,600)}
  var prog=document.getElementById('prog'); if(prog){prog.addEventListener('change',function(){if(prog.value){q.value=prog.value;q.focus()}})}
  function val(id){var e=document.getElementById(id);return e?e.value:''}
  document.querySelectorAll('.ex').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();q.value=a.textContent;q.focus()})});

  function step(n){return document.getElementById('s'+n)}
  function set(n,cls,label,html){var s=step(n);s.className=cls;s.querySelector('.state').textContent=label?'· '+label:'';if(html!==undefined)s.querySelector('.out').innerHTML=html}
  function reset(){for(var i=1;i<=4;i++)set(i,'','','')}
  function post(path,body){
    if(needsCode) body.code=codeEl.value;
    return fetch(path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)})
      .then(readJSON).then(function(d){if(d.error)throw new Error(d.error);return d});
  }
  function looksPersonal(t){
    if(/[^\s@]+@[^\s@]+\.[^\s@]+/.test(t)) return true;
    if(/\b\d{4}\s+\d{4}\s+\d{4}\b/.test(t)) return true;
    var stripped=t.replace(/\bpmid\s*:?\s*\d{7,8}\b/gi,' ');
    return /\d{10,}/.test(stripped.replace(/\s/g,''));
  }

  run.addEventListener('click',function(){
    var question=q.value.trim();
    if(question.length<10){q.focus();return}
    if(looksPersonal(question)){alert('Please remove phone numbers, ID numbers and email addresses. Never enter personal data.');return}
    if(needsCode&&!codeEl.value.trim()){codeEl.focus();return}
    reset(); run.disabled=true;
    var plan, records;
    var chain;
    if(agentOn){
      set(1,'run','thinking');
      chain=post('/api/plan',{question:question,time:val('ctime'),funding:val('cfund'),access:val('cacc')}).then(function(p){
        plan=p;
        var el=(p.elements||[]).map(function(e){return '<tr><th>'+esc(e.label)+'</th><td>'+esc(e.meaning)+'</td><td>'+esc(e.value)+'</td></tr>'}).join('');
        var finer=Object.keys(p.finer||{}).map(function(k){return '<li><b>'+esc(k)+':</b> '+esc(p.finer[k])+'</li>'}).join('');
        set(1,'done','done',
          '<p><b>Framework:</b> '+esc(p.framework)+'</p><div class="tablewrap"><table>'+el+'</table></div>'+
          (p.context?'<p class="small">Time: '+esc(p.context.time)+' · Funding: '+esc(p.context.funding)+' · Access: '+esc(p.context.access)+'</p>':'')+'<p><b>Refined question:</b> '+esc(p.refined_question)+'</p><p><b>Suggested design:</b> '+esc(p.study_design)+'</p>'+
          '<details><summary>FINER check</summary><ul>'+finer+'</ul></details>'+
          '<p><b>PubMed search the agent wrote:</b></p><pre class="ptext">'+esc(p.pubmed_query)+'</pre>'+
          '<p class="warn"><b>Check yourself:</b> '+esc(p.caution)+'</p>');
        return p.pubmed_query;
      });
    } else {
      set(1,'fail','AI off','<p>The AI step is off, so your words go to PubMed as typed.</p>');
      chain=Promise.resolve(question);
    }
    chain.then(function(term){
      set(2,'run','searching');
      return fetch('/api/pubmed?q='+encodeURIComponent(term)+'&n=8').then(readJSON).then(function(d){
        if(d.error) throw new Error(d.error);
        records=d.records||[];
        if(!records.length && plan){ // broaden: fall back to the refined question in plain words
          return fetch('/api/pubmed?q='+encodeURIComponent(plan.refined_question||question)+'&n=8').then(readJSON).then(function(d2){records=d2.records||[];return d2});
        }
        return d;
      }).then(function(d){
        logSearch(d.query||term,d.total,records,'Agent run'+(d.query&&d.query!==term?', broadened to the refined question':''));
        set(2,records.length?'done':'fail',records.length?'done':'nothing found',
          '<p class="small">'+Number(d.total||0).toLocaleString()+' records in PubMed. Top '+records.length+' by relevance:</p>'+renderRecords(records)+
          '<p class="small"><a href="pubmed.html?q='+encodeURIComponent(term)+'">Open this search on the PubMed page</a> to change it.</p>');
        if(!records.length) throw new Error('stop');
      });
    }).then(function(){
      if(!agentOn){set(3,'fail','AI off','');set(4,'fail','AI off','');return}
      set(3,'run','reading abstracts');
      return post('/api/summarise',{question:question,records:records}).then(function(s){
        var rows=(s.table||[]).map(function(r){return '<tr><td><a href="https://pubmed.ncbi.nlm.nih.gov/'+esc(r.pmid)+'/" target="_blank" rel="noopener">'+esc(r.pmid)+'</a></td><td>'+esc(r.design)+'</td><td>'+esc(r.population)+'</td><td>'+esc(r.finding)+'</td><td>'+esc(r.relevant)+'</td></tr>'}).join('');
        var gaps=(s.gaps||[]).map(function(g){return '<li>'+esc(g)+'</li>'}).join('');
        var next=(s.next_steps||[]).map(function(g){return '<li>'+esc(g)+'</li>'}).join('');
        set(3,'done','done','<div class="tablewrap"><table><tr><th>PMID</th><th>Design</th><th>Population</th><th>Finding</th><th>Relevant</th></tr>'+rows+'</table></div>'+
          '<p><b>What these records suggest:</b> '+esc(s.summary)+'</p><p><b>Possible gaps:</b></p><ul>'+gaps+'</ul><p><b>Before you trust this:</b></p><ul>'+next+'</ul>');
        var c=s.citation_check||{};
        var good=!(c.not_in_search&&c.not_in_search.length)&&!c.rows_removed;
        set(4,good?'done':'fail',good?'passed':'warning',
          '<p class="'+(good?'ok':'bad')+'">'+esc(c.verdict)+'</p><p class="small">Records retrieved: '+esc(c.retrieved)+'. PMIDs cited from them: '+esc(c.cited)+'.'+(good?'':' Not in the search: '+esc((c.not_in_search||[]).join(', ')))+(c.rows_removed?' Rows removed from the table: '+esc(c.rows_removed)+'.':'')+'</p>'+
          '<p class="small">This check only proves the studies exist in the search. Open two PMIDs and check that the table matches the abstract.</p>');
      });
    }).catch(function(err){
      if(err.message==='stop'){set(3,'fail','skipped','<p>Try a broader idea, or edit the search on the PubMed page.</p>');return}
      for(var i=1;i<=4;i++){var s=step(i);if(s.className==='run'){set(i,'fail','stopped','<p class="bad">'+esc(err.message)+'</p>');break}}
    }).finally(function(){run.disabled=false;var x=document.getElementById('agent-export');if(x)x.hidden=false});
  });
})();
