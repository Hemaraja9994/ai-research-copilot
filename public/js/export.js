// Print / save as PDF, and save as a Word file, for results and prompts.
// Any button with data-export="<css selector>" and data-mode="print" or "word" uses this.
(function(){
  var SITE='Idea to Impact · AI research co-pilot';
  var CSS='body{font-family:Calibri,Arial,sans-serif;font-size:11pt;line-height:1.45;color:#111;margin:24px}'+
    'h1{font-size:18pt;color:#12284a;margin:0 0 4px}h2{font-size:14pt;color:#12284a;margin:18px 0 6px}'+
    'h3{font-size:12pt;color:#12284a;margin:14px 0 4px}h4{font-size:11pt;margin:10px 0 2px}'+
    'table{border-collapse:collapse;width:100%;margin:6px 0}th,td{border:1px solid #999;padding:4px 6px;vertical-align:top;text-align:left;font-size:10pt}'+
    'pre{white-space:pre-wrap;font-family:Calibri,Arial,sans-serif;background:#f4f6f9;border:1px solid #dde;padding:8px}'+
    'a{color:#12284a}.meta,.small{color:#555;font-size:9.5pt}.warn{font-size:10pt}'+
    '.lead{color:#333}.foot{margin-top:24px;border-top:1px solid #ccc;padding-top:6px;color:#555;font-size:9pt}'+
    '.card,.rec{margin:0 0 12px}ol{padding-left:20px}@page{margin:18mm}';

  function clean(node){
    var c=node.cloneNode(true);
    c.querySelectorAll('button,input,select,textarea,script,.actions,.exportbar,.hidden,[hidden],.noexport').forEach(function(e){e.remove()});
    c.querySelectorAll('details').forEach(function(d){
      var div=document.createElement('div'); var s=d.querySelector('summary');
      if(s){var h=document.createElement('h4');h.textContent=s.textContent;div.appendChild(h);s.remove()}
      while(d.firstChild)div.appendChild(d.firstChild); d.replaceWith(div);
    });
    c.querySelectorAll('svg').forEach(function(e){e.remove()});
    c.querySelectorAll('a[href]').forEach(function(a){a.href=a.href});   // absolute links
    return c.innerHTML;
  }

  function build(btn){
    var title=btn.dataset.title||document.title;
    var parts=[];
    document.querySelectorAll(btn.dataset.export).forEach(function(n){if(!n.classList.contains('hidden')&&!n.hidden)parts.push(clean(n))});
    var lead='';
    if(btn.dataset.lead){var f=document.querySelector(btn.dataset.lead);
      if(f&&f.value.trim()) lead='<p class="lead"><b>'+esc(btn.dataset.leadLabel||'Input')+':</b> '+esc(f.value.trim())+'</p>'}
    var d=new Date();
    var date=d.toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'});
    var body='<h1>'+esc(title)+'</h1><p class="small">'+esc(SITE)+' · '+esc(date)+'</p>'+lead+parts.join('\n')+
      '<p class="foot">Made with '+esc(location.host)+'. AI output: check every claim, number and citation before you use it, and say how you used AI.</p>';
    return {title:title,body:body};
  }

  function fileName(t){return (t||'export').replace(/[^\w\- ]+/g,'').trim().replace(/\s+/g,'-').slice(0,60)||'export'}

  function word(doc){
    var html='<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40">'+
      '<head><meta charset="utf-8"><title>'+esc(doc.title)+'</title><style>'+CSS+'</style></head><body>'+doc.body+'</body></html>';
    var blob=new Blob(['\ufeff',html],{type:'application/msword'});
    var a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=fileName(doc.title)+'.doc';
    document.body.appendChild(a); a.click(); setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},2000);
  }

  function print(doc){
    var f=document.createElement('iframe');
    f.style.cssText='position:fixed;right:0;bottom:0;width:0;height:0;border:0';
    document.body.appendChild(f);
    var w=f.contentWindow; w.document.open();
    w.document.write('<!doctype html><html><head><meta charset="utf-8"><title>'+esc(doc.title)+'</title><style>'+CSS+'</style></head><body>'+doc.body+'</body></html>');
    w.document.close();
    setTimeout(function(){try{w.focus();w.print()}catch(e){window.print()} setTimeout(function(){f.remove()},60000)},300);
  }

  window.exportFrom=function(btn){
    var doc=build(btn);
    if(!doc.body||!document.querySelector(btn.dataset.export)) return;
    (btn.dataset.mode==='word'?word:print)(doc);
  };
  document.addEventListener('click',function(e){
    var b=e.target.closest('[data-export]'); if(!b) return;
    e.preventDefault(); window.exportFrom(b);
  });
})();
