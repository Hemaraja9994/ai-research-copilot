// Menu, header on scroll, back-to-top and fade-in on scroll.
(function(){
  var body=document.body, menu=document.querySelector('.menu');
  if(menu){menu.addEventListener('click',function(){var o=body.classList.toggle('navopen');menu.setAttribute('aria-expanded',o?'true':'false')})}
  function onScroll(){body.classList.toggle('scrolled',window.scrollY>240)}
  window.addEventListener('scroll',onScroll,{passive:true}); onScroll();
  var items=document.querySelectorAll('.reveal, main .card, main .grid > *');
  var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(still||!('IntersectionObserver' in window)){items.forEach(function(el){el.classList.add('in')});return}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
  items.forEach(function(el,i){if(el.closest('.steps')||el.closest('.prompt-list'))return;el.classList.add('reveal');el.style.transitionDelay=(i%3)*80+'ms';io.observe(el)});
})();
