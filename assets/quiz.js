const $ = id => document.getElementById(id)
const {countries,labels} = JSON.parse($('data').textContent)
const ids = Object.keys(countries)
function shuffle(items) {
  const list = [...items]
  for (let i = list.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[list[i],list[j]] = [list[j],list[i]]
  }
  return list
}
let rounds, current, score
function start(first) {
  rounds = shuffle(ids).slice(0,5)
  if (first) rounds = ['br',...shuffle(ids.filter(id=>id!=='br')).slice(0,4)]
  current = score = 0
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
  for (const id of shuffle([key,...shuffle(ids.filter(i=>i!==key)).slice(0,2)])) {
    const btn = document.createElement('button')
    btn.textContent = countries[id][0]
    btn.dataset.id = id
    btn.onclick = () => {
      const ok = id === key
      if (ok) score++
      for (const option of $('options').children) {
        option.disabled = true
        if (option.dataset.id === key) option.className = 'right'
      }
      if (!ok) btn.className = 'wrong'
      $('score').textContent = labels[0]+' '+score
      $('answer').textContent = (ok ? labels[1] : labels[2]+' · '+name)+'  /  '+labels[3]+' · '+capital
      $('next').textContent = current===4 ? labels[5]+' ↻' : labels[4]+' →'
      $('next').hidden = false
      $('next').focus({preventScroll:true})
    }
    $('options').append(btn)
  }
}
$('next').onclick = () => {
  if (++current === 5) start(false)
  else show()
  $('options').firstChild.focus({preventScroll:true})
}
$('language').onchange = e => location.href = e.target.value
start(true)
