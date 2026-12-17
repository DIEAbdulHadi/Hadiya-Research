// Sections fade in as they scroll into view; the hero drawing is a slow field of points. No sound anywhere.
(function(){
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var els=document.querySelectorAll('.reveal');
  if(reduce||typeof IntersectionObserver!=='function'){els.forEach(function(e){e.classList.add('in')});}
  else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}})},{rootMargin:'0px 0px -8% 0px'});els.forEach(function(e){io.observe(e)});}
  var cv=document.getElementById('field'); if(!cv) return;
  var cx=cv.getContext && cv.getContext('2d'); if(!cx) return; var pts=[], W=0, H=0, kind=cv.dataset.kind||'family';
  function size(){var r=cv.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1);W=r.width;H=r.height;cv.width=W*d;cv.height=H*d;cx.setTransform(d,0,0,d,0,0);}
  size(); addEventListener('resize',size);
  // three circles of points that see differently, joined to one point: a family that answers together
  var centres=[[.25,.32],[.75,.32],[.5,.78]];
  for(var i=0;i<540;i++){var c=centres[i%3],a=Math.random()*6.283,r=Math.sqrt(Math.random())*.17;pts.push({c:i%3,a:a,r:r,s:Math.random()*6.28,v:(Math.random()-.5)*.004});}
  var cols=['rgba(157,134,234,','rgba(232,137,159,','rgba(227,194,126,'];
  function frame(t){
    cx.clearRect(0,0,W,H); var m=Math.min(W,H);
    for(var k=0;k<3;k++){cx.strokeStyle='rgba(154,144,163,.14)';cx.beginPath();cx.moveTo(W*centres[k][0],H*centres[k][1]);cx.lineTo(W*.5,H*.5);cx.stroke();}
    pts.forEach(function(p){ if(!reduce) p.a+=p.v; var c=centres[p.c],x=W*c[0]+Math.cos(p.a)*p.r*m,y=H*c[1]+Math.sin(p.a)*p.r*m*.9,al=.35+.35*Math.sin(t/900+p.s);
      cx.fillStyle=cols[p.c]+al+')';cx.beginPath();cx.arc(x,y,1.2,0,6.283);cx.fill();});
    cx.fillStyle='rgba(239,233,241,.9)';cx.beginPath();cx.arc(W*.5,H*.5,3.2,0,6.283);cx.fill();
    if(!reduce) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
