// Minimal browser stubs to run every scene's drawing code in Node and catch runtime errors.
const fs=require('fs'); const file=process.argv[2];
const html=fs.readFileSync(file,'utf8'); const js=html.match(/<script>([\s\S]*)<\/script>/)[1];
const noop=()=>{}; const ctx=new Proxy({},{get:(o,k)=>k==='createRadialGradient'?()=>({addColorStop:noop}):k==='measureText'?(s)=>({width:String(s).length*7}):(k in o?o[k]:noop),set:(o,k,v)=>{o[k]=v;return true;}});
const el=()=>({getBoundingClientRect:()=>({width:640,height:340}),addEventListener:noop,querySelector:()=>el(),getContext:()=>ctx,style:{},classList:{add:noop,toggle:noop},setAttribute:noop,appendChild:noop,children:[],set onclick(f){},textContent:'',innerHTML:''});
global.document={getElementById:el,createElement:el,querySelectorAll:()=>[]}; global.IntersectionObserver=function(){return {observe:noop,unobserve:noop}}; global.window=global; global.innerWidth=1280; global.innerHeight=720; global.devicePixelRatio=1;
global.matchMedia=()=>({matches:false}); global.addEventListener=noop; global.requestAnimationFrame=noop; global.performance={now:()=>0};
let out=js.replace('requestAnimationFrame(frame);','');
out+=`\ncx=ctx; W=640; H=340;\nfor(const s of S){ const f=DRAW[s.id]; if(!f) throw new Error('no drawing for '+s.id); for(const p of [0,.1,.3,.5,.7,.9,1]) f(p,p*10); }\nconsole.log('all', S.length, 'scenes drew without errors');`;
eval(out);
