const meta=n=>document.querySelector(`meta[name=${n}]`)?.content,csrf=meta('csrf'),idle=+meta('idle')*1000;
const post=(u,b)=>{b.set('csrf',csrf);return fetch(u,{method:'POST',body:b}).then(r=>{if(r.status===401)location.reload();if(!r.ok)throw Error(r.status)})};
document.querySelectorAll('[data-print]').forEach(b=>b.onclick=()=>print());
const find=document.querySelector('[data-find]');
if(find)find.oninput=()=>{const q=find.value.trim().toLowerCase(),d=q.replace(/\s/g,'');let n=0;for(const li of document.querySelectorAll('#list li')){const t=li.dataset.t||'';li.hidden=!(t.includes(q)||t.includes(d));n+=!li.hidden}document.querySelector('#none').hidden=n>0};
if(csrf&&idle){
 const f=document.querySelector('[data-draft]'),note=document.querySelector('#saved');let last=Date.now(),told=last,dirty=false,timer,sending=false;
 const save=async()=>{if(!dirty||sending)return;dirty=false;sending=true;const b=new FormData(f);b.set('dk',f.dataset.draft);try{await post('/draft',b);told=Date.now();note.textContent='Draft kept'}catch{dirty=true;note.textContent='Draft not kept yet'}sending=false};
 if(f){f.oninput=()=>{dirty=true;clearTimeout(timer);timer=setTimeout(save,1200)};f.onsubmit=()=>{clearTimeout(timer);dirty=false}}
 for(const e of['keydown','pointerdown','wheel'])addEventListener(e,()=>{last=Date.now()},{passive:true});
 setInterval(async()=>{const n=Date.now();if(n-last>idle){await save();const l=document.querySelector('form[action="/lock"]');l?l.submit():location.reload()}else if(last>told&&n-told>60000){told=n;post('/alive',new FormData()).catch(()=>{})}},5000);
}
