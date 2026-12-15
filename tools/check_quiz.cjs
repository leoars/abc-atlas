const {JSDOM}=require('jsdom'),assert=require('node:assert/strict'),fs=require('fs')
const read=p=>fs.readFileSync(p,'utf8')
let baseline={}
for (let lang of ['','en/','it/','es/','fr/','de/','ja/','ko/']) for(let mode of ['','daily/'])for(let day of [20000,20001]){
const path=lang+mode, prefix='/events/'+(mode?'daily':'demo')+'/'
const dom=new JSDOM(read(path+'index.html'),{url:'https://abcatlas.app/'+path,runScripts:'outside-only'})
const w=dom.window,d=w.document,el=id=>d.getElementById(id),events=[]
w.Date.now=()=>day*86400000
w.fetch=async (u,opts)=>events.push(u)
w.eval(read('assets/metrics.js')); w.eval(read('assets/quiz.js'))
d.addEventListener('click',e=>e.preventDefault())
for(let i=0;i<2;i++){
let flags=[]
for(let q=0;q<5;q++){
 const id=el('flag').src.split('/').pop().slice(0,2)
 flags.push(id)
 const buttons=[...el('options').children]
 assert.equal(buttons.length,3)
 const b=buttons.find(b=>(b.dataset.id===id)===(!i))
 b.click();b.click()
 assert(!el('next').hidden)
 el('next').click()
}
assert.equal(new Set(flags).size,5)
const key=mode+day
if(!baseline[key])baseline[key]=flags
assert.deepEqual(baseline[key],flags)
assert(!el('result').hidden)
assert(el('total').textContent.endsWith((i?0:5)+' / 5'))
el('share').click();assert(el('message').textContent.includes('https://abcatlas.app/'+path))
el('download').querySelectorAll('a')[i].click()
el('next').click()
}
assert.deepEqual(events,['view','start','finish','ios','start','finish','android'].map(s=>prefix+s))
w.close()
}
assert.deepEqual(baseline[20000],baseline[20001])
assert.notDeepEqual(baseline['daily/20000'],baseline['daily/20001'])
console.log('64 rounds OK',baseline)
