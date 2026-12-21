// Headless logic test, following infinity_algebra/check_ui.cjs.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const elements={};
let draws=0;
const ctx=new Proxy({createRadialGradient:()=>({addColorStop(){}})},{
 get:(o,k)=>o[k]??((...args)=>{for(const x of args)if(typeof x==='number')assert(Number.isFinite(x));draws++})});
for(const match of fs.readFileSync('index.html','utf8').matchAll(/id="(\w+)"/g))
 elements[match[1]]={getContext:()=>ctx,replaceChildren(){},style:{},add(){}};
for(const [key,value] of Object.entries({arm:'D',color:-1,mod:'image',pair:0,keep:96,time:1}))
 elements[key].value=value;
const env=vm.createContext({document:{getElementById:k=>elements[k],createElement:()=>({})},Option:class {}});
for(const f of ['data.js','viewer.js'])vm.runInContext(fs.readFileSync(f,'utf8'),env);
assert.equal(elements.rate.textContent,'25.00% Recall@1');
for(const key of ['A','B','D','E','F_sphere','H_shuffle','local_64','local_192']){
 elements.arm.value=key;
 elements.failure.onclick();
 assert.match(elements.match.textContent,/Different/);
 for(const m of ['image','text','symbol','video','audio']){
  elements.mod.value=m; elements.nonzero.onclick();elements.next.onclick();
  assert(!/NaN/.test(elements.polar.textContent));
 }
}
assert(draws>30000);
console.log('Viewer logic passed');
