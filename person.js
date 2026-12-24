// Homepage story: someone walks into the clinic weighed down, and walks out clearer. Scroll drives it.
(()=>{
const host=document.querySelector('#person'),hero=document.querySelector('#hero');if(!host)return;
// Inner pages hold one pose: p is a point in the homepage story, the rest are overrides.
const O={conditions:{p:0,day:.35},anxiety:{p:0,mood:'racing',day:0},depression:{p:0,mood:'heavy',day:0,hang:1,think:0},sleep:{p:0,mood:'foggy',night:1,think:1},
 adhd:{p:0,mood:'racing',day:1,think:1},bipolar:{p:0,swing:1,day:.5,hang:1},'alcohol-and-drugs':{p:0,mood:'foggy',day:.2,hang:1},'for-families':{p:1,day:.7},
 'first-visit':{p:.33,day:.55},contact:{p:.755,day:1},book:{p:1,day:1}}[host.dataset.scene];
const root=document.documentElement,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
try{if(!document.createElement('canvas').getContext('webgl2'))return}catch{return}
root.classList.add('has3d');if(still)root.classList.add('still3d');
const fail=()=>root.classList.remove('has3d','still3d','ready3d');
import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js').then(T=>{
const small=innerWidth<700,V=(...a)=>new T.Vector3(...a),C=c=>new T.Color(c);
const R=new T.WebGLRenderer({antialias:true,alpha:true});R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
R.domElement.setAttribute('aria-hidden','true');host.append(R.domElement);
const S=new T.Scene(),cam=new T.PerspectiveCamera(28,1,.1,40);
{const e=new T.Scene();e.add(new T.Mesh(new T.BoxGeometry(12,8,12),new T.MeshBasicMaterial({color:'#6d8582',side:T.BackSide})));
 for(const[c,k,x,y,z]of[['#fff1dd',5,4,3,4],['#ffd0b0',3,-5,1,2],['#ffffff',2,0,3.9,0]]){const m=new T.Mesh(new T.PlaneGeometry(4,4),new T.MeshBasicMaterial({color:C(c).multiplyScalar(k),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)}
 S.environment=new T.PMREMGenerator(R).fromScene(e,.03).texture;S.environmentIntensity=.55}
const sun=new T.DirectionalLight('#fff0db',2.7);sun.position.set(4,8.5,8);sun.castShadow=true;sun.shadow.mapSize.setScalar(small?1024:2048);Object.assign(sun.shadow.camera,{left:-6,right:6,top:6,bottom:-6,near:1,far:24});sun.shadow.normalBias=.025;sun.shadow.radius=6;S.add(sun);
const rim=new T.DirectionalLight('#ffb48f',2.2);rim.position.set(-4,2.4,-3);S.add(rim);

const knit=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');g.fillStyle='#777';g.fillRect(0,0,64,64);g.strokeStyle='#ddd';g.lineWidth=5;g.lineCap='round';for(let y=-16;y<80;y+=16)for(let x=0;x<64;x+=32){g.beginPath();g.moveTo(x+3,y);g.lineTo(x+16,y+13);g.lineTo(x+29,y);g.stroke()}const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;return t})();
const wool=(rx,ry)=>{const t=knit.clone();t.repeat.set(rx,ry);t.needsUpdate=true;return new T.MeshPhysicalMaterial({color:'#ef7a60',roughness:.95,bumpMap:t,bumpScale:1.6,sheen:.4,sheenColor:C('#ffd9c9'),sheenRoughness:.6})};
const skin=new T.MeshPhysicalMaterial({color:'#b8774e',roughness:.58,sheen:.35,sheenColor:C('#ff9d78'),sheenRoughness:.5}),dark=new T.MeshStandardMaterial({color:'#2a1712',roughness:.75}),lipM=new T.MeshStandardMaterial({color:'#7d3b30',roughness:.6});
const add=(p,g,m,x=0,y=0,z=0,sh=true)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=sh;p.add(o);return o};
const ball=(r,n=40)=>new T.SphereGeometry(r,n,n*.75|0);

// ---- body: P walks through the scene, U bends at the hips
const P=new T.Group(),U=new T.Group(),I=new T.Group();P.scale.setScalar(.5);S.add(P);P.add(U);U.position.y=-.7;U.add(I);I.position.y=.7;
const body=new T.Group();I.add(body);
{const pts=[[0,-.8],[.5,-.8],[.56,-.74],[.565,-.6],[.6,-.1],[.655,.3],[.66,.5],[.61,.68],[.47,.81],[.3,.885],[.2,.91]].map(p=>new T.Vector2(...p));
 const g=new T.LatheGeometry(new T.SplineCurve(pts).getPoints(60),72);g.scale(1,1,.66);add(body,g,wool(26,18));
 const col=add(body,new T.TorusGeometry(.205,.062,20,48),wool(26,3),0,.915,.005);col.rotation.x=Math.PI/2-.12;col.scale.y=.9;
 add(body,new T.CylinderGeometry(.155,.18,.42,32),skin,0,1.03,0)}

// ---- head
const head=new T.Group();head.position.set(0,1.18,.02);I.add(head);
const HY=.42;{const g=ball(.46,64),A=g.attributes.position;for(let i=0;i<A.count;i++){let x=A.getX(i)/.46,y=A.getY(i)/.46,z=A.getZ(i)/.46;const d=Math.max(0,-y);x*=.93-.2*d**1.6;z*=.95-.1*d**2;if(z>0)z+=.05*d;A.setXYZ(i,x*.46,y*.46*1.1,z*.46)}g.computeVertexNormals();add(head,g,skin,0,HY,0)}
for(const s of[-1,1]){const e=add(head,ball(.09,24),skin,s*.425,HY-.04,-.02);e.scale.set(.5,1,.75)}
{const n=add(head,ball(.062,28),skin,0,HY-.075,.462);n.scale.set(.95,.85,.95);const b=add(head,ball(.05,24),skin,0,HY+.0,.435,false);b.scale.set(.62,1.7,.6)}
// curly hair
{let sd=11;const rnd=()=>(sd=sd*16807%2147483647)/2147483647,pos=[];for(let i=0;i<420;i++){const y=1-(i+.5)/420*1.55,a=i*2.39996,r=Math.sqrt(Math.max(0,1-y*y)),x=Math.cos(a)*r,z=Math.sin(a)*r;if(z>.12&&y<.62+.12*Math.sin(x*7)||z>-.18&&y<.1&&Math.abs(x)>.5&&y<-.05||y<-.5)continue;pos.push([x*.465,HY+.03+y*.51,z*.455])}
 const h=new T.InstancedMesh(ball(1,14),dark,pos.length),m=new T.Matrix4();pos.forEach((p,i)=>{const s=.072+rnd()*.05;m.compose(V(p[0]+(rnd()-.5)*.05,p[1]+(rnd()-.5)*.05+.02,p[2]+(rnd()-.5)*.05),new T.Quaternion(),V(s,s,s));h.setMatrixAt(i,m)});h.castShadow=h.receiveShadow=true;head.add(h);add(head,ball(.47,40),dark,0,HY+.05,-.055)}
// eyes, brows, mouth
const white=new T.MeshPhysicalMaterial({color:'#fffaf2',roughness:.25,clearcoat:.6}),iris=new T.MeshPhysicalMaterial({color:'#2b1a12',roughness:.12,clearcoat:1}),glint=new T.MeshBasicMaterial({color:'#fff'});
const eyes=[-1,1].map(s=>{const g=new T.Group();g.position.set(s*.155,HY+.045,.385);g.rotation.y=s*.2;head.add(g);const w=add(g,ball(.083,32),white,0,0,0,false);w.scale.set(.92,1.12,.6);const p=new T.Group();g.add(p);const ir=add(p,ball(.047,28),iris,0,0,.032,false);ir.scale.z=.5;add(p,ball(.012,12),glint,.016,.02,.054,false);
 const lid=add(g,new T.SphereGeometry(.09,32,16,0,Math.PI*2,0,Math.PI/2),skin,0,0,0,false);lid.scale.set(.95,1.13,.68);const low=add(g,new T.SphereGeometry(.0885,32,16,0,Math.PI*2,0,Math.PI/2),skin,0,0,0,false);low.scale.copy(lid.scale);return{g,p,lid,low}});
const brows=[-1,1].map(s=>{const c=new T.QuadraticBezierCurve3(V(-.085,-.012,0),V(0,.03,.022),V(.085,-.012,0)),b=add(head,new T.TubeGeometry(c,16,.0185,10),dark,s*.16,HY+.19,.425,false);b.rotation.y=s*.3;return b});
const mouth=add(head,new T.BufferGeometry(),lipM,0,0,0,false);let mk='';
const setMouth=(smile,skew,w)=>{const k=[smile,skew,w].map(v=>v.toFixed(2)).join();if(k===mk)return;mk=k;const p=[];for(let i=0;i<=8;i++){const u=i/4-1,x=u*w;p.push(V(x+skew*.03,HY-.225+smile*.05*(u*u-.35)+skew*.02*Math.sin(u*3.4),.437-x*x*1.15-(smile*.01)))}mouth.geometry.dispose();mouth.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(p),24,.0135,8)};

// ---- arms: shoulder and wrist drive the elbow
const L1=.68,L2=.62,capG=(r1,r2,l)=>{const g=new T.CylinderGeometry(r2,r1,l,28,1);g.translate(0,l/2,0);return g},up=V(0,1,0),sleeve=wool(9,10);
const arm=s=>{const a=new T.Group();I.add(a);const u=add(a,capG(.165,.135,L1),sleeve),f=add(a,capG(.135,.098,L2),sleeve),sh=add(a,ball(.168,32),sleeve),el=add(a,ball(.136,32),sleeve),cuff=add(a,new T.TorusGeometry(.082,.03,14,32),sleeve),h=new T.Group();a.add(h);
 const palm=add(h,ball(.1,28),skin,0,.1,0);palm.scale.set(.88,1.08,.5);
 const fingers=[-.063,-.022,.02,.06].map((x,i)=>{const k=new T.Group();k.position.set(x,.175,0);k.rotation.z=-x*2.2;h.add(k);const l=[.075,.095,.09,.07][i];add(k,new T.CapsuleGeometry(.0225,l,6,14),skin,0,l/2,0);const t=new T.Group();t.position.y=l;k.add(t);add(t,new T.CapsuleGeometry(.021,l*.7,6,14),skin,0,l*.35,0);return[k,t]});
 const th=add(h,new T.CapsuleGeometry(.026,.09,6,14),skin,-s*.095,.115,.02);th.rotation.z=s*.75;
 return{s,u,f,sh,el,cuff,h,fingers,place(A,W,pole,dir,face,curl){const d=V().subVectors(W,A),len=Math.min(d.length(),L1+L2-.01);d.normalize();const x=(L1*L1-L2*L2+len*len)/(2*len),y=Math.sqrt(Math.max(0,L1*L1-x*x)),n=pole.clone().addScaledVector(d,-pole.dot(d)).normalize(),E=A.clone().addScaledVector(d,x).addScaledVector(n,y),wr=A.clone().addScaledVector(d,len),fd=V().subVectors(wr,E).normalize();
  sh.position.copy(A);u.position.copy(A);u.quaternion.setFromUnitVectors(up,V().subVectors(E,A).normalize());el.position.copy(E);f.position.copy(E);f.quaternion.setFromUnitVectors(up,fd);cuff.position.copy(wr);cuff.quaternion.setFromUnitVectors(V(0,0,1),fd);
  h.position.copy(wr);const Y=dir.clone().normalize(),X=V().crossVectors(Y,face).normalize(),Z=V().crossVectors(X,Y);h.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(X,Y,Z));fingers.forEach(([k,t],i)=>{k.rotation.x=curl;t.rotation.x=curl*1.25})}}};
const rA=arm(-1),lA=arm(1);

// ---- legs
const denim=new T.MeshPhysicalMaterial({color:'#2b3b63',roughness:.9,sheen:.3,sheenColor:C('#8fa6d8')}),shoe=new T.MeshStandardMaterial({color:'#fff3df',roughness:.6}),soleM=new T.MeshStandardMaterial({color:'#ffb52e',roughness:.7}),G1=.65,G2=.65;
{const h=add(P,ball(.5,36),denim,0,-.8,0);h.scale.set(.98,.34,.56)}
const legs=[-1,1].map(s=>{const t=add(P,capG(.225,.165,G1),denim),k=add(P,ball(.166,28),denim),c=add(P,capG(.165,.135,G2),denim),f=new T.Group();P.add(f);const b=add(f,ball(.16,28),shoe,0,.02,.1);b.scale.set(.85,.62,1.55);const o=add(f,ball(.165,28),soleM,0,-.055,.1);o.scale.set(.88,.32,1.6);
 return{s,place(z,y,roll){const A=V(s*.235,-.8,0),W=V(s*.215,-2.02+y,z),d=V().subVectors(W,A),len=Math.min(d.length(),G1+G2-.004);d.normalize();const x=len/2,q=Math.sqrt(Math.max(0,G1*G1-x*x)),n=V(0,0,1).addScaledVector(d,-d.z).normalize(),E=A.clone().addScaledVector(d,x).addScaledVector(n,q),w=A.clone().addScaledVector(d,len);
  t.position.copy(A);t.quaternion.setFromUnitVectors(up,V().subVectors(E,A).normalize());k.position.copy(E);c.position.copy(E);c.quaternion.setFromUnitVectors(up,V().subVectors(w,E).normalize());f.position.copy(w);f.rotation.x=roll}}});

// ---- the clinic
const plain=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.9,...o}),FZ=-1.6,DX=1.05,WX=-1.15;
const block=(w,h,d,m,x,y,z,p=S)=>add(p,new T.BoxGeometry(w,h,d),m,x,y,z);
const plaster=plain('#f7cdb8'),trim=plain('#fff6ea',{roughness:.6}),teal=plain('#17605f',{roughness:.5}),brass=new T.MeshStandardMaterial({color:'#d9a441',metalness:.85,roughness:.3});
const arch=(g,x,w,y0,y1)=>{g.moveTo(x-w/2,y0);g.lineTo(x+w/2,y0);g.lineTo(x+w/2,y1);g.absarc(x,y1,w/2,0,Math.PI,false);g.lineTo(x-w/2,y0);return g};
const ext=(sh,d,m,x,y,z,p=S)=>add(p,new T.ExtrudeGeometry(sh,{depth:d,bevelEnabled:false,curveSegments:40}),m,x,y,z);
const DW=1.5,DH=2.1,WW=1.95,W0=.75,W1=2.0;
{const f=new T.Shape([[-2.75,0],[2.35,0],[2.35,4.25],[-2.75,4.25]].map(a=>new T.Vector2(...a)));f.holes.push(arch(new T.Path(),DX,DW,.001,DH),arch(new T.Path(),WX,WW,W0,W1));ext(f,.24,plaster,0,0,FZ-.24);
 for(const[x,w,a,b]of[[DX,DW,0,DH],[WX,WW,W0,W1]]){const q=new T.Shape(),o=w/2+.12;q.moveTo(x+o,a);q.lineTo(x+o,b);q.absarc(x,b,o,0,Math.PI,false);q.lineTo(x-o,a);q.lineTo(x-w/2,a);q.lineTo(x-w/2,b);q.absarc(x,b,w/2,Math.PI,0,true);q.lineTo(x+w/2,a);q.closePath();ext(q,.09,trim,0,0,FZ-.02)}
 block(2.35,.1,.3,trim,WX,W0-.03,FZ+.08);block(.05,W1+WW/2-W0,.05,trim,WX,(W0+W1+WW/2)/2,FZ-.1);block(WW,.05,.05,trim,WX,W1,FZ-.1);
 block(5.4,.16,.5,trim,-.2,4.3,FZ-.08);block(.24,4.2,3.2,plaster,-2.63,2.1,FZ-1.8);block(.24,4.2,3.2,plaster,2.23,2.1,FZ-1.8);block(5.1,.12,3.3,plaster,-.2,4.2,FZ-1.75);
 block(1.9,.07,.75,trim,DX,.0,FZ+.3);
 // window box
 block(1.8,.2,.26,teal,WX,.55,FZ+.2)}
const inner=new T.MeshBasicMaterial({color:'#ffd9a0'}),back=block(4.8,4.1,.05,inner,-.2,2.05,FZ-3.1);back.castShadow=false;
const inL=new T.PointLight('#ffcf8f',9,8,1.4);inL.position.set(-.3,3,FZ-1.1);S.add(inL);
{const l=new T.MeshBasicMaterial({color:'#fff7e4'});add(S,ball(.17,24),l,WX-.45,2.55,FZ-2.2,false);block(.012,1.7,.012,teal,WX-.45,3.45,FZ-2.2);
 const c=new T.Group();c.position.set(WX-.55,0,FZ-2.3);S.add(c);const m=plain('#f7b23c');const b=add(c,new T.CapsuleGeometry(.3,.45,8,20),m,0,1.05,0);b.scale.z=.5}
const door=new T.Group();door.position.set(DX+DW/2,0,FZ-.16);S.add(door);{const q=arch(new T.Shape(),-DW/2,DW-.02,.03,DH);ext(q,.07,teal,0,0,0,door);const w=arch(new T.Shape(),-DW/2,DW-.5,1.35,DH);ext(w,.012,new T.MeshStandardMaterial({color:'#ffe2ad',emissive:'#ffc873',emissiveIntensity:.55,roughness:.3}),0,0,.066,door);add(door,ball(.05,20),brass,-DW+.17,1.12,.11)}
let redraw=()=>{};
const signC=document.createElement('canvas');signC.width=1536;signC.height=224;const signT=new T.CanvasTexture(signC);signT.colorSpace=T.SRGBColorSpace;signT.anisotropy=8;
const drawSign=()=>{const g=signC.getContext('2d');g.clearRect(0,0,1536,224);g.fillStyle='#0f4a4c';g.font='150px "Young Serif",Georgia,serif';g.textAlign='center';g.textBaseline='middle';g.fillText('Nirai Mind Clinic',768,118,1500);signT.needsUpdate=true;redraw()};
{const m=add(S,new T.PlaneGeometry(3.9,.57),new T.MeshStandardMaterial({map:signT,transparent:true,roughness:.8}),-.2,3.63,FZ+.012,false);m.receiveShadow=true}

// ---- ground, trees, sky
const ground=add(S,new T.PlaneGeometry(80,60),plain('#2c7d78'),0,-.001,0);ground.rotation.x=-Math.PI/2;ground.castShadow=false;
{const sh=new T.Shape();sh.moveTo(DX-.75,FZ);sh.bezierCurveTo(DX-.8,1.5,-.9,3.5,-1.3,10);sh.lineTo(1.7,10);sh.bezierCurveTo(1.7,4,DX+.85,2,DX+.75,FZ);const g=new T.ShapeGeometry(sh,40);const a=g.attributes.position;for(let i=0;i<a.count;i++)a.setXYZ(i,a.getX(i),.004,a.getY(i));g.computeVertexNormals();const m=plain('#f3dcc0',{side:T.DoubleSide});add(S,g,m).castShadow=false}
const leafA=plain('#3f9270'),leafB=plain('#5aa97e'),bark=plain('#7a4a2e');
for(const[x,z,h]of[[3.35,-2.2,1.35],[4.6,-4,1.6],[-3.9,-5.4,1.05],[-9.6,-8,1.3],[-7.6,-10,1.2]]){add(S,new T.CylinderGeometry(.06,.1,h*1.5,14),bark,x,h*.7,z);[[0,0,0,.72],[-.42,-.22,.12,.5],[.45,-.16,.1,.54],[.1,.45,-.05,.52]].forEach(([a,b,c,q],i)=>add(S,ball(q*h*.72,28),i%2?leafB:leafA,x+a*h*.8,h*1.85+b*h*.8,z+c))}
for(let i=0;i<9;i++)add(S,ball(.13+.04*(i%3),18),[leafA,leafB,soleM][i%3],WX-.75+i*.19,.7+.03*(i%2),FZ+.2);
for(const[x,q]of[[2.15,.32],[2.5,.24],[-2.6,.34],[-3,.25]])add(S,ball(q,24),leafB,x,q*.7,FZ+.35);
const dawn=add(S,new T.CircleGeometry(1.25,56),new T.MeshBasicMaterial({color:'#ffb52e',fog:false}),-6.1,0,-14,false);
const halo=add(S,new T.CircleGeometry(2,56),new T.MeshBasicMaterial({color:'#ffcf87',transparent:true,opacity:.25,fog:false}),-6.1,0,-14.1,false);
const cloudM=new T.MeshStandardMaterial({color:'#8fa3ab',roughness:1,fog:false}),clouds=[[-1.9,5,-5,1.05,-1],[1.5,5.35,-4.2,1.2,1],[4.3,4.6,-6,1.1,1],[-5,5.6,-7,1.3,-1]].map(([x,y,z,q,d])=>{const g=new T.Group();[[0,0,.6],[-.62,-.12,.42],[.62,-.1,.45],[.24,.26,.46],[-1.05,-.2,.26],[1.08,-.2,.28]].forEach(([a,b,c])=>{const m=add(g,ball(c,26),cloudM,a,b,0,false);m.scale.z=.7});g.scale.setScalar(q);g.position.set(x,y,z);S.add(g);return{g,x,y,d}});
const nR=small?130:240,rp=new Float32Array(nR*6),rb=Array.from({length:nR},(_,i)=>[((i*.618)%1)*11-5.5,((i*.377)%1)*6,3.6-((i*.271)%1)*7]),rainM=new T.LineBasicMaterial({color:'#cfe0e6',transparent:true}),rain=new T.LineSegments(new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(rp,3)),rainM);rain.frustumCulled=false;S.add(rain);
const skyA=C('#2b4a54'),skyB=C('#1f7c7b'),cA=C('#7f939c'),cB=C('#ffe9da'),lA0=C('#c9d8e2'),lB0=C('#fff0db');S.background=skyA.clone();S.fog=new T.Fog(skyA.clone(),13,26);

// ---- the route, keyed to scroll: progress, x, z, facing
const TAU=Math.PI*2,KEYS=[[0,.1,5.1,-.12],[.1,.1,5.1,-.12],[.155,.1,5.1,Math.PI-.14],[.37,DX,-1.7,Math.PI-.14],[.41,DX,-2.65,Math.PI],[.44,DX,-2.75,Math.PI*1.5],[.49,WX+.44,-2.8,Math.PI*1.5],[.52,WX+.44,-2.8,TAU],[.64,WX+.44,-2.8,TAU],[.665,WX+.44,-2.8,TAU+Math.PI/2],[.71,DX,-2.75,TAU+Math.PI/2],[.735,DX,-2.65,TAU],[.93,.15,5.1,TAU-.12],[1,.15,5.1,TAU-.02]];
{let d=0;KEYS.forEach((k,i)=>{if(i)d+=Math.hypot(k[1]-KEYS[i-1][1],k[2]-KEYS[i-1][2]);k[4]=d})}
const route=q=>{let i=1;while(i<KEYS.length-1&&q>KEYS[i][0])i++;const a=KEYS[i-1],b=KEYS[i],t=cl((q-a[0])/(b[0]-a[0])),e=t*t*(3-2*t);return{x:lerp(a[1],b[1],t),z:lerp(a[2],b[2],t),ry:lerp(a[3],b[3],e),d:lerp(a[4],b[4],t),go:b[4]-a[4]>.2}};

// ---- the thread of thought: a tangle that opens into one calm spiral
const N=small?260:380,K=7,tp=new Float32Array(N*K*3),tn=new Float32Array(N*K*3),tg=new T.BufferGeometry();tg.setAttribute('position',new T.BufferAttribute(tp,3));tg.setAttribute('normal',new T.BufferAttribute(tn,3));
{const ix=[];for(let i=0;i<N-1;i++)for(let k=0;k<K;k++){const a=i*K+k,b=i*K+(k+1)%K;ix.push(a,b,a+K,b,b+K,a+K)}tg.setIndex(ix)}
const thM=new T.MeshStandardMaterial({color:'#ffe9c9',roughness:.55,transparent:true}),thread=add(I,tg,thM);thread.frustumCulled=false;
const knot=[],calm=[];for(let i=0;i<N;i++){const u=i/(N-1),a=u*Math.PI*2;knot.push(V(Math.sin(a*7+.4)*.62+Math.sin(a*17)*.17,Math.sin(a*9+1.3)*.33+Math.cos(a*13)*.11,Math.cos(a*8)*.42+Math.sin(a*19)*.1));const t=u*Math.PI*7,r=.06+.5*u;calm.push(V(Math.cos(t)*r,Math.sin(t)*r,-.1))}
const pts=calm.map(()=>V()),q1=V(),q2=V(),nn=V(),bb=V();

// ---- question marks
const qs=[[-.92,2.2,-.1,.3,'#ffb52e'],[.98,2.42,-.25,.36,'#ffb52e'],[1.12,1.55,.1,.2,'#ffdccb']].map(([x,y,z,s,c],i)=>{const g=new T.Group(),m=new T.MeshPhysicalMaterial({color:c,roughness:.35,clearcoat:.5}),p=[];for(let k=0;k<=14;k++){const a=Math.PI*(1.02-k/14*1.42);p.push(V(Math.cos(a)*.3,.42+Math.sin(a)*.3,0))}p.push(V(.05,.06,0),V(0,-.14,0));add(g,new T.TubeGeometry(new T.CatmullRomCurve3(p),60,.085,16),m);add(g,ball(.085,20),m,p[0].x,p[0].y);add(g,ball(.085,20),m,0,-.14);add(g,ball(.108,24),m,0,-.42);g.position.set(x,y,z);I.add(g);return{g,x,y,s,i}});

// ---- moods change the thought and the face
const MOOD={tangled:{c:'#ffe9c9',sp:.35,sag:0,op:1,wide:1,lid:.14,dart:1,slump:0},heavy:{c:'#9fb4c4',sp:.12,sag:.2,op:1,wide:.9,lid:.36,dart:.35,slump:1},foggy:{c:'#dfe8e4',sp:.1,sag:0,op:.42,wide:1.3,lid:.42,dart:.25,slump:.35},racing:{c:'#ffb52e',sp:1.5,sag:0,op:1,wide:1.12,lid:0,dart:2.1,slump:0}};
for(const k in MOOD)MOOD[k].c=C(MOOD[k].c);
let mood='tangled';const cur={...MOOD.tangled,c:MOOD.tangled.c.clone()};document.addEventListener('mood',e=>{if(MOOD[e.detail]){mood=e.detail;go()}});
const lerp=(a,b,t)=>a+(b-a)*t,cl=(t,a=0,b=1)=>Math.max(a,Math.min(b,t)),sm=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)};

const size=()=>{const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;const tall=w/h<1;R.setPixelRatio(Math.min(devicePixelRatio,small?1.5:1.75));R.setSize(w,h,false);cam.aspect=w/h;const flat=O&&innerWidth<=860;size.z=tall?12.6:9.5;cam.fov=tall?34:28;tall?cam.setViewOffset(w,h,0,-h*.13,w,h):flat?cam.clearViewOffset():cam.setViewOffset(w,h,-w*.2,0,w,h);cam.updateProjectionMatrix();if(still)go()};
document.fonts.load('150px "Young Serif"').then(drawSign,drawSign);drawSign();
let act=0,prog=0,p=0,mx=0,my=0,hx=0,hy=0,time=1.2,last=0,seen=true,raf=0,spin=0;
const caps=[...document.querySelectorAll('[data-cap]')].map(e=>[e,...e.dataset.cap.split(',').map(Number)]);
if(O){prog=p=O.p;mood=O.mood||mood}
const read=()=>{if(still||O)return;const r=hero.getBoundingClientRect(),st=host.parentElement;hero.classList.toggle('go',r.top<0);prog=cl((parseFloat(getComputedStyle(st).top)-r.top)/Math.max(1,r.height-st.offsetHeight));
 for(const[e,a,b]of caps){const o=Math.min(a<=0?1:cl((prog-a)/.06),b>=1?1:cl((b-prog)/.06));e.style.opacity=o;e.style.translate=`0 ${(1-o)*(prog<(a+b)/2?28:-28)}px`;e.inert=o<.4}};
if(matchMedia('(pointer:fine)').matches)addEventListener('pointermove',e=>{mx=e.clientX/innerWidth*2-1.4;my=e.clientY/innerHeight*2-1},{passive:true});

const frame=now=>{raf=0;const dt=Math.min(.05,(now-last)/1000||.016);last=now;if(!still)time+=dt;const t=time,k=1-Math.exp(-dt*6),m=MOOD[O?.swing?(Math.sin(time*.4)>0?'racing':'heavy'):mood];const p0=p;p+=cl((prog-p)*k,-dt*.3,dt*.3);const W0_=route(p),moving=W0_.go&&Math.abs(p-p0)>dt*.004;act=still?0:lerp(act,moving?1:0,1-Math.exp(-dt*9));hx+=(mx-hx)*dt*2;hy+=(my-hy)*dt*2;
 const kk=still?1:1-Math.exp(-dt*3);for(const x in m)x==='c'?cur.c.lerp(m.c,kk):cur[x]=lerp(cur[x],m[x],kk);
 const think=O?.think??sm(.5,.53,p)*(1-sm(.56,.61,p)),ok=sm(.55,.65,p),conf=1-ok,walk=O?.hang??sm(.1,.15,p)*(1-sm(.5,.53,p))+sm(.63,.66,p)*(1-sm(.9,.96,p));
 // breathing, posture
 const br=Math.sin(t*1.7),sl=Math.max(cur.slump*.8,.3+walk*.7)*conf;body.scale.set(1+br*.006,1,1+br*.014);body.rotation.z=Math.sin(t*.55)*.018*conf;body.rotation.x=sl*.05;
 // walk cycle, tied to distance so feet stay planted
 const w=W0_,A=lerp(.34,.46,ok),ph=w.d/(4*A*.5),sw=Math.sin(ph*TAU);let bob=0;
 legs.forEach(l=>{const f=((ph+(l.s>0?.5:0))%1+1)%1,z=f<.5?A-4*A*f:-A+2*A*sm(0,1,(f-.5)*2),y=f<.5?0:Math.sin((f-.5)*TAU)*lerp(.15,.26,ok);l.place(z*act,y*act,f<.5?0:lerp(.45,-.25,(f-.5)*2)*act)});
 bob=act*(Math.abs(Math.cos(ph*TAU))*-.07)-sl*.02+ok*act*.03;P.position.set(w.x,1.075+bob*.5,w.z);P.rotation.y=w.ry;U.rotation.set(sl*.17-ok*.015+act*ok*.03,Math.cos(ph*TAU)*.09*act,sw*.02*act);
 // head: puzzled tilts from side to side, held for a beat
 const tilt=Math.tanh(Math.sin(t*.95)*2.6),shake=Math.sin(t*5.2)*Math.max(0,Math.sin(t*.47)-.72)*.5;
 head.rotation.set(lerp(.02+sl*.2-think*.2+Math.sin(t*.8)*.025,-.03+br*.008,ok)+hy*.08,lerp((tilt*.13+shake)*(1-walk*.8),.02,ok)-think*.08+hx*.16*(1-walk),lerp((tilt*.15+.04)*(1-walk*.7),-.05+Math.sin(t*.6)*.015,ok),'YXZ');head.position.y=1.18+br*.007-sl*.05;
 // gaze and blink
 const bl=t%3.7,blink=bl<.16?Math.sin(bl/.16*Math.PI):0,ds=cur.dart,gx=conf*(Math.tanh(Math.sin(t*1.25*ds+1)*4)*.026)*(1-think)+hx*.012,gy=conf*(.014+.012*Math.sin(t*.9*ds))+think*.014;
 eyes.forEach(({p:pp,lid,low},i)=>{pp.position.set(gx,gy,0);const o=cl(cur.lid*conf+.1*ok+(i?0:.1*conf)+blink);lid.rotation.x=lerp(-1.05,.36,o);low.rotation.x=Math.PI-lerp(-.98,-.36+.2,ok*.55+blink*.5)});
 brows.forEach((b,i)=>{const s=i?1:-1;b.position.y=HY+.19+conf*(i?.052+.014*Math.sin(t*1.9):-.012)+ok*.012+think*.01;b.rotation.z=conf*(i?-.2:-.26)*(1-sl)+sl*(-s*.32)+ok*s*-.05});
 setMouth(lerp(-.75+.25*Math.sin(t*.95),1.45,ok),conf*(.9+.5*Math.sin(t*.7)),lerp(.075,.12,ok));
 // arms: scratch the head, rest the chin, then settle
 const sc=Math.sin(t*9)*(.5+.5*Math.sin(t*.9)>.25?1:.15),hp=V(.0,0,0),sy=.62-sl*.04+br*.006;
 const scratch=V(-.5,1.63+sc*.028,.2+sc*.018).applyAxisAngle(V(0,0,1),0).add(V(-head.rotation.z*.35,head.rotation.z*.12,0)),chin=V(-.2,.86+Math.sin(t*1.4)*.01,.56),rest=V(-.12,.18+br*.008,.56);
 let W=scratch.clone().lerp(chin,think).lerp(rest,ok);const hang=s=>V(s*(.7+.02*ok),-.5+Math.abs(sw)*.05*act,.1-sl*.02+s*-Math.cos(ph*TAU)*-1*act*lerp(.16,.42,ok));
 W.z+=Math.sin(walk*Math.PI)*.3;W.lerp(hang(-1),walk);
 const dir=V(.42,.86,-.08).lerp(V(.35,.9,.02),think).lerp(V(.95,.22,-.06),ok),face=V(.75,-.3,-.45).lerp(V(.1,.1,-1),think).lerp(V(0,0,-1),ok);
 dir.lerp(V(-.05,-1,.12),walk);face.lerp(V(-1,0,0),walk);rA.place(V(-.56,sy,0),W,V(-1,-.35-think*.9,.15).lerp(V(-1,-.9,.1),ok).lerp(V(-.35,0,-1),walk),dir,face.multiplyScalar(-1),lerp(lerp(lerp(.32+sc*.22,1.0,think),.12,ok),.3,walk));
 const lw=V(.02+think*.05,-.02+br*.008,.52).lerp(hang(1),Math.max(walk,ok));const lh=Math.max(walk,ok);
 lA.place(V(.56,sy,0),lw,V(1,-.8,0).lerp(V(.35,0,-1),lh),V(-.98,.16,.02).lerp(V(.05,-1,.12),lh),V(0,0,1).lerp(V(-1,0,0),lh),lerp(.45,.3,lh));
 // thread
 spin+=dt*cur.sp*conf;const open=sm(.5,.66,p),cy=2.42-cur.sag*conf+Math.sin(t*1.1)*.025,cs=Math.cos(spin),sn=Math.sin(spin),jit=conf*.035*cur.sp;
 for(let i=0;i<N;i++){const a=knot[i],b=calm[i],u=i/N,o=sm(0,1,cl(open*1.5-u*.5)),w=cur.wide*(1+.04*Math.sin(t*1.6+u*9)),x=(a.x*cs+a.z*sn)*w,z=(a.z*cs-a.x*sn)*w,y=a.y*w+jit*Math.sin(t*9+u*60);pts[i].set(lerp(x,b.x,o),lerp(y,b.y+.03*Math.sin(t+u*8),o)+cy+ok*.08,lerp(z-.05,b.z,o))}
 nn.set(0,0,1);const r=.0235;for(let i=0;i<N;i++){q1.subVectors(pts[Math.min(N-1,i+1)],pts[Math.max(0,i-1)]).normalize();nn.addScaledVector(q1,-nn.dot(q1)).normalize();bb.crossVectors(q1,nn);for(let j=0;j<K;j++){const a=j/K*6.2832,c=Math.cos(a),s=Math.sin(a),o=(i*K+j)*3,rr=i===0||i===N-1?.001:r;for(let d=0;d<3;d++){const e='xyz'[d],v=nn[e]*c+bb[e]*s;tn[o+d]=v;tp[o+d]=pts[i][e]+v*rr}}}
 tg.attributes.position.needsUpdate=tg.attributes.normal.needsUpdate=true;thM.color.copy(cur.c).lerp(q0,ok);thM.opacity=lerp(cur.op,1,ok);
 const qv=1-sm(.05,.13,p);qs.forEach(({g,x,y,s,i})=>{g.visible=qv>.01;g.scale.setScalar(s*Math.max(.001,qv)*(1+.05*Math.sin(t*2+i*2)));g.position.set(x,y+Math.sin(t*1.3+i*2.1)*.07+(1-qv)*.5,g.position.z);g.rotation.set(0,Math.sin(t*.9+i)*.5,[.22,-.2,-.1][i]+Math.sin(t*1.1+i)*.08)});
 // the building, weather and light
 door.rotation.y=-1.75*Math.max(sm(.3,.345,p)*(1-sm(.41,.445,p)),sm(.69,.735,p)*(1-sm(.83,.89,p)));
 const day=O?.day??(O?.night?0:sm(.5,.74,p));S.background.copy(skyA).lerp(skyB,day);S.fog.color.copy(S.background);cloudM.color.copy(cA).lerp(cB,day);sun.intensity=lerp(1.15,3.1,day);sun.color.copy(lA0).lerp(lB0,day);rim.intensity=lerp(.8,2.2,day);S.environmentIntensity=lerp(.42,.62,day);
 if(O?.night){S.background.copy(nightC);S.fog.color.copy(nightC);sun.intensity=.75;sun.color.set('#b4c8ff');rim.intensity=1.1;cloudM.color.set('#3a4a6e');S.environmentIntensity=.3}
 dawn.position.y=halo.position.y=O?.night?5.6:lerp(-1.5,5.6,day);halo.scale.setScalar(1+.04*Math.sin(t));clouds.forEach(({g,x,y,d},i)=>g.position.set(x+d*day*2.6+Math.sin(t*.25+i)*.16,y+day*.35,g.position.z));
 rain.visible=day<.98&&!O?.night;rainM.opacity=.42*(1-day);if(rain.visible){for(let i=0;i<nR;i++){const b=rb[i],y=((b[1]-t*5)%6+6)%6;if(b[2]<FZ+.2&&Math.abs(b[0])<2.8){rp.fill(-9,i*6,i*6+6);continue}rp[i*6]=rp[i*6+3]=b[0];rp[i*6+1]=y;rp[i*6+4]=y+.2;rp[i*6+2]=rp[i*6+5]=b[2]}rain.geometry.attributes.position.needsUpdate=true}
 cam.position.set(hx*.3,1.62-hy*.1,size.z);cam.lookAt(0,1.6,0);R.render(S,cam);
 if(!root.classList.contains('ready3d'))root.classList.add('ready3d');
 if(!still&&seen&&!document.hidden)raf=requestAnimationFrame(frame)};
const q0=C('#ffb52e'),nightC=C('#16234a');if(O?.night){dawn.material.color.set('#fff3d6');halo.material.color.set('#9fb4ee')}
const go=()=>{if(!raf&&seen&&!document.hidden){last=performance.now();raf=requestAnimationFrame(frame)}};
redraw=()=>{if(still)go()};
new ResizeObserver(()=>{size();read()}).observe(host);size();addEventListener('scroll',read,{passive:true});read();
new IntersectionObserver(e=>{seen=e[0].isIntersecting;go()}).observe(host);document.addEventListener('visibilitychange',go);R.domElement.addEventListener('webglcontextlost',fail);go();
}).catch(e=>{console.warn('3D view unavailable, showing the still picture instead.',e);fail()});
})();
