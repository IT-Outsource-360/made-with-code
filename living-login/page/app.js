{
const $=(q,e=document)=>e.querySelector(q),$$=(q,e=document)=>[...e.querySelectorAll(q)];
const calm=matchMedia('(prefers-reduced-motion: reduce)');
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const st={view:'sign-in',name:'',email:'',how:'Authenticator app',first:'Password',m:'app'};
const panel=$('#panel'),shell=$('#shell');

/* Each screen: menu name, headline, line under it, and how much of the turn it covers. */
const V={
 'sign-in':['Sign in','Sign in',()=>'Your systems, your requests and the people behind them, in one place.',0,.55],
 'two-step':['Two-step check','Is it really you?',()=>({app:'Open your authenticator app and enter the code it shows for IT Outsource 360.',phone:'We sent a prompt to your phone. Approve it only if you see the same number.',code:'No phone with you? Each recovery code works once.'})[st.m],.55,.95],
 'verified':['Verified',()=>`You’re in, ${first()}`,()=>'Every check passed. Your account is locked to everyone else.',1,1],
 'sign-up':['Create account','Create your account',()=>'One account for everything we build, run and support for you.',0,.35],
 'verify-email':['Confirm email','Check your email',()=>`We sent a six-digit code to ${mail()}.`,.35,.55],
 'set-up-mfa':['Set up two-step','Add a second lock',()=>'A code from your phone keeps your account safe even if someone learns your password.',.55,.85],
 'recovery-codes':['Recovery codes','Keep these codes',()=>'If you lose your phone, each one lets you in once.',.85,.95],
 'forgot':['Forgot password','Reset your password',()=>'Tell us your work email and we will send you a code.',0,.3],
 'reset-code':['Reset code','Check your email',()=>`We sent a six-digit code to ${mail()}.`,.3,.6],
 'new-password':['New password','Choose a new password',()=>'Pick one you do not use anywhere else.',.6,.95],
 'password-changed':['Password changed','Password changed',()=>'Use the new one from now on.',1,1],
 'portal':['Portal','',()=>'',1,1]};
const mail=()=>st.email||'leyla@nordhafen.example';
const first=()=>{const n=(st.name||mail().split('@')[0].split(/[._\-+\d]/)[0]).trim().split(/\s+/)[0]||'there';return (n[0].toUpperCase()+n.slice(1)).slice(0,16)};

/* ---------- the loop: the logo's arrow travels round the form ---------- */
const hot0=$('#hot');let tip={x:0,y:0},pulses=[],lit=0;const [tr,gl,pr,ht,sh,ar]=$$('svg path',shell);let turn=0,goal=0,geo=null;
function measure(){
 if(!shell.offsetWidth)return;
 const o=parseFloat(getComputedStyle(shell.querySelector('svg')).width)-shell.offsetWidth,m=o/2,sw=parseFloat(getComputedStyle(tr).strokeWidth);
 const x=m-m*.62,w=shell.offsetWidth+2*m*.62,h=shell.offsetHeight+2*m*.62,r=Math.min(28+m*.62,48),s=x+w*.8;
 // starts right of the gap at the top, goes clockwise, comes back to the gap
 const d=`M${s} ${x}H${x+w-r}a${r} ${r} 0 0 1 ${r} ${r}V${x+h-r}a${r} ${r} 0 0 1 ${-r} ${r}H${x+r}a${r} ${r} 0 0 1 ${-r} ${-r}V${x+r}a${r} ${r} 0 0 1 ${r} ${-r}H${s-sw*4.4}`;
 for(const p of[tr,gl,pr,ht,sh])p.setAttribute('d',d);sh.setAttribute('pathLength',100);geo={L:pr.getTotalLength(),sw};drawLoop();
}
function drawLoop(){
 if(!geo)return;const {L,sw}=geo,at=Math.max(sw*.6,turn*L),a=pr.getPointAtLength(Math.max(0,at-1)),b=pr.getPointAtLength(at);
 pr.style.strokeDasharray=gl.style.strokeDasharray=`${at} ${L+50}`;const tail=Math.min(at,70+lit*160);ht.style.strokeDasharray=`0 ${at-tail} ${tail} ${L}`;ht.style.opacity=.55+lit*.45;for(const[k,v]of[['cx',b.x],['cy',b.y],['r',tail]])hot0.setAttribute(k,v);gl.style.opacity=.38+lit*.5;
 const m=(tr.ownerSVGElement.clientWidth-shell.offsetWidth)/2;tip={x:b.x-m,y:b.y-m};shell.style.setProperty('--lx',tip.x+'px');shell.style.setProperty('--ly',tip.y+'px');
 const g=Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI,k=sw*1.24;
 ar.setAttribute('d',`M-1 ${-k}L${sw*1.95} 0L-1 ${k}Z`);ar.setAttribute('transform',`translate(${b.x} ${b.y}) rotate(${g})`);
}
new ResizeObserver(()=>{measure();layout()}).observe(shell);
function progress(){
 const v=V[st.view],f=$(`[data-view="${st.view}"]`);let n=0,d=0;
 if(f)$$('input',f).forEach(i=>{if(i.closest('[hidden]')&&i.closest('[hidden]')!==f)return;
  if(i.maxLength===6){d+=6;n+=i.value.length}else if(i.dataset.need){d+=1;n+=i.value?valid(i)?Math.min(.85,i.value.length/24):1:0}});
 goal=v[3]+(v[4]-v[3])*(d?n/d*.94:0);wake();
}

/* ---------- the field: small bars, the "I" of the logo, that turn to what matters ---------- */
const cv=$('#field'),cx=cv.getContext('2d');let bars=[],W=0,H=0,raf=0,last=0,mouse=null,mode='up',tgt=null,wave=null,jolt=0;
function layout(){
 if($('#gate').hidden)return;
 const R=self.FILM||Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;
 if(cv.width!==Math.round(W*R)||cv.height!==Math.round(H*R)){cv.width=Math.round(W*R);cv.height=Math.round(H*R)}
 const g=Math.max(30,Math.sqrt(W*H/1500)),box=[$('#title'),$('#lead'),$('#gate header svg'),$('.hint')].map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top,Math.min(r.right,r.left+(e.id==='title'?tw(e):1e5)),r.bottom]}),s=shell.getBoundingClientRect(),old=new Map(bars.map(b=>[b.k,b.a]));
 const far=(q,x,y)=>Math.hypot(Math.max(q[0]-x,0,x-q[2]),Math.max(q[1]-y,0,y-q[3])),m=W<941?24:34;
 box.push([s.left-m+8,s.top-m+8,s.right+m-8,s.bottom+m-8]);bars=[];
 for(let j=0,y=g/2;y<H+g;y+=g,j++)for(let i=0,x=g/2;x<W+g;x+=g,i++){let d=1e9;for(const q of box)d=Math.min(d,far(q,x,y));
  const o=Math.min(1,Math.max(0,(d-13)/30));if(o>.02){const k=i+'_'+j;bars.push({k,x,y,o,a:old.get(k)??Math.PI/2,h:Math.random()})}}
 wake();
}
const tw=e=>{const r=document.createRange();r.selectNodeContents(e);return Math.max(...[...r.getClientRects()].map(q=>q.right),0)-e.getBoundingClientRect().left};
function point(e){const r=e.getBoundingClientRect();tgt={x:r.left+r.width/2,y:r.top+r.height/2};wake()}
const ramp=Array.from({length:21},(_,i)=>{const g=i/20,A=[62,74,87],B=[140,181,225],C=[244,249,255],k=g<.6?g/.6:(g-.6)/.4,[P,Q]=g<.6?[A,B]:[B,C];return `rgb(${P.map((v,n)=>Math.round(v+(Q[n]-v)*k))})`});
/* every key sends a ring of light out from the arrow */
const pulse=(p=.55,v=.62)=>{if(calm.matches)return;const r=shell.getBoundingClientRect();pulses.push({t:performance.now(),x:r.left+tip.x,y:r.top+tip.y,p,v});if(pulses.length>7)pulses.shift();lit=1;wake()};
function frame(t){
 raf=0;const dt=Math.min(50,t-last||16);last=t;let live=false;
 const k=calm.matches?1:1-Math.exp(-dt/170);
 if(Math.abs(goal-turn)>.0004){turn+=(goal-turn)*(calm.matches?1:1-Math.exp(-dt/210));live=true}else turn=goal;drawLoop();
 if($('#gate').hidden)return;
 const R=cv.width/W,len=Math.max(13,Math.min(17,W/80));cx.setTransform(R,0,0,R,0,0);cx.clearRect(0,0,W,H);cx.lineCap='round';cx.lineWidth=4.2;
 if(lit>.004){lit*=Math.exp(-dt/260);live=true}else lit=0;
 const o0=shell.getBoundingClientRect(),tx=o0.left+tip.x,ty=o0.top+tip.y,sg=300;pulses=pulses.filter(p=>t-p.t<1500);if(pulses.length)live=true;
 const c=mode==='up'?mouse:tgt;if(jolt>.01){jolt*=Math.exp(-dt/240);live=true}else jolt=0;
 for(const b of bars){let to=Math.PI/2;
  if(c){const dx=c.x-b.x,dy=c.y-b.y,q=Math.atan2(dy,dx);to=mode==='hide'?q+Math.PI/2:q;
   if(mode==='up'){const f=Math.exp(-((dx*dx+dy*dy)/(300*300)));let z=wrap(q-Math.PI/2);to=Math.PI/2+z*f}}
  const z=wrap(to-b.a);if(Math.abs(z)>.004){b.a+=z*k*(.55+b.h*.7);live=true}
  let a=b.a,l=len,g=Math.exp(-((b.x-tx)**2+(b.y-ty)**2)/(sg*sg))*(.62+lit*.5);
  for(const p of pulses){const w=Math.hypot(b.x-p.x,b.y-p.y)-(t-p.t)*p.v;g+=Math.exp(-(w*w)/2600)*p.p*(1-(t-p.t)/1500)}
  if(jolt)a+=Math.sin(t/28+b.h*6)*jolt*.7;
  if(wave){const u=(t-wave.t-Math.hypot(b.x-wave.x,b.y-wave.y)*1.05)/950;if(u<1){live=true;if(u>0){const e=u<.5?4*u*u*u:1-(-2*u+2)**3/2;a+=e*Math.PI*2;l*=1+.75*Math.sin(u*Math.PI);g+=Math.sin(u*Math.PI)}}}
  const x=Math.cos(a)*l/2,y=Math.sin(a)*l/2;g=Math.min(1,g);cx.strokeStyle=ramp[Math.round(g*20)];cx.globalAlpha=Math.min(1,b.o*(.75+g));cx.beginPath();cx.moveTo(b.x-x,b.y-y);cx.lineTo(b.x+x,b.y+y);cx.stroke()}
 if(live)wake();
}
const wrap=z=>{z%=Math.PI;return z>Math.PI/2?z-Math.PI:z<-Math.PI/2?z+Math.PI:z};
function wake(){if(!raf){raf=requestAnimationFrame(frame)}}
function burst(){if(calm.matches)return;const r=shell.getBoundingClientRect();pulse(1,.95);wave={t:performance.now(),x:r.left+r.width/2,y:r.top+r.height/2};wake()}
addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mouse={x:e.clientX,y:e.clientY};if(mode==='up')wake()}});
document.addEventListener('pointerleave',()=>{mouse=null;wake()});
addEventListener('resize',layout);addEventListener('scroll',()=>{layout();if(document.activeElement?.closest('.panel'))aim(document.activeElement)},{passive:true});
panel.addEventListener('focusin',e=>aim(e.target));
panel.addEventListener('focusout',()=>setTimeout(()=>{if(!document.activeElement?.closest('.panel')&&st.view!=='verified'){mode='up';wake()}}));
function aim(e){if(!e.matches('input:not([type=checkbox])'))return;mode='pw' in e.dataset&&e.type==='password'?'hide':'look';const b=mode==='hide'?shell:e;point(b)}

/* ---------- moving between screens ---------- */
const order=Object.keys(V);
function show(v,quiet){
 if(!V[v])v='sign-in';const from=st.view,h0=panel.offsetHeight,back=order.indexOf(v)<order.indexOf(from)?-1:1;st.view=v;clearTimeout(phone);clearInterval(tick);
 $('#gate').hidden=v==='portal';$('#field').hidden=v==='portal';$('#portal').hidden=v!=='portal';$('#jump').value=v;
 if(location.hash.slice(1)!==v)try{history.replaceState(null,'','#'+v)}catch{}
 if(v==='portal'){portal();scrollTo(0,0);if(!quiet){$('#ph').focus({preventScroll:true});opened()}return}
 const same=from===v&&quiet;
 $$('.view').forEach(e=>{const on=e.dataset.view===v;e.hidden=!on;if(on)e.classList.remove('busy')});
 const f=$(`[data-view="${v}"]`);$$('input',f).forEach(i=>{if(/password/.test(i.autocomplete)||i.maxLength===6||i.id==='ts-rec')i.value='';if(i.type==='email'&&!i.value)i.value=st.email;i.removeAttribute('aria-invalid')});
 $$('.err',f).forEach(e=>e.textContent='');$$('.otp',f).forEach(cells);$$('.rules li',f).forEach(l=>l.className='');
 if(v==='two-step')method('app');if(v==='verified'||v==='password-changed')proof(v);
 $('.go',f).disabled=false;
 const t=typeof V[v][1]==='function'?V[v][1]():V[v][1],title=$('#title');title.textContent=t;$('#lead').textContent=V[v][2]();document.title=`${t} | IT Outsource 360`;
 scrollTo(0,0);mode='up';
 if(!quiet&&!calm.matches){
  title.animate([{transform:`rotateX(${-88*back}deg)`,opacity:0},{transform:'none',opacity:1}],{duration:620,easing:'cubic-bezier(.2,.9,.25,1)'});
  $('#lead').animate([{opacity:0},{opacity:1}],{duration:500,delay:120,fill:'backwards'});
  const h1=panel.offsetHeight;if(h1!==h0)panel.animate([{height:h0+'px'},{height:h1+'px'}],{duration:480,easing:'cubic-bezier(.3,.8,.2,1)'});
  f.animate([{transform:`translateX(${70*back}px)`,opacity:0},{transform:'none',opacity:1}],{duration:460,easing:'cubic-bezier(.2,.8,.2,1)'});
 }
 progress();layout();
 if(v==='verified'||v==='password-changed'){turn=Math.min(turn,.9);setTimeout(burst,240)}
 if(!quiet){const i=$('input:not([type=checkbox])',f);if(i&&!f.contains(document.activeElement))i.focus({preventScroll:matchMedia('(min-width:941px)').matches});else if(!i)title.focus({preventScroll:true})}
}
function opened(){if(calm.matches)return;const p=$('.dial path'),L=p.getTotalLength();p.animate([{strokeDasharray:`0 ${L}`},{strokeDasharray:`${L} ${L}`}],{duration:1100,easing:'cubic-bezier(.5,0,.2,1)'});
 $('.dial .a').animate([{opacity:0},{opacity:0,offset:.85},{opacity:1}],{duration:1150});
 $('#portal').animate([{clipPath:'inset(18% 22% round 40px)',opacity:0},{clipPath:'inset(0% 0% round 0px)',opacity:1}],{duration:700,easing:'cubic-bezier(.2,.8,.2,1)'})}

/* ---------- fields ---------- */
const rules=(p,f)=>{const who=[...(f.querySelector('#su-name')?.value||st.name).toLowerCase().split(/\s+/),(f.querySelector('#su-email')?.value||st.email).toLowerCase().split('@')[0]].filter(w=>w.length>2),l=p.toLowerCase();return[p.length>=12,/[\d\W_]/.test(p),p.length>0&&!who.some(w=>l.includes(w))]};
function valid(i){const v=i.value.trim();switch(i.dataset.need){
 case'name':return v.length>1?'':'Enter your full name.';
 case'email':return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)?'':v?'This email is not complete. It should look like name@company.com.':'Enter your work email.';
 case'pw':return i.value.length>=8?'':i.value?'That password is too short. Yours has at least 8 characters.':'Enter your password.';
 case'newpw':return rules(i.value,i.form).every(Boolean)?'':'The password does not meet all three rules yet.'}return''}
const fail=(i,m)=>{i.setAttribute('aria-invalid','true');const e=$('.err',i.closest('.f'));e.id=i.id+'-e';i.setAttribute('aria-describedby',e.id);e.textContent=m;i.focus();jolt=1;wake();
 if(!calm.matches)shell.animate([0,-9,8,-6,4,0].map(x=>({transform:`translateX(${x}px)`})),{duration:380})};
const clear=i=>{i.removeAttribute('aria-invalid');const e=i.closest('.f')&&$('.err',i.closest('.f'));if(e)e.textContent=''};
function cells(o){const i=$('input',o),v=i.value;$$('i',o).forEach((c,n)=>{if(c.textContent!==(v[n]||'')){c.textContent=v[n]||'';if(v[n]&&!calm.matches)c.animate([{transform:'rotateX(80deg)'},{transform:'none'}],{duration:260,easing:'ease-out'})}c.classList.toggle('on',n===Math.min(v.length,5))});o.classList.remove('good')}
$$('.otp').forEach(o=>{const i=$('input',o);Object.assign(i,{type:'text',inputMode:'numeric',autocomplete:'one-time-code',maxLength:6});for(let n=0;n<6;n++)o.append(el('i'));$$('i',o).forEach(c=>c.setAttribute('aria-hidden','true'));cells(o);
 i.addEventListener('paste',e=>{e.preventDefault();i.value=(e.clipboardData.getData('text').match(/\d/g)||[]).join('').slice(0,6);i.dispatchEvent(new Event('input',{bubbles:true}))});
 i.addEventListener('input',()=>{i.value=i.value.replace(/\D/g,'');cells(o);if(i.value.length===6)i.form.requestSubmit()})});
panel.addEventListener('input',e=>{const i=e.target;clear(i);if(i.type!=='checkbox')pulse(i.value?.5:.2);
 if(i.id==='su-name')st.name=i.value.trim();if(i.type==='email')st.email=i.value.trim();
 const f=i.form,p=$('[data-need=newpw]',f);if(p)rules(p.value,f).forEach((k,n)=>$$('.rules li',f)[n].classList.toggle('ok',k));progress()});
panel.addEventListener('keyup',e=>{if(e.target.dataset.need==='pw'&&e.getModifierState){const m=$('.err',e.target.closest('.f'));if(e.getModifierState('CapsLock'))m.textContent='Caps Lock is on.';else if(m.textContent==='Caps Lock is on.')m.textContent=''}});

/* a real authenticator code for the key on the set-up screen works too */
async function totp(){try{const A='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567',b=[...'ITOUTSOURCETEAMS'].map(c=>A.indexOf(c).toString(2).padStart(5,'0')).join(''),k=await crypto.subtle.importKey('raw',new Uint8Array(b.match(/.{8}/g).map(x=>parseInt(x,2))),{name:'HMAC',hash:'SHA-1'},false,['sign']);
 return await Promise.all([-1,0,1].map(async o=>{const c=new DataView(new ArrayBuffer(8));c.setUint32(4,Math.floor(Date.now()/30000)+o);const h=new DataView(await crypto.subtle.sign('HMAC',k,c.buffer)),p=h.getUint8(19)&15;return String((h.getUint32(p)&0x7fffffff)%1e6).padStart(6,'0')}))}catch{return[]}}
const rec=['H7KQ-2MXD','R4TN-9WPB','J8VC-3LFG','Y2ZD-6HKS','M5PX-7QRT','B9NG-4CVW','T3FL-8JDM','K6WS-5YZH'];$('#rc').append(...rec.map(c=>el('span','',c)));

const wait=ms=>new Promise(r=>setTimeout(r,ms));
const next={'sign-in':'two-step','sign-up':'verify-email','verify-email':'set-up-mfa','set-up-mfa':'recovery-codes','recovery-codes':'verified',forgot:'reset-code','reset-code':'new-password','new-password':'password-changed','password-changed':'sign-in','two-step':'verified',verified:'portal'};
$$('form.view').forEach(f=>{$('.go',f).insertAdjacentHTML('beforeend','<svg viewBox="0 0 28 28" aria-hidden="true"><rect x="3" y="3" width="22" height="22" rx="6" pathLength="100"/></svg>');
 f.addEventListener('submit',async e=>{e.preventDefault();const v=f.dataset.view;if(f.classList.contains('busy'))return;
  for(const i of $$('[data-need]',f)){const m=valid(i);if(m)return fail(i,m)}
  const o=$$('.otp input',f).find(i=>!i.closest('[data-p][hidden]'));
  if(o&&o.value.length<6)return fail(o,'Enter all six digits.');
  if(v==='two-step'&&st.m==='code'){const i=$('#ts-rec'),c=i.value.toUpperCase().replace(/[^A-Z0-9]/g,'');if(!rec.some(r=>r.replace('-','')===c))return fail(i,'This is not one of your recovery codes. In this preview, try H7KQ-2MXD.');st.how='Recovery code'}
  if(v==='two-step'&&st.m==='phone')st.how='Phone approval';if(v==='two-step'&&st.m==='app'||v==='set-up-mfa')st.how='Authenticator app';
  if(v==='recovery-codes'&&!$('#rc-ok').checked)return fail($('#rc-ok'),'Save the codes first, then tick this box.');
  if(v==='sign-in'||v==='sign-up')st.first='Password';
  f.classList.add('busy');const good=o?[...await totp(),'360360'].includes(o.value):true;await wait(v==='verified'||v==='password-changed'?250:750);
  if(st.view!==v)return f.classList.remove('busy');
  if(!good){f.classList.remove('busy');o.value='';cells(o.parentNode);progress();return fail(o,'That code is not right, or it has expired. Try the newest one.')}
  if(o){f.classList.remove('busy');o.parentNode.classList.add('good');await wait(420);if(st.view!==v)return}
  show(next[v])})});
panel.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;
 if(b.dataset.go)show(b.dataset.go);
 if(b.matches('.eye')){const i=b.previousElementSibling,s=i.type==='password';i.type=s?'text':'password';b.textContent=s?'Hide':'Show';i.focus();aim(i)}
 if(b.dataset.sso){const f=b.form;f.classList.add('busy');st.first=b.dataset.sso;goal=b.dataset.sso==='Passkey'?.95:.55;wake();await wait(900);f.classList.remove('busy');if(st.view!=='sign-in')return;if(b.dataset.sso==='Passkey'){st.how='Passkey';show('verified')}else show('two-step')}
 if('resend' in b.dataset)resend(b);if(b.dataset.m)method(b.dataset.m,true);
 if(b.id==='copy')try{await navigator.clipboard.writeText(rec.join('\n'));b.textContent='Copied'}catch{b.textContent='Copying is blocked here, select the codes instead'}finally{setTimeout(()=>b.textContent='Copy all codes',2500)}});
let tick=0,phone=0;
function resend(b){let n=30;const w=()=>{b.disabled=n>0;b.textContent=n>0?`Sent. New code in ${n} s`:'Send a new code';if(n--<=0)clearInterval(tick)};clearInterval(tick);w();tick=setInterval(w,1000)}
function method(m,user){st.m=m;clearTimeout(phone);const f=$('[data-view=two-step]'),h0=panel.offsetHeight;$$('[data-m]',f).forEach(b=>b.setAttribute('aria-selected',b.dataset.m===m));$$('[data-p]',f).forEach(p=>p.hidden=p.dataset.p!==m);
 $('.go',f).hidden=m==='phone';$('#lead').textContent=V['two-step'][2]();
 if(user&&!calm.matches)panel.animate([{height:h0+'px'},{height:panel.offsetHeight+'px'}],{duration:320,easing:'ease-out'});
 if(m==='phone'){$('#wait').textContent='Waiting for your phone';goal=.75;mode='look';point($('.match b'));phone=setTimeout(()=>{$('#wait').textContent='Approved';goal=.95;wake();phone=setTimeout(()=>f.requestSubmit(),600)},3600)}
 else{progress();if(user)$(`[data-p=${m}] input`,f).focus()}layout()}
const device=()=>{const u=navigator.userAgent;return `${/Edg/.test(u)?'Edge':/Firefox/.test(u)?'Firefox':/Chrome|CriOS/.test(u)?'Chrome':/Safari/.test(u)?'Safari':'Browser'} on ${/iPhone/.test(u)?'iPhone':/iPad/.test(u)?'iPad':/Android/.test(u)?'Android':/Mac/.test(u)?'Mac':/Windows/.test(u)?'Windows':'Linux'}`};
function proof(v){const l=v==='verified'?[...(st.first==='Passkey'?[]:[[st.first,'Correct']]),[st.how,'Verified'],[device(),$('#ts-trust').checked?'Trusted for 30 days':'This visit only']]:[['New password','Saved'],['Other devices',$('#np-out').checked?'Signed out':'Still signed in'],['Two-step sign-in','Still on']];
 $(v==='verified'?'#proof':'#changed').replaceChildren(...l.map(([a,b],n)=>{const i=el('li');i.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path pathLength="1" d="M4 12.5l5.500 5.500L20 7"/></svg>';i.append(el('b','',a),el('span','',b));
  if(!calm.matches)i.querySelector('path').animate([{strokeDashoffset:1},{strokeDashoffset:0}],{duration:420,delay:350+n*170,fill:'backwards',easing:'ease-out'});return i}))}

/* ---------- portal ---------- */
const S=[['Website',[]],['Customer portal',[[9,14]]],['Email',[]],['File storage',[]],['Backups',[]],['Office network',[[21,38]]]];
let reqs,devs,pass;const reset=()=>{reqs=[['Approve the firewall rule for the Berlin office','Asked by our network team today','Waiting for you'],['Laptops and accounts for two new colleagues','Sent yesterday','In progress'],['Invoice PDF opens slowly in the customer portal','Sent 2 days ago','In progress'],['Move email to the new domain','Sent last week','Done']];devs=[['Safari on iPhone','Last used 2 days ago'],['Edge on Windows','Last used 3 weeks ago']];pass=false};reset();
function item(a,b,end){const i=el('li'),d=el('div');d.append(el('b','',a),el('small','',b));i.append(d,...end);return i}
function btn(c,x,f){const b=el('button',c,x);b.type='button';b.onclick=f;return b}
function portal(){
 $('#dn').textContent=S.length;const w=reqs.filter(r=>r[2]==='Waiting for you').length;
 $('#pp').textContent=`Hello ${first()}. ${w?`${w===1?'One request needs':w+' requests need'} your answer.`:'Nothing is waiting for you.'}`;
 $('#rl').replaceChildren(...reqs.map(r=>item(r[0],r[1],r[2]==='Waiting for you'?[btn('small','Approve',()=>{r[2]='In progress';r[1]='Approved by you just now';portal()})]:[el('span','st',r[2])])));
 $('#sl').replaceChildren(...S.map(([n,x])=>{const d=el('div','days');d.setAttribute('role','img');const m=x.reduce((s,q)=>s+q[1],0);d.setAttribute('aria-label',x.length?`Down for ${m} minutes`:'No interruptions');for(let i=29;i>=0;i--)d.append(el('i',x.some(q=>q[0]===i)?'x':''));
  return item(n,x.length?`Down for ${m} minutes, ${x[0][0]} days ago`:'No interruptions',[d,el('output','',(100-m/432).toFixed(2)+'%')])}));
 $('#wl').replaceChildren(item('Password','Last changed 3 months ago',[el('span','st','On')]),item('Authenticator app','Asks for a code on new devices',[el('span','st','On')]),item('Passkey','Sign in with your fingerprint or face',[pass||st.how==='Passkey'?el('span','st','On'):btn('ghost','Add passkey',()=>{pass=true;portal()})]));
 $('#dl').replaceChildren(item(device(),'This device, active now',[el('span','st','Verified')]),...devs.map(d=>item(d[0],d[1],[btn('ghost','Sign out',()=>{devs=devs.filter(q=>q!==d);portal()})])));
}
const [dp,da]=$$('.dial path');dp.setAttribute('d','M206 30H222a48 48 0 0 1 48 48V222a48 48 0 0 1-48 48H78a48 48 0 0 1-48-48V78a48 48 0 0 1 48-48H140');da.setAttribute('d','M139 15L163 30L139 45Z');
$('#ask').addEventListener('submit',e=>{e.preventDefault();const i=$('#ask-t'),v=i.value.trim();if(!v)return i.focus();reqs.unshift([v,'Sent just now','Received']);i.value='';portal()});
$$('[data-to]').forEach(b=>b.onclick=()=>$('#'+b.dataset.to).scrollIntoView({behavior:calm.matches?'auto':'smooth'}));
$('#out').onclick=()=>{st.first='Password';reset();turn=0;show('sign-in')};

/* ---------- preview helpers ---------- */
const demo={'su-name':'Leyla Hartmann','su-email':'leyla@nordhafen.example','si-email':'leyla@nordhafen.example','fo-email':'leyla@nordhafen.example','si-pw':'harbour lights 27','su-pw':'harbour lights 27','np-pw':'seven quiet boats 7','ts-rec':rec[0]};
let typing=0;
$('#fill').onclick=async()=>{const me=++typing,v=st.view,f=$(`[data-view="${v}"]`);
 for(const i of $$('input',f)){if(i.closest('[data-p][hidden]'))continue;if(i.type==='checkbox'){if(i.id==='rc-ok')i.checked=true;continue}
  const x=demo[i.id]||'360360';i.focus({preventScroll:true});
  for(let n=1;n<=x.length;n++){if(me!==typing||st.view!==v)return;i.value=x.slice(0,n);i.dispatchEvent(new Event('input',{bubbles:true}));if(!calm.matches)await wait(i.maxLength===6?95:34)}await wait(120)}
};
$('#jump').append(...order.map(k=>{const o=el('option','',V[k][0]);o.value=k;return o}));$('#jump').onchange=e=>show(e.target.value);
addEventListener('hashchange',()=>{const v=location.hash.slice(1);if(V[v]&&v!==st.view)show(v)});

measure();show(V[location.hash.slice(1)]?location.hash.slice(1):'sign-in',true);
document.fonts?.ready.then(()=>{measure();layout()});
}
