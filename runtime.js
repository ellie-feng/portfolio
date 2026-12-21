// A tiny renderer for the mockup's template syntax, so the page runs as plain HTML.
//   {{a.b}}                      text or attribute holes
//   onClick="{{fn}}"             event handlers (any on* attribute)
//   <sc-if value="{{x}}">        render children while x is truthy
//   <sc-for list="{{xs}}" as="x"> repeat children per item (nodes are reused by index,
//                                 so CSS transitions keep working)
// The page's logic is a class with `state`, `setState` and `renderVals()`.

const HOLE = /\{\{\s*([\w$.]+)\s*\}\}/g;
const ONLY_HOLE = /^\{\{\s*([\w$.]+)\s*\}\}$/;

function get(scope, path) {
  let v = scope;
  for (const k of path.split('.')) {
    if (v == null) return undefined;
    v = v[k];
  }
  return v;
}
const fill = (str, scope) => str.replace(HOLE, (_, p) => {
  const v = get(scope, p);
  return v == null ? '' : String(v);
});

// A block renders a list of template nodes into a parent, before an anchor.
class Block {
  constructor(tplNodes, parent, before) {
    this.parts = [];
    this.nodes = [];
    for (const t of tplNodes) this.build(t, parent, before, this.nodes);
  }
  build(t, parent, before, out) {
    if (t.nodeType === 3) {
      const n = t.cloneNode();
      if (HOLE.test(t.data)) {
        HOLE.lastIndex = 0;
        const src = t.data;
        this.parts.push(s => { const v = fill(src, s); if (n.data !== v) n.data = v; });
      }
      parent.insertBefore(n, before); out && out.push(n);
      return;
    }
    if (t.nodeType !== 1) return;
    const tag = t.localName;
    if (tag === 'sc-if' || tag === 'sc-for') {
      const anchor = document.createComment(tag);
      parent.insertBefore(anchor, before); out && out.push(anchor);
      const kids = [...t.childNodes];
      if (tag === 'sc-if') {
        const path = ONLY_HOLE.exec(t.getAttribute('value') || '')[1];
        let child = null;
        this.parts.push(s => {
          const on = !!get(s, path);
          if (on && !child) child = new Block(kids, anchor.parentNode, anchor);
          if (!on && child) { child.remove(); child = null; }
          if (child) child.update(s);
        });
      } else {
        const path = ONLY_HOLE.exec(t.getAttribute('list') || '')[1];
        const as = t.getAttribute('as') || 'item';
        const items = [];
        this.parts.push(s => {
          const list = get(s, path) || [];
          while (items.length > list.length) items.pop().remove();
          while (items.length < list.length) items.push(new Block(kids, anchor.parentNode, anchor));
          list.forEach((it, i) => items[i].update(Object.assign(Object.create(s), { [as]: it })));
        });
      }
      return;
    }
    const el = t.cloneNode(false);
    for (const a of [...t.attributes]) {
      if (a.name.startsWith('hint-placeholder')) { el.removeAttribute(a.name); continue; }
      const m = ONLY_HOLE.exec(a.value);
      if (a.name.startsWith('on') && m) {
        el.removeAttribute(a.name);
        let scope = null;
        el.addEventListener(a.name.slice(2).toLowerCase(), e => {
          const f = get(scope, m[1]);
          if (typeof f === 'function') f(e);
        });
        this.parts.push(s => { scope = s; });
      } else if (a.value.includes('{{')) {
        const src = a.value, name = a.name;
        this.parts.push(s => { const v = fill(src, s); if (el.getAttribute(name) !== v) el.setAttribute(name, v); });
      }
    }
    parent.insertBefore(el, before); out && out.push(el);
    const tplKids = t.localName === 'template' ? [] : [...t.childNodes];
    for (const k of tplKids) this.build(k, el, null, null);
  }
  update(s) { for (const p of this.parts) p(s); }
  remove() { for (const n of this.nodes) n.remove(); }
}

export class DCLogic {
  constructor(props) { this.props = props || {}; this.state = {}; this._queued = false; }
  setState(patch) {
    Object.assign(this.state, typeof patch === 'function' ? patch(this.state) : patch);
    if (!this._queued) {
      this._queued = true;
      queueMicrotask(() => { this._queued = false; this._render && this._render(); });
    }
  }
}

export function mount(Component, template, host) {
  const comp = new Component({});
  const block = new Block([...template.content.childNodes], host, null);
  comp._render = () => block.update(comp.renderVals());
  comp._render();
  return comp;
}
