(function(){
  var box=document.getElementById('calc'); if(!box) return;
  var TOLA=11.664, base=parseFloat(box.getAttribute('data-tola24'));
  var tEmpty=box.getAttribute('data-empty'), tRate=box.getAttribute('data-rate'), tG=box.getAttribute('data-gunit');
  var per={tola:TOLA,masha:TOLA/12,ratti:TOLA/96,gram:1};
  var w=document.getElementById('weight'),u=document.getElementById('unit'),k=document.getElementById('karat');
  var out=document.getElementById('cv'),gm=document.getElementById('cg'),rt=document.getElementById('cr');
  function f(n){return Math.round(n).toLocaleString('en-US');}
  function rateText(g24,kk){return tRate.replace('{r}',f(g24*kk/24)).replace('{k}',kk);}
  function run(){
    var x=parseFloat(w.value), kk=parseFloat(k.value), g24=base/TOLA;
    if(!isFinite(x)||x<=0){out.textContent=tEmpty;gm.textContent='—';rt.textContent=rateText(g24,kk);return;}
    var grams=x*per[u.value];
    out.textContent='Rs '+f(grams*g24*kk/24);
    gm.textContent=grams.toFixed(3)+tG;
    rt.textContent=rateText(g24,kk);
  }
  ['input','change'].forEach(function(ev){w.addEventListener(ev,run);u.addEventListener(ev,run);k.addEventListener(ev,run);});
  run();
})();
