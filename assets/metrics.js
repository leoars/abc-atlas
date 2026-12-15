function countEvent(event) {
  if (navigator.doNotTrack === '1' || navigator.globalPrivacyControl) return
  fetch('/events/'+document.body.dataset.mode+'/'+event, {
    method:'POST', credentials:'omit', referrerPolicy:'no-referrer', keepalive:true
  }).catch(()=>{})
}
countEvent('view')
document.addEventListener('click', e => {
  const link = e.target.closest('a.cta')
  if (link) countEvent(link.classList.contains('play') ? 'android' : 'ios')
})
