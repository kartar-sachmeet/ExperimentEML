'use strict';
const el=id=>document.getElementById(id), ctx=id=>el(id).getContext('2d');
const S=DATA.samples,N=S.length,green='#087e71',orange='#d65a25';
let i=0,points=[],ac;
const scene=()=>S[i], arm=()=>DATA.arms[el('arm').value], pool=()=>scene().pool[el('mod').value];
DATA.names.forEach((name,j)=>el('color').add(new Option(name,j)));
function stroke(c,x,y,X,Y,color){
 c.strokeStyle=color;c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.stroke();
}
function draw(){
 const s=scene(),a=arm(),j=a.nn[i][0],f=s.frames[+el('time').value];
 el('number').textContent='Scene '+(i+1)+' / '+N;
 el('rate').textContent=(100*a.recall).toFixed(2)+'% Recall@1';
 el('caption').textContent=s.text;el('symbol').textContent=s.symbol;
 let c=ctx('frame');
 for(let k=0;k<1024;k++){c.fillStyle='rgb('+f.slice(k*3,k*3+3)+')';c.fillRect(k%32,k>>5,1,1)}
 c=ctx('sound');c.clearRect(0,0,400,80);
 s.audio.forEach((v,k)=>stroke(c,k/5.12,40,k/5.12,40-31*v,green));
 const diff=DATA.names.filter((_,k)=>s.bits[k]!=S[j].bits[k]);
 el('match').textContent=S[j].text+' · '+(diff.length?'Different '+diff.join(', '):'Exact match');
 el('match').style.borderColor=diff.length?orange:green;
 el('neighbors').replaceChildren(...a.nn[i].map(k=>{let li=document.createElement('li');li.textContent=S[k].text;return li}));
 c=ctx('plot');c.clearRect(0,0,650,370);
 const z=a.coords,scale=[0,1].map(k=>Math.max(.00001,...z.map(p=>Math.abs(p[k]))));
 points=z.map(([x,y])=>[325+x*300/scale[0],185-y*160/scale[1]]);
 const color=+el('color').value;
 el('legend1').textContent=color<0?'Image':DATA.names[color]+' = 0';
 el('legend2').textContent=color<0?'Caption':DATA.names[color]+' = 1';
 c.lineWidth=1;stroke(c,0,185,650,185,'#dfe4de');stroke(c,325,0,325,370,'#dfe4de');
 c.lineWidth=2;c.setLineDash([5,4]);stroke(c,...points[i],...points[N+i],'#839996');c.setLineDash([]);
 stroke(c,...points[i],...points[N+j],'#182638');
 points.forEach(([x,y],k)=>{
  c.fillStyle=(color<0?k>=N:S[k%N].bits[color])?orange:green;
  c.globalAlpha=(k%N===i||k===N+j)?1:.58;
  c.beginPath();if(k<N)c.arc(x,y,5,0,7);else c.rect(x-4,y-4,8,8);c.fill();
 });c.globalAlpha=1;
 for(let k of [i,N+j]){c.beginPath();c.arc(...points[k],10,0,7);c.strokeStyle='#132e32';c.stroke()}
 measure();
}
function measure(){
 const x=pool(),k=+el('keep').value,norm=Math.hypot(...x)||1;
 const z=x.map(v=>Math.expm1(3*v/norm));
 el('flow').textContent=scene().tokens[el('mod').value]+' tokens → sum → 192 values → normalize → EML(x, e) → normalize';
 const c=ctx('bars');c.clearRect(0,0,560,136);
 [x,z].forEach((a,h)=>{
  let max=Math.max(...a.map(Math.abs))||1;
  a.forEach((v,j)=>{c.fillStyle=j<k?green:'#b9c9c4';c.fillRect(j*560/192,52+68*h,2,-48*v/max)});
 });
 el('retained').textContent=k+' / 192';
 el('loss').textContent=(100*Math.pow(Math.hypot(...x.slice(k))/norm,2)).toFixed(1)+'% input energy discarded';
 const m=2*Number(el('pair').value),a=x[m],b=x[m+1],r=Math.hypot(a,b),d=1+r*r;
 const X=2*a/d,Y=2*b/d,Z=(d-2)/d;
 el('polar').textContent='Pair '+m/2+' · log r '+(r?Math.log(r).toFixed(3):'−∞')+' · phase '+(r?Math.atan2(b,a).toFixed(3)+' rad':'undefined')+' · Z '+Z.toFixed(3);
 const g=ctx('sphere');g.clearRect(0,0,220,220);
 const grad=g.createRadialGradient(76,65,5,110,110,100);
 grad.addColorStop(0,'#effff5');grad.addColorStop(1,'#83c2b9');g.fillStyle=grad;
 g.beginPath();g.arc(110,110,96,0,7);g.fill();g.strokeStyle=green;
 for(let w of [25,65,96]){g.beginPath();g.ellipse(110,110,w,96,0,0,7);g.stroke()}
 g.beginPath();g.ellipse(110,110,96,26,0,0,7);g.stroke();
 g.beginPath();g.arc(110+96*X,110-96*(.96*Z+.28*Y),7,0,7);g.fillStyle=orange;g.fill();
}
el('plot').onclick=e=>{
 const box=e.target.getBoundingClientRect();
 const ds=points.map(([x,y])=>Math.hypot(x-e.offsetX*650/box.width,y-e.offsetY*370/box.height));
 i=ds.indexOf(Math.min(...ds))%N;draw();
};
el('play').onclick=()=>{
 ac??=new AudioContext();ac.resume();const b=ac.createBuffer(1,2048,8000);
 b.copyToChannel(Float32Array.from(scene().audio,v=>.28*v),0);
 const src=ac.createBufferSource();src.buffer=b;src.connect(ac.destination);src.start();
};
el('nonzero').onclick=()=>{
 for(let j=0;j<96;j++){let k=(+el('pair').value+1)%96;el('pair').value=k;if(pool()[2*k]||pool()[2*k+1])break}measure();
};
el('failure').onclick=()=>{for(let j=0;j<N;j++){i=(i+1)%N;if(arm().nn[i][0]!==i)break}draw()};
el('prev').onclick=()=>{i=(i+N-1)%N;draw()};el('next').onclick=()=>{i=(i+1)%N;draw()};
for(let id of ['arm','time','color','mod','keep','pair'])el(id).oninput=draw;
draw();
