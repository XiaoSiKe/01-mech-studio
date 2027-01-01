'use strict';
const $=s=>document.querySelector(s),el=(tag,into,str,cb)=>{let e=document.createElement(tag);into.appendChild(e);if(str!==undefined)e.textContent=str;if(cb)e.onclick=cb;return e};
const stage=$('#stage'),groups=Object.keys(D.groups),motion=Object.keys(D.drives),flow=D.flow||groups.filter(g=>D.parts.some(p=>p.group===g&&p.drive)),V=(...a)=>new T.Vector3(...a),vec=v=>V(...v),axis=a=>({x:V(1,0,0),y:V(0,1,0),z:V(0,0,1)})[a];
let mode='base',selected='',pick=null,play=!!motion.length,tour=false,trial=false,index=0,sp=0,spread=0,tm=0,elapsed=0,clock=0,tourTime=0,shift=0,highlight='',autoStep=-1;
const stageNames={base:'整机运行',flow:'动力透视',explode:'爆炸视图',test:'间隙检查'};
if(!motion.length)stageNames.base='整机结构';if(!flow.length)delete stageNames.flow;
if(!D.checks.length)delete stageNames.test;
const title=s=>document.title=s;title(D.title+' · '+D.code);$('h1').textContent=D.title;
$('#sub').textContent=D.subtitle;$('#code').textContent=D.code+'   /   REV. '+D.rev;
$('#total').textContent=groups.length+' 组 · '+D.parts.length+' 件';
$('#foot').textContent=(motion.length?'演示速度为实际运动的 '+(D.slow<1?'1/'+(1/D.slow).toFixed(1).replace(/\.0$/,''):D.slow+' 倍')+'。':'')+(D.disclaimer||'概念模型，未作实机验证。');
D.facts.forEach(([k,v])=>{const div=el('div',$('#stats'));el('span',div,k);el('b',div,v)});
const tabs={},rows={},counts={};
for(const [k,v] of Object.entries(stageNames))tabs[k]=el('button',$('#modes'),v,()=>choose(k));
groups.forEach((g,i)=>{
 const b=rows[g]=el('button',$('#parts'),'',()=>focusPart(g));el('i',b,(i+1+'').padStart(2,'0'));el('span',b,D.groups[g].name);
 counts[g]=D.parts.filter(p=>p.group===g).length;el('small',b,counts[g]);
});
const period=motion.length?60/Math.min(...Object.values(D.drives).map(m=>Math.abs(m.rpm||m.cpm||1)))/D.slow:1;
function playing(on){
 play=on;const b=$('#play');b.innerHTML='<svg viewBox="0 0 24 24" fill="none">'+(play?'<path d="M8 5v14M16 5v14" stroke-width="3.5"/>':'<path d="M7 4 20 12 7 20Z" fill="currentColor"/>')+'</svg>';
 b.title=play?'暂停':'播放';b.setAttribute('aria-label',b.title)
}
function stopTour(){tour=false;$('#tour').classList.remove('active');$('#tour span').textContent='自动讲解'}
function focusPart(g,p=null){
 stopTour();if(mode==='test'||mode==='flow')choose('base');
 selected=selected===g&&!p?'':g;pick=p;refresh();
}
function meets(ck,v){return {'>':v>ck.limit,'>=':v>=ck.limit,'<':v<ck.limit,'<=':v<=ck.limit}[ck.rule]}
function refresh(){
 for(const k in rows)rows[k].classList.toggle('on',selected===k);
 for(const k in tabs)tabs[k].classList.toggle('on',mode===k);
 let t=$('#tag'),h=$('#focusTitle'),a=$('#detail'),x=$('#extra'),leg=$('#legend');x.replaceChildren();leg.replaceChildren();
 let exploding=mode==='explode';
 $('#controlLabel').textContent=exploding?'拆解程度':'运动相位';
 $('#progress').setAttribute('aria-label',$('#controlLabel').textContent);
 $('#controls').style.visibility=motion.length||exploding?'visible':'hidden';
 if(selected){
  t.textContent=pick?pick.id+'   /   '+D.groups[selected].name:'选中分组   /   '+counts[selected]+' 件';h.textContent=pick?pick.label:D.groups[selected].name;
  a.textContent=D.groups[selected].desc;
  if(pick)a.textContent+=' 图号 '+pick.key+'，拉伸厚度 '+pick.h+' mm。';
  el('button',x,'返回完整装配',()=>focusPart(selected));
 }else if(mode==='flow'){
  t.textContent='传动顺序   /   '+flow.length+' 级';h.textContent=highlight?D.groups[highlight].name:'动力传递路径';
  a.textContent=highlight?D.groups[highlight].desc:(D.flowNote||'非传动件已淡化。按下方顺序逐项选择，观察各组运动。');
  flow.forEach((g,i)=>{let b=el('button',leg,(i+1)+'  '+D.groups[g].name,()=>{stopTour();highlight=highlight===g?'':g;refresh()});if(highlight===g)b.className='hot'})
 }else if(mode==='test'){
  const c=D.checks[index],demo=D.trial&&index===D.trial.index, val=+(c.value+(demo&&trial?D.trial.delta:0)).toFixed(3);
  const ok=meets(c,val);
  t.textContent=(trial?'对照工况':'设计工况')+(D.sequence?.probe?.check===index?' · 极限位置':'')+'   /   '+(ok?'满足所列判据':'超出判据');t.style.color=ok?'':'#c73f2e';
  h.textContent=val+' '+c.unit+'　'+(c.limit===0&&c.rule==='>'&&val<0?'发生干涉':c.name);
  a.textContent=(trial?D.trial.caption+'。':'')+c.desc+' 判据 '+c.rule+' '+c.limit+' '+c.unit+'。';
  if(demo){let b=el('button',x,trial?'恢复设计位置':D.trial.caption,()=>{stopTour();trial=!trial;refresh()});b.className='warn'}
  D.checks.forEach((ck,i)=>{let b=el('button',x,ck.name,()=>{stopTour();index=i;trial=false;refresh();home(checkView())});if(i===index)b.className='cur'})
 }else if(exploding){
  t.textContent='分解装配   /   '+groups.length+' 组';h.textContent='沿装配方向分离部件';a.textContent='拖动滑块对比装配前后的位置。点击任意零件可查图号和所在分组。分解位移仅用于展示。';
 }else{
  t.textContent=D.code+'   /   REV. '+D.rev;h.textContent=D.overviewTitle||'整机结构';
  a.textContent=D.overview||'选择右侧分组或点选模型，查看零件编号和机构功能。';
 }
 if(mode!=='test')t.style.color='';if(typeof paint==='function')paint()
}
let paint=null,home=()=>{};
function checkView(){
 const c=D.checks[index],slide=Object.values(D.drives).find(m=>m.kind==='slide');
 return c?.view||(slide?(slide.axis==='y'?'side':'front'):'iso')
}
function choose(k,auto=false){
 if(!auto)stopTour();mode=k;selected='';pick=null;highlight='';index=0;trial=false;
 sp=k==='explode'?1:0;clock=0;playing(k!=='explode'&&!!motion.length);refresh();home(k==='test'?checkView():'iso');
}
$('#tour').onclick=()=>{if(tour){stopTour();return}tour=true;tourTime=0;autoStep=-1;$('#tour').classList.add('active');$('#tour span').textContent='结束讲解'};
$('#play').onclick=()=>{stopTour();if(mode==='explode'&&!play)clock=Math.acos(Math.max(-1,Math.min(1,1-2*sp)));playing(!play)};
$('#progress').oninput=function(){stopTour();playing(false);if(mode==='explode')sp=this.value/1000;else elapsed=this.value/1000*period};
$('#front').onclick=()=>{stopTour();home('front')};$('#side').onclick=()=>{stopTour();home('side')};$('#reset').onclick=()=>{stopTour();home('iso')};
$('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{if(stage.requestFullscreen)stage.requestFullscreen().catch(()=>{})}};
document.addEventListener('keydown',e=>{if(e.target.matches('input,button,select'))return;if(e.key===' '){e.preventDefault();$('#play').click()}if(e.key==='Escape')choose('base');if(+e.key>0&&+e.key<=Object.keys(tabs).length)choose(Object.keys(tabs)[+e.key-1])});
function run(){
 const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
 stage.prepend(r.domElement);r.setPixelRatio(Math.min(devicePixelRatio,2));r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
 r.outputColorSpace=T.SRGBColorSpace;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.04;
 const sc=new T.Scene(),cam=new T.PerspectiveCamera(29,1,.1,100000);cam.up.set(0,0,1);
 const pm=new T.PMREMGenerator(r);const studio=new T.RoomEnvironment();sc.environment=pm.fromScene(studio,.025).texture;sc.environmentIntensity=.77;studio.dispose();pm.dispose();
 const controls=new T.OrbitControls(cam,r.domElement);controls.enableDamping=true;controls.dampingFactor=.115;controls.enablePan=false;controls.maxPolarAngle=Math.PI*.92;
 const geo={},objs=[],model=new T.Group();sc.add(model);
 function draw(path,pts){
  if(typeof pts==='number')path.absarc(0,0,pts,0,Math.PI*2,false);
  else{pts.forEach(([x,y],i)=>i?path.lineTo(x,y):path.moveTo(x,y));path.closePath()}
 }
 function shape(p){
  let s=new T.Shape();draw(s,p.outer);
  for(let [x,y,R] of p.holes){let h=new T.Path();h.absarc(x,y,R,0,Math.PI*2,true);s.holes.push(h)}
  if(p.void){let h=new T.Path();draw(h,p.void);s.holes.push(h)}
  let b=Math.min(1.25,p.h*.075);let g=new T.ExtrudeGeometry(s,{depth:p.h-2*b,curveSegments:30,bevelEnabled:true,bevelOffset:-b,bevelSize:b,bevelThickness:b,bevelSegments:2});g.translate(0,0,-p.h/2+b);return g
 }
 D.parts.forEach(p=>{
  let g=geo[p.key]||(geo[p.key]=shape(p));const m=new T.MeshStandardMaterial({color:p.color,metalness:.35,roughness:.46});
  const obj=new T.Mesh(g,m);obj.castShadow=obj.receiveShadow=true;model.add(obj);
  const rot=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(...p.basis.map(vec)));
  obj.quaternion.copy(rot);obj.position.copy(vec(p.p));obj.userData={p,rot,pos:vec(p.p),off:vec(p.spread)};
  objs.push(obj);
 });
 const box=new T.Box3().setFromObject(model),center=box.getCenter(V()),size=box.getSize(V()),dim=Math.max(size.x,size.y,size.z);
 const origin=center.clone();
 const pad=new T.Mesh(new T.PlaneGeometry(9*dim,9*dim),new T.ShadowMaterial({color:0x2d5145,opacity:.18,transparent:true}));
 pad.position.copy(center);pad.position.z=box.min.z-.015*dim;pad.receiveShadow=true;sc.add(pad);
 const key=new T.DirectionalLight(0xfff8ed,2.55);key.castShadow=true;key.position.copy(center).add(V(-.9,-1.35,2.65).multiplyScalar(dim));key.target.position.copy(center);
 Object.assign(key.shadow.camera,{left:-dim,right:dim,top:dim,bottom:-dim,near:.1*dim,far:6*dim});key.shadow.mapSize.set(1536,1536);key.shadow.bias=-.0003;key.shadow.normalBias=dim*.0006;key.shadow.radius=5;
 sc.add(key,key.target);let fill=new T.DirectionalLight(0xddeeff,1.15);fill.position.set(.8,.2,1.3);sc.add(fill);
 let light=new T.HemisphereLight(0xffffff,0xbfcfc4,.62);light.position.set(0,0,1);sc.add(light);
 cam.near=dim*.005;cam.far=dim*50;controls.target.copy(center);controls.minDistance=dim*.2;controls.maxDistance=dim*28;
 let dir=V(-1.46,-3,1.28).normalize(),dist=0,aim=0,view='iso';
 function fit(k){
  const w=stage.clientWidth,h=stage.clientHeight;
  const span=k==='side'?Math.max(size.y,size.z*.8):Math.max(size.x,size.y*.45);
  const extent=.98*size.z+(k==='iso'?.29*size.y:0);
  return Math.max(span*1.13*h/w,extent*(k==="iso"?1.26:1.49))/(2*Math.tan(cam.fov*Math.PI/360))+.18*dim
 }
 home=k=>{view=k;center.copy(origin);if(k==='iso')center.add(V(-.044,-.006,-.005).multiplyScalar(dim));
  if(k==='side'||k==='front'){cam.fov=9;center.z-=dim*.01}else cam.fov=29;cam.updateProjectionMatrix();
  dir=(k==='front'?V(0,-1,.015):k==='side'?V(-1,0,.008):V(-1.46,-3,1.28)).normalize();
  dist=fit(k);aim=mode==='explode'?1.29:1;cam.position.copy(center).addScaledVector(dir,dist*aim);controls.target.copy(center);controls.update()};
 const resize=()=>{let w=stage.clientWidth,h=stage.clientHeight;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();home(view)};
 new ResizeObserver(resize).observe(stage);resize();
 const ray=new T.Raycaster();let down=null;
 r.domElement.addEventListener('pointerdown',e=>{stopTour();down=[e.clientX,e.clientY]});
 r.domElement.addEventListener('pointerup',e=>{
  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;
  let b=r.domElement.getBoundingClientRect();ray.setFromCamera(new T.Vector2((e.clientX-b.left)/b.width*2-1,1-2*(e.clientY-b.top)/b.height),cam);
  let hit=ray.intersectObjects(objs.filter(o=>o.material.opacity>.21),false)[0];if(hit){let p=hit.object.userData.p;focusPart(p.group,p)}
  else if(selected)focusPart(selected)
 });
 paint=()=>{
  for(const o of objs){
   let p=o.userData.p,g=p.group,m=o.material;let alpha=1,signal=false;
   if(selected)alpha=g===selected?1:.075;
   else if(mode==='flow'){alpha=flow.includes(g)?(!highlight||highlight===g?1:.33):.066;signal=highlight===g}
   else if(mode==='test'){const ck=D.checks[index];alpha=ck.groups.includes(g)?1:.025;
     if(g===D.trial?.group&&index===D.trial.index)alpha=.64;
     signal=ck.groups.includes(g)&&!meets(ck,ck.value+(trial?D.trial.delta:0))}
   m.color.set(signal?(mode==='test'?'#e24226':'#f5ab21'):p.color);
   m.emissive.set(pick===p?'#bd5e10':signal?'#5f2602':'#000000');m.opacity=alpha;if(m.transparent!==(alpha<1)){m.transparent=alpha<1;m.needsUpdate=true}m.depthWrite=alpha===1;
   o.castShadow=alpha>.8;o.renderOrder=alpha<1?1:0;
  }
 };
 const transforms={};
 function update(t){
  const dt=tm?Math.min(.15,(t-tm)/1000):0;tm=t;
  if(tour){
   tourTime+=dt;let s=tourTime,k=s<5?0:s<12?1:s<22?2:s<30?3:4;
   if(k!==autoStep){autoStep=k;
    if(k===0)choose('base',true);
    if(k===1)choose('explode',true);
    if(k===2)choose(tabs.flow?'flow':'base',true);
    if(k===3){choose(tabs.test?'test':'base',true);if(D.trial){index=D.trial.index;home(checkView());refresh()}}
    if(k===4){stopTour();choose('base',true)}
   }
   if(k===1)sp=Math.min(1,(s-5)*.8,(12-s)*.8);
   if(k===2&&flow.length){let h=flow[Math.min(flow.length-1,Math.floor((s-12)*flow.length/10))];if(h!==highlight){highlight=h;refresh()}}
   if(k===3&&D.trial){let b=s>25&&s<28.7;index=D.trial.index;if(b!==trial){trial=b;refresh()}}
   if(k<3)cam.position.sub(center).applyAxisAngle(axis('z'),dt*(k===0?.13:-.074)).add(center);
  }
  if(play){if(mode==='explode'){clock+=dt*+$('#rate').value;sp=(1-Math.cos(clock))*.5}
    else elapsed+=dt*+$('#rate').value}
  $('#progress').value=(mode==='explode'?sp:elapsed%period/period)*1000;
  spread+=(sp-spread)*(1-Math.exp(-dt*7));shift+=((trial?D.trial.delta:0)-shift)*(1-Math.exp(-dt*8));
  for(const [id,m] of Object.entries(D.drives)){
   if(m.kind==='rotate')transforms[id]={rot:new T.Quaternion().setFromAxisAngle(axis(m.axis),elapsed*D.slow*m.rpm*Math.PI/30),org:vec(m.pivot)};
   else transforms[id]={delta:axis(m.axis).multiplyScalar(m.stroke*.5*(1-Math.cos((elapsed*D.slow*m.cpm*6+m.phase)*Math.PI/180)))}
  }
  for(const o of objs){
   const {p,rot,pos,off}=o.userData;o.position.copy(pos);o.quaternion.copy(rot);const m=transforms[p.drive];
   if(m?.rot){o.position.sub(m.org).applyQuaternion(m.rot).add(m.org);o.quaternion.premultiply(m.rot)}
   if(m?.delta)o.position.add(m.delta);
   o.position.addScaledVector(off,spread);if(D.trial&&p.group===D.trial.group)o.position[D.trial.axis]+=shift;
  }
  pad.visible=cam.position.z>box.min.z&&mode==='base'&&!selected;controls.update();r.render(sc,cam);requestAnimationFrame(update)
 }
 $('#error').remove();playing(play);refresh();requestAnimationFrame(update)
}
playing(play);refresh();
try{run()}catch(e){console.error(e);if($('#error'))$('#error').textContent='三维视图需要 WebGL 2，请在支持硬件加速的 Chrome、Edge 或 Safari 中打开。仍可查看结构索引和校核值。'}
