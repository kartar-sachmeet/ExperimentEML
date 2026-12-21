// Exercise actual inline code with a recording canvas, without a browser.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync('sphere.html','utf8');
let segments=0;
const ctx={createRadialGradient(){return {addColorStop(){}}},lineTo(x,y){
 assert(Number.isFinite(x)&&Number.isFinite(y));segments++;
}};
const elements={};
for(const match of src.matchAll(/<\w+ [^>]*?id="(\w+)"[^>]*>/g)){
 const value=match[0].match(/value="([^"]+)"/)?.[1]??'1';
 elements[match[1]]={value,defaultValue:value,nextElementSibling:{},setAttribute(){},
 getContext:()=>new Proxy(ctx,{get:(o,k)=>o[k]??(()=>{})})};
}
const document={getElementById:id=>elements[id],querySelectorAll:()=>['time','a','p','b','q','c','d'].map(id=>elements[id])};
const sandbox=vm.createContext({document,requestAnimationFrame(){}});
vm.runInContext(src.split('<script>')[1].split('</script>')[0],sandbox);
assert(segments>1000);
for(const f of [-1e6,-10,0,3,1e6]){
 const [x,y,z]=vm.runInContext('project('+f+',3)',sandbox);
 assert(Math.abs(Math.hypot((x-480)/346,(410-y)/346,z)-1)<1e-12);
}
elements.inv.onclick();
assert.match(elements.stats.innerHTML,/F = -1 /);
elements.conj.onclick();
assert.match(elements.stats.innerHTML,/G   6.000/);
elements.time.value=80;elements.p.value=2;elements.a.value=3;document.oninput();
assert.match(elements.stats.innerHTML,/19200/);
elements.reset.onclick();
assert.equal(elements.time.value,'6');
elements.compare.onclick();
assert.match(elements.inspect.textContent,/factor of four/);
elements.q.value=1.5;elements.time.value=4;elements.d.value=1;elements.c.value=2;
document.oninput();
assert.match(elements.stats.innerHTML,/G   9.000/);
elements.inv.onclick();
assert.match(elements.inspect.textContent,/factor of four/);
assert.match(elements.stats.innerHTML,/G   -9.000/);
assert.match(elements.stats.innerHTML,/ln .z.   -4.000/);
console.log('Projection and control checks passed');
