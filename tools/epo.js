// Stav zustava pouze v otevrene strance. Castky zkopirujeme az na pokyn.
(() => {
  const find = id => document.getElementById(id)
  const tasks = [...document.querySelectorAll('.task')]
  const progress = document.querySelector('progress')
  const sections = [...document.querySelectorAll('section')]
  const filtered = find('filter')
  const pending = find('pending')
  function refresh() {
    let count = 0
    for (const task of tasks) {
      const done = task.querySelector('input').checked
      if (done) count++
      task.classList.toggle('done', done)
      task.hidden = (pending.checked && done) ||
        (filtered.checked && task.matches('.shoda, .result, .extra'))
    }
    for (const section of sections) section.hidden = !section.querySelector('.task:not([hidden])')
    find('empty').hidden = sections.some(section => !section.hidden)
    progress.max = tasks.length
    progress.value = count
    find('count').textContent = count + ' / ' + tasks.length
  }
  document.addEventListener('change', refresh)
  refresh()
  find('bar').hidden = false
  let timer
  async function copy(button) {
    const value = button.dataset.copy
    let ok = false
    try {
      await navigator.clipboard.writeText(value)
      ok = true
    } catch {
      const input = document.createElement('textarea')
      input.value = value
      document.body.append(input)
      input.select()
      try { ok = document.execCommand('copy') } catch {}
      input.remove()
      button.focus()
    }
    const message = find('message')
    message.textContent = ok ? 'Zkopírováno · ' + value : 'Zkopírujte ručně · ' + value
    clearTimeout(timer)
    timer = setTimeout(() => { message.textContent = '' }, 2200)
  }
  for (const button of document.querySelectorAll('.copy')) {
    button.addEventListener('click', () => copy(button))
    button.style.display = 'inline-block'
  }
})()
