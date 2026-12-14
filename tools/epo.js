// Stav je spolecny pro obe zobrazeni a zustava jen v otevrene strance.
(() => {
  const find = id => document.getElementById(id)
  const list = find('list')
  const sheet = find('worksheet')
  const dialog = find('detail')
  const tasks = [...document.querySelectorAll('.task')]
  const fields = [...sheet.querySelectorAll('[data-field]')]
  const buttons = new Map(fields.map(button => [button.dataset.field, button]))
  const sections = [...list.querySelectorAll('section'), find('manual')]
  const links = [...find('links').querySelectorAll('a')]
  const filtered = find('filter')
  const pending = find('pending')
  const progress = document.querySelector('progress')
  const next = find('next-field')
  const relevant = fields.filter(box => !box.matches('.shoda, .result'))
  const issues = relevant.filter(box => box.matches('.rozdil, .odchylka, .neovereno'))
  const message = find('message')
  const checked = task => task.querySelector('input').checked
  let selected = null
  let timer

  function refresh() {
    let count = 0
    for (const task of tasks) {
      const done = checked(task)
      if (done) count++
      task.classList.toggle('done', done)
      task.hidden = sheet.hidden && ((pending.checked && done) ||
        (filtered.checked && task.matches('.shoda, .result, .extra')))
    }
    for (const section of sections) section.hidden = !section.querySelector('.task:not([hidden])')
    for (const box of fields) box.classList.toggle('marked', checked(tasks[box.dataset.field]))
    next.hidden = sheet.hidden || relevant.length === 0
    next.disabled = relevant.every(box => box.classList.contains('marked'))
    find('empty').hidden = sections.some(section => !section.hidden)
    progress.max = tasks.length
    progress.value = count
    find('count').textContent = count + ' / ' + tasks.length
  }

  for (const link of links) {
    const target = find(link.hash.slice(1))
    const count = issues.filter(box => target.contains(box)).length
    if (!count) continue
    const indicator = document.createElement('span')
    indicator.className = 'issue-count'
    indicator.textContent = count
    link.append(indicator)
  }

  function currentSection() {
    if (sheet.hidden) return
    const limit = find('toolbar').offsetHeight + 100
    let current = links[0]
    for (const link of links) {
      if (find(link.hash.slice(1)).getBoundingClientRect().top <= limit) current = link
    }
    const pointed = selected?.getBoundingClientRect()
    if (pointed && Math.abs(pointed.top + pointed.height / 2 - window.innerHeight / 2) < 70) {
      current = links.find(link => find(link.hash.slice(1)).contains(selected))
    } else if (window.innerHeight + scrollY >= document.documentElement.scrollHeight - 2) {
      current = links.at(-1)
    }
    if (current.hasAttribute('aria-current')) return
    for (const link of links) link.removeAttribute('aria-current')
    current.setAttribute('aria-current', 'location')
    if (window.innerWidth <= 940) find('links').scrollLeft = current.offsetLeft - 12
  }

  function changeView(form) {
    document.body.classList.toggle('form-mode', form)
    sheet.hidden = !form
    list.hidden = form
    find('form-view').setAttribute('aria-pressed', String(form))
    find('list-view').setAttribute('aria-pressed', String(!form))
    refresh()
    window.scrollTo(0, 0)
    currentSection()
  }

  function pointTo(box) {
    if (selected) selected.classList.remove('pointed')
    selected = box
    box.classList.add('pointed')
    box.scrollIntoView({block: 'center', inline: 'nearest'})
    box.focus({preventScroll: true})
    currentSection()
  }

  function showDetail(index) {
    selected?.classList.remove('pointed')
    selected = buttons.get(index)
    const source = tasks[index]
    const row = source.cloneNode(true)
    row.hidden = false
    row.querySelector('details').open = true
    row.querySelector('input').addEventListener('change', event => {
      source.querySelector('input').checked = event.target.checked
      row.classList.toggle('done', event.target.checked)
    })
    find('detail-title').textContent = 'Řádek ' + source.querySelector('.number').textContent
    find('detail-row').replaceChildren(row)
    message.textContent = ''
    dialog.append(message)
    dialog.showModal()
  }

  next.addEventListener('click', () => {
    const start = relevant.indexOf(selected) + 1
    const box = [...relevant.slice(start), ...relevant.slice(0, start)].find(item => !item.matches('.marked'))
    if (box) pointTo(box)
  })
  sheet.addEventListener('click', event => {
    const control = event.target.closest('[data-field], [data-detail]')
    if (control) showDetail(control.dataset.field ?? control.dataset.detail)
  })
  find('form-view').addEventListener('click', () => changeView(true))
  find('list-view').addEventListener('click', () => changeView(false))
  find('print').addEventListener('click', () => window.print())
  find('close').addEventListener('click', () => dialog.close())
  dialog.addEventListener('close', () => {
    find('detail-row').replaceChildren()
    message.textContent = ''
    document.body.append(message)
  })
  document.addEventListener('change', refresh)
  window.addEventListener('scroll', currentSection, {passive: true})
  window.addEventListener('resize', currentSection)

  async function copy(button) {
    const value = button.dataset.copy
    let ok = false
    try {
      await navigator.clipboard.writeText(value)
      ok = true
    } catch {
      const input = document.createElement('textarea')
      input.value = value
      const container = dialog.open ? dialog : document.body
      container.append(input)
      input.select()
      try { ok = document.execCommand('copy') } catch {}
      input.remove()
      button.focus()
    }
    message.textContent = ok ? 'Zkopírováno · ' + value : 'Zkopírujte ručně · ' + value
    clearTimeout(timer)
    timer = setTimeout(() => { message.textContent = '' }, 2200)
  }
  document.addEventListener('click', event => {
    const button = event.target.closest('.copy')
    if (button) copy(button)
  })
  document.body.append(message)
  document.body.classList.add('interactive')
  find('bar').hidden = false
  find('toolbar').hidden = false
  changeView(true)
  const anchor = links.find(link => link.hash === location.hash)
  if (location.hash === '#warnings') find('warnings').scrollIntoView()
  else if (anchor) find(anchor.hash.slice(1)).scrollIntoView()
  else if (issues.length) pointTo(issues[0])
})()
