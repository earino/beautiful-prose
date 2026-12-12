const reader = document.querySelector('#reader')
const article = document.querySelector('#abstract')
const versions = [...document.querySelectorAll('#versions button')]
const studies = [...document.querySelectorAll('#studies button')]
const reveal = document.querySelector('#reveal')
const labels = ['Published', 'Single prompt', 'Beautiful Prose']
const experiments = [...document.querySelectorAll('template')]
const state = experiments.map(() => {
  const order = [0, 1, 2]
  for (let i = order.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    const current = order[i]
    order[i] = order[j]
    order[j] = current
  }
  return { order, selected: 0, choice: null, revealed: false }
})
let current = 0

function render() {
  const trial = state[current]
  reader.querySelector('.question').textContent = experiments[current].dataset.question
  const source = experiments[current].content
  studies.forEach((button, i) => button.setAttribute('aria-pressed', i === current))
  versions.forEach((button, i) => {
    const name = trial.revealed ? labels[trial.order[i]] : 'Version ' + 'ABC'[i]
    button.textContent = name
    button.setAttribute('aria-pressed', trial.selected === i)
  })
  article.replaceChildren(source.querySelectorAll('article')[trial.order[trial.selected]].cloneNode(true))
  reader.querySelector('.credit').replaceChildren(source.querySelector('small').cloneNode(true))
  reveal.textContent = trial.revealed ? 'Read blind again' : 'Choose this version and reveal'
  reader.querySelector('output').textContent = trial.revealed
    ? 'Your pick · ' + labels[trial.order[trial.choice]] : ''
}

studies.forEach((button, i) => button.addEventListener('click', () => {
  current = i
  render()
}))
versions.forEach((button, i) => button.addEventListener('click', () => {
  state[current].selected = i
  render()
}))
reveal.addEventListener('click', () => {
  const trial = state[current]
  if (trial.revealed) {
    trial.order.push(trial.order.shift())
    trial.selected = 0
  } else {
    trial.choice = trial.selected
  }
  trial.revealed = !trial.revealed
  render()
  if (reader.querySelector('#versions').getBoundingClientRect().top < 0) {
    reader.querySelector('#versions').scrollIntoView()
  }
})
render()

const expand = document.querySelector('#expand')
expand.addEventListener('click', () => {
  const full = reader.classList.toggle('expanded')
  expand.setAttribute('aria-pressed', full)
  expand.textContent = full ? 'Read selected passage' : 'Read full abstract'
  document.querySelector('#versions').scrollIntoView()
})
