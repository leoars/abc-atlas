const $ = id => document.getElementById(id)
const {countries,labels,daily} = JSON.parse($('data').textContent)
const ids = Object.keys(countries)
// A shared calendar, independent of the language or device.
const day = Math.floor(Date.now()/86400000)
let seed = daily ? day : 12345
function random() {
  seed = (Math.imul(seed,1664525)+1013904223) >>> 0
  return seed / 4294967296
}
function shuffle(items) {
  const list = [...items]
  for (let i = list.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1))
    ;[list[i],list[j]] = [list[j],list[i]]
  }
  return list
}
const rounds = daily ? shuffle(ids).slice(0,5) : ['br','jp','ca','it','eg']
const choices = rounds.map(key=>shuffle([key,...shuffle(ids.filter(i=>i!==key)).slice(0,2)]))
let current, score
function start() {
  current = score = 0
  $('playing').hidden = false
  $('result').hidden = true
  $('message').textContent = ''
  show()
}
function show() {
  const key = rounds[current]
  const [name, capital] = countries[key]
  $('step').textContent = (current+1)+' / 5'
  $('score').textContent = labels[0]+' '+score
  $('flag').src = new URL('flags/'+key+'.png',document.querySelector('script[src]').src).href
  $('answer').textContent = ''
  $('next').hidden = true
  $('options').replaceChildren()
  for (const id of choices[current]) {
    const btn = document.createElement('button')
    btn.textContent = countries[id][0]
    btn.dataset.id = id
    btn.onclick = () => {
      if (btn.disabled) return
      if (!current) window.countEvent?.('start')
      const ok = id === key
      if (ok) score++
      for (const option of $('options').children) {
        option.disabled = true
        if (option.dataset.id === key) option.className = 'right'
      }
      if (!ok) btn.className = 'wrong'
      $('score').textContent = labels[0]+' '+score
      $('answer').textContent = (ok ? labels[1] : labels[2]+' · '+name)+'  /  '+labels[3]+' · '+capital
      if (current===4) window.countEvent?.('finish')
      $('next').textContent = labels[4]+' →'
      $('next').hidden = false
      $('next').focus({preventScroll:true})
    }
    $('options').append(btn)
  }
}
$('next').onclick = () => {
  if (++current === 5) {
    $('playing').hidden = true
    $('result').hidden = false
    $('total').textContent = labels[0]+' '+score+' / 5'
    $('next').textContent = labels[5]+' ↻'
    $('total').focus({preventScroll:true})
    return
  }
  if (current > 5) start()
  else show()
  $('options').firstChild.focus({preventScroll:true})
}
$('download').append(document.querySelector('.intro .stores').cloneNode(true))
$('share').onclick = async () => {
  const text = document.title+' · '+score+'/5 '+document.querySelector('link[rel=canonical]').href
  if (navigator.share) {
    try { await navigator.share({text}); return }
    catch (error) { if (error.name==='AbortError') return }
  }
  $('message').textContent = text
}
$('language').onchange = e => location.href = e.target.value
start()
