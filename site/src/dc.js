/* Minimal renderer for SPACEORBIO pages: reads the page template and logic
   class and renders them with Preact. */
(function () {
  var P = window.preact, h = P.h;
  var WHOLE = /^\s*\{\{\s*([^}]+?)\s*\}\}\s*$/, ANY = /\{\{\s*([^}]+?)\s*\}\}/g;
  function look(path, sc) {
    path = path.trim();
    if (path === 'true') return true; if (path === 'false') return false;
    if (path === 'null') return null; if (path === 'undefined') return undefined;
    if (/^-?\d+(\.\d+)?$/.test(path)) return +path;
    if (/^'.*'$|^".*"$/.test(path)) return path.slice(1, -1);
    var v = sc, ks = path.split('.');
    for (var i = 0; i < ks.length; i++) { if (v == null) return undefined; v = v[ks[i]]; }
    return v;
  }
  function val(s, sc) {
    var m = s.match(WHOLE); if (m) return look(m[1], sc);
    if (s.indexOf('{{') < 0) return s;
    return s.replace(ANY, function (_, p) { var x = look(p, sc); return x == null ? '' : String(x); });
  }
  var EV = { onclick: 'onClick', onchange: 'onChange', onsubmit: 'onSubmit', oninput: 'onInput', onkeydown: 'onKeyDown', onfocus: 'onFocus', onblur: 'onBlur', onmouseenter: 'onMouseEnter', onmouseleave: 'onMouseLeave' };
  function kids(node, sc) {
    var out = [];
    for (var c = node.firstChild; c; c = c.nextSibling) { var r = build(c, sc); if (r == null) continue; if (Array.isArray(r)) out.push.apply(out, r); else out.push(r); }
    return out;
  }
  function build(n, sc) {
    if (n.nodeType === 3) { var t = n.nodeValue; return t.indexOf('{{') < 0 ? t : val(t, sc); }
    if (n.nodeType !== 1) return null;
    var tag = n.namespaceURI === 'http://www.w3.org/2000/svg' ? n.localName : n.localName.toLowerCase();
    if (tag === 'sc-for') {
      var list = val(n.getAttribute('list') || '', sc) || [], as = n.getAttribute('as') || 'item', res = [];
      for (var i = 0; i < list.length; i++) { var s2 = Object.create(sc); s2[as] = list[i]; s2.$index = i; res.push.apply(res, kids(n, s2)); }
      return res;
    }
    if (tag === 'sc-if') { return val(n.getAttribute('value') || '', sc) ? kids(n, sc) : null; }
    if (tag === 'helmet') return null;
    var props = {}, inputish = tag === 'textarea' || (tag === 'input' && !/^(checkbox|radio)$/i.test(n.getAttribute('type') || ''));
    for (var a = 0; a < n.attributes.length; a++) {
      var at = n.attributes[a], name = at.name;
      if (/^hint-/.test(name)) continue;
      var v = val(at.value, sc);
      if (EV[name]) { name = EV[name]; if (name === 'onChange' && inputish) name = 'onInput'; }
      else if (name === 'class') name = 'class';
      if (name === 'value' && v == null) v = '';
      props[name] = v;
    }
    return h.apply(null, [tag, props].concat(kids(n, sc)));
  }
  function boot() {
    var tpl = document.getElementById('dc-tpl'), src = document.getElementById('dc-src');
    var root = tpl.content;
    var meta = {}; try { meta = JSON.parse(src.getAttribute('data-props') || '{}'); } catch (e) {}
    var defaults = {}; Object.keys(meta).forEach(function (k) { if (k[0] !== '$' && meta[k] && 'default' in meta[k]) defaults[k] = meta[k].default; });
    class DCLogic extends P.Component {
      render() { var vals = this.renderVals ? this.renderVals() : {}; return h(P.Fragment, null, kids(root, vals)); }
    }
    var Comp = new Function('DCLogic', 'preact', src.textContent + '\n;return Component;')(DCLogic, P);
    var mount = document.getElementById('dc-root');
    P.render(h(Comp, defaults), mount);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
