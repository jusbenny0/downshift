import React from 'react'
import {createRoot} from 'react-dom/client'
import {useSelect, useCombobox} from 'downshift-src'
const q = new URLSearchParams(location.search)
const kind = q.get('kind'), last = q.has('last'), shadow = q.get('shadow'), frame = q.has('frame')
const items = ['A', 'B', 'C']
window.log = []
window.selected = null
const desc = n => n === null ? 'null' : n === undefined ? 'undefined' : (n.id || n.nodeName)
let root, env
function common() {
  return {items, ...(kind === 'select' ? {toggleButtonId: 't'} : {inputId: 't'}), ...(env ? {environment: env} : {}),
    onSelectedItemChange: c => { window.selected = c.selectedItem },
    stateReducer: (s, a) => {
      if (/blur/i.test(String(a.type)) || [useSelect.stateChangeTypes.ToggleButtonBlur].includes(a.type) && kind === 'select')
        window.log.push(`action selectItem=${a.selectItem} source=${a.source}`)
      return a.changes
    }}
}
const onBlur = e => window.log.push(`blur rel=${desc(e.relatedTarget)} active=${desc(document.activeElement)}${shadow ? ' shadowActive=' + desc(root.activeElement) : ''} hasFocus=${document.hasFocus()}`)
function List({p, s}) { return <ul id="menu" {...p.getMenuProps()} style={{height: 80}}>{p.isOpen && items.map((item, index) => <li key={item} {...p.getItemProps({item, index})}>{item}{p.highlightedIndex === index && '*'}</li>)}</ul> }
function Sel() { const p = useSelect(common()); window.st = p; return <div><div id="t" tabIndex={0} style={{border: '1px solid', width: 200}} {...p.getToggleButtonProps({onBlur})}>{p.selectedItem || 'none'}</div><List p={p} /></div> }
function Com() { const p = useCombobox(common()); window.st = p; return <div><input id="t" {...p.getInputProps({onBlur})} /><List p={p} /></div> }
function App() { return <div><input id="before" />{kind === 'select' ? <Sel /> : <Com />}
  {!last && !frame && <input id="next" />}
  {frame && <iframe id="frame" srcDoc="<body><input id=inner autofocus-off>" style={{width: 300, height: 100}} />}
  <p id="plain" style={{width: 300, background: '#eee'}}>plain text</p></div> }
const host = document.getElementById('root')
if (shadow) {
  root = host.attachShadow({mode: 'open'})
  if (shadow === 'env') env = {document: root, addEventListener: window.addEventListener.bind(window), removeEventListener: window.removeEventListener.bind(window), Node: window.Node}
} else root = document
const m = document.createElement('div'); (shadow ? root : host).appendChild(m)
createRoot(m).render(<App />)
window.el = id => root.getElementById(id)
