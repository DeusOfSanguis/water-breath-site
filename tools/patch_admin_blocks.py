# -*- coding: utf-8 -*-
"""Учит конструктор блоков админки Воды её блокам:
hb-head (шапка), hb-step (ступени), hb-principle (принципы), hb-vow (заветы),
плюс обёртка .hb-wrap внутри секции.
"""
import io
import sys

sys.stdout.reconfigure(encoding="utf-8")

PATH = r"C:\Dev\git\water-breath-site\admin\index.html"
s = io.open(PATH, encoding="utf-8").read()
orig = len(s)


def rep(old, new, label, count=1):
    global s
    n = s.count(old)
    if n < count:
        raise SystemExit(f"якорь не найден: {label} (найдено {n})")
    s = s.replace(old, new, count)
    print("  ok:", label)


# ---------------------------------------------------------------- 1. парсер ---
rep(
    '      sections.push({ cls: child.className, attrs: attributesOf(child), items: Array.from(child.childNodes).filter(n => n.nodeType === Node.ELEMENT_NODE || n.nodeType === Node.COMMENT_NODE || (n.textContent || "").trim()).map(nodeToItem) });',
    '''      const wrapEl = Array.from(child.children).find(c => c.classList && c.classList.contains("hb-wrap"));
      const holder = wrapEl || child;
      sections.push({
        cls: child.className,
        attrs: attributesOf(child),
        wrap: !!wrapEl,
        items: Array.from(holder.childNodes).filter(n => n.nodeType === Node.ELEMENT_NODE || n.nodeType === Node.COMMENT_NODE || (n.textContent || "").trim()).map(nodeToItem),
      });''',
    "парсер: .hb-wrap и содержимое обёртки",
)

rep(
    '  const tag = el.tagName.toLowerCase();\n',
    '''  const cls = (el.className || "").toString();
  const txt = (node) => (node ? (node.textContent || "").trim() : "");
  if (tag === "header" && /(^|\\s)hb-head(\\s|$)/.test(cls)) {
    return {
      type: "hbhead",
      kanji: txt(el.querySelector(".hb-head__kanji")),
      num: txt(el.querySelector(".hb-head__num > span")),
      tail: txt(el.querySelector(".hb-head__tail")),
      title: (el.querySelector(".hb-head__title") || {}).innerHTML || "",
      sub: (el.querySelector(".hb-head__sub") || {}).innerHTML || "",
    };
  }
  if ((tag === "ol" || tag === "ul") && /hb-path__steps/.test(cls)) {
    return {
      type: "steps",
      cls,
      items: Array.from(el.querySelectorAll(":scope > li")).map(li => ({
        num: txt(li.querySelector(".hb-step__num")),
        badge: txt(li.querySelector(".hb-step__badge")),
        title: (li.querySelector(".hb-step__title") || {}).innerHTML || "",
        text: (li.querySelector(".hb-step__text") || {}).innerHTML || "",
        tags: Array.from(li.querySelectorAll(".hb-step__tags > li")).map(t => t.innerHTML),
      })),
    };
  }
  if ((tag === "ol" || tag === "ul") && /hb-codex__grid/.test(cls)) {
    return {
      type: "principles",
      cls,
      items: Array.from(el.querySelectorAll(":scope > li")).map(li => ({
        n: txt(li.querySelector(".hb-principle__n")),
        title: (li.querySelector("h3") || {}).innerHTML || "",
        text: (li.querySelector("p") || {}).innerHTML || "",
      })),
    };
  }
  if ((tag === "ol" || tag === "ul") && /(^|\\s)hb-vows(\\s|$)/.test(cls)) {
    return {
      type: "vows",
      cls,
      items: Array.from(el.querySelectorAll(":scope > li")).map(li => {
        const iconEl = li.querySelector(".hb-vow__icon");
        return {
          num: txt(li.querySelector(".hb-vow__num")),
          icon: (iconEl && iconEl.dataset && iconEl.dataset.ico) || "drops",
          title: (li.querySelector("h3") || {}).innerHTML || "",
          text: (li.querySelector("p") || {}).innerHTML || "",
        };
      }),
    };
  }
''',
    "парсер: hb-head / steps / principles / vows",
)

# ------------------------------------------------------------ 2. сериализатор ---
rep(
    "    const inner = (sec.items || []).map(it => {\n",
    '''    const inner = (sec.items || []).map(it => {
      if (it.type === "hbhead") {
        return '    <header class="hb-head reveal">\\n' +
          '      <span class="hb-head__kanji" aria-hidden="true">' + (it.kanji || "") + '</span>\\n' +
          '      <p class="hb-head__num"><span>' + (it.num || "") + '</span><i aria-hidden="true"></i>' +
          '<span class="hb-head__tail" aria-hidden="true">' + (it.tail || "") + '</span></p>\\n' +
          '      <h2 class="hb-head__title">' + (it.title || "") + '</h2>\\n' +
          '      <p class="hb-head__sub">' + (it.sub || "") + '</p>\\n' +
          '    </header>';
      }
      if (it.type === "steps") {
        const rows = (it.items || []).map(st =>
          '      <li class="hb-step reveal">\\n' +
          '        <div class="hb-step__top">\\n' +
          '          <span class="hb-step__num">' + (st.num || "") + '</span>\\n' +
          '          <span class="hb-step__badge">' + (st.badge || "") + '</span>\\n' +
          '        </div>\\n' +
          '        <h3 class="hb-step__title">' + (st.title || "") + '</h3>\\n' +
          '        <p class="hb-step__text">' + (st.text || "") + '</p>\\n' +
          '        <ul class="hb-step__tags">\\n' +
          (st.tags || []).map(t => '          <li>' + t + '</li>').join("\\n") + "\\n" +
          '        </ul>\\n' +
          '      </li>').join("\\n");
        return '    <ol class="' + (it.cls || "hb-path__steps") + '">\\n' + rows + "\\n    </ol>";
      }
      if (it.type === "principles") {
        const rows = (it.items || []).map(pr =>
          '      <li class="hb-principle reveal">\\n' +
          '        <span class="hb-principle__n">' + (pr.n || "") + '</span>\\n' +
          '        <h3>' + (pr.title || "") + '</h3>\\n' +
          '        <p>' + (pr.text || "") + '</p>\\n' +
          '      </li>').join("\\n");
        return '    <ol class="' + (it.cls || "hb-codex__grid") + '">\\n' + rows + "\\n    </ol>";
      }
      if (it.type === "vows") {
        const rows = (it.items || []).map(v =>
          '        <li class="hb-vow">\\n' +
          '          <span class="hb-vow__num">' + (v.num || "") + '</span>\\n' +
          '          <span class="hb-vow__icon ico" data-ico="' + (v.icon || "drops") + '"></span>\\n' +
          '          <div class="hb-vow__body">\\n' +
          '            <h3>' + (v.title || "") + '</h3>\\n' +
          '            <p>' + (v.text || "") + '</p>\\n' +
          '          </div>\\n' +
          '        </li>').join("\\n");
        return '    <ul class="' + (it.cls || "hb-vows") + '">\\n' + rows + "\\n    </ul>";
      }
''',
    "сериализатор: hb-* блоки",
)

rep(
    "    if (sec.root) return inner;",
    '''    const body = sec.wrap ? '  <div class="hb-wrap">\\n' + inner + "\\n  </div>" : inner;
    if (sec.root) return body;''',
    "сериализатор: обёртка hb-wrap",
)
rep(
    '    return elementHtml("section", attrs, "\\n" + inner + "\\n");',
    '    return elementHtml("section", attrs, "\\n" + body + "\\n");',
    "сериализатор: тело секции",
)

# ------------------------------------------------------------------ 3. UI ---
rep(
    '''function renderSectionItem(slug, si, ii, it) {
  const div = document.createElement("div");
  div.className = "pair";''',
    '''function renderSectionItem(slug, si, ii, it) {
  const div = document.createElement("div");
  div.className = "pair";
  const nTxt = (v) => (v == null ? "" : String(v));
  const tb = `
      <div class="item-toolbar">
        <button class="ghost mini" data-act="item-up" data-slug="${slug}" data-si="${si}" data-ii="${ii}">↑</button>
        <button class="ghost mini" data-act="item-down" data-slug="${slug}" data-si="${si}" data-ii="${ii}">↓</button>
        <button class="ghost mini" data-act="item-duplicate" data-slug="${slug}" data-si="${si}" data-ii="${ii}">Копировать</button>
        <button class="ghost mini" data-act="del-item" data-slug="${slug}" data-si="${si}" data-ii="${ii}">✕ Удалить блок</button>
      </div>`;

  if (it.type === "hbhead") {
    div.innerHTML = `
      <div class="row">
        <div style="flex:0 0 70px"><label>№</label>
          <input type="text" data-item-field="num" data-slug="${slug}" data-si="${si}" data-ii="${ii}" value="${escapeAttr(nTxt(it.num))}"></div>
        <div style="flex:0 0 70px"><label>Канзи</label>
          <input type="text" data-item-field="kanji" data-slug="${slug}" data-si="${si}" data-ii="${ii}" value="${escapeAttr(nTxt(it.kanji))}"></div>
        <div style="flex:0 0 120px"><label>Пометка</label>
          <input type="text" data-item-field="tail" data-slug="${slug}" data-si="${si}" data-ii="${ii}" value="${escapeAttr(nTxt(it.tail))}"></div>
        <div style="flex:2 1 200px"><label>Заголовок</label>
          <input type="text" data-item-field="title" data-slug="${slug}" data-si="${si}" data-ii="${ii}" value="${escapeAttr(nTxt(it.title))}"></div>
      </div>
      <div class="row"><div style="flex:1 1 260px"><label>Подзаголовок</label>
        <textarea data-item-field="sub" data-slug="${slug}" data-si="${si}" data-ii="${ii}" style="min-height:56px">${escapeHtml(nTxt(it.sub))}</textarea></div></div>` + tb;
    return div;
  }

  if (it.type === "steps") {
    const rows = (it.items || []).map((st, ni) => `
      <div class="pair" style="border-left:2px solid var(--red);padding-left:10px;margin:8px 0">
        <div class="row">
          <div style="flex:0 0 70px"><label>№</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="num" value="${escapeAttr(nTxt(st.num))}"></div>
          <div style="flex:1 1 140px"><label>Пометка</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="badge" value="${escapeAttr(nTxt(st.badge))}"></div>
          <div style="flex:0 0 40px"><label>&nbsp;</label>
            <button class="ghost mini" data-act="nest-del" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-ni="${ni}">✕</button></div>
        </div>
        <div class="row"><div style="flex:1 1 240px"><label>Заголовок</label>
          <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="title" value="${escapeAttr(nTxt(st.title))}"></div></div>
        <div class="row"><div style="flex:1 1 240px"><label>Текст</label>
          <textarea data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="text" style="min-height:56px">${escapeHtml(nTxt(st.text))}</textarea></div></div>
        ${(st.tags || []).map((t, ti) => `
          <div class="row"><div style="flex:1 1 200px"><label>метка ${ti + 1}</label>
            <input type="text" data-nested-arr="${slug}.${si}.${ii}.${ni}.tags.${ti}" value="${escapeAttr(nTxt(t))}"></div>
          <div style="flex:0 0 40px"><label>&nbsp;</label>
            <button class="ghost mini" data-act="arr-del" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-ni="${ni}" data-ai="${ti}">✕</button></div></div>`).join("")}
        <button class="ghost mini" data-act="arr-add" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-ni="${ni}" data-arr="tags">+ метка</button>
      </div>`).join("");
    div.innerHTML = `<label>Ступени (${(it.items || []).length})</label>` + rows +
      `<button class="ghost mini" data-act="nest-add" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-kind="steps">+ ступень</button>` + tb;
    return div;
  }

  if (it.type === "principles") {
    const rows = (it.items || []).map((pr, ni) => `
      <div class="pair" style="border-left:2px solid var(--red);padding-left:10px;margin:8px 0">
        <div class="row">
          <div style="flex:0 0 70px"><label>№</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="n" value="${escapeAttr(nTxt(pr.n))}"></div>
          <div style="flex:1 1 200px"><label>Заголовок</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="title" value="${escapeAttr(nTxt(pr.title))}"></div>
          <div style="flex:0 0 40px"><label>&nbsp;</label>
            <button class="ghost mini" data-act="nest-del" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-ni="${ni}">✕</button></div>
        </div>
        <div class="row"><div style="flex:1 1 240px"><label>Текст</label>
          <textarea data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="text" style="min-height:56px">${escapeHtml(nTxt(pr.text))}</textarea></div></div>
      </div>`).join("");
    div.innerHTML = `<label>Принципы (${(it.items || []).length})</label>` + rows +
      `<button class="ghost mini" data-act="nest-add" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-kind="principles">+ принцип</button>` + tb;
    return div;
  }

  if (it.type === "vows") {
    const rows = (it.items || []).map((v, ni) => `
      <div class="pair" style="border-left:2px solid var(--red);padding-left:10px;margin:8px 0">
        <div class="row">
          <div style="flex:0 0 70px"><label>Канзи</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="num" value="${escapeAttr(nTxt(v.num))}"></div>
          <div style="flex:0 0 120px"><label>Иконка</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="icon" value="${escapeAttr(nTxt(v.icon))}"></div>
          <div style="flex:1 1 180px"><label>Заголовок</label>
            <input type="text" data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="title" value="${escapeAttr(nTxt(v.title))}"></div>
          <div style="flex:0 0 40px"><label>&nbsp;</label>
            <button class="ghost mini" data-act="nest-del" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-ni="${ni}">✕</button></div>
        </div>
        <div class="row"><div style="flex:1 1 240px"><label>Текст</label>
          <textarea data-nested="${slug}.${si}.${ii}.${ni}" data-nested-key="text" style="min-height:56px">${escapeHtml(nTxt(v.text))}</textarea></div></div>
      </div>`).join("");
    div.innerHTML = `<label>Заветы (${(it.items || []).length})</label>` + rows +
      `<button class="ghost mini" data-act="nest-add" data-slug="${slug}" data-si="${si}" data-ii="${ii}" data-kind="vows">+ завет</button>` + tb;
    return div;
  }
''',
    "UI: hb-* блоки",
)

# ------------------------------------------- 4. кнопки добавления блоков ---
rep(
    '<button class="ghost mini" data-act="add-list" data-slug="${slug}" data-si="${si}">+ Список пунктов</button>',
    '''<button class="ghost mini" data-act="add-list" data-slug="${slug}" data-si="${si}">+ Список пунктов</button>
        <button class="ghost mini" data-act="add-hbhead" data-slug="${slug}" data-si="${si}">+ Шапка раздела</button>
        <button class="ghost mini" data-act="add-steps" data-slug="${slug}" data-si="${si}">+ Ступени</button>
        <button class="ghost mini" data-act="add-principles" data-slug="${slug}" data-si="${si}">+ Принципы</button>
        <button class="ghost mini" data-act="add-vows" data-slug="${slug}" data-si="${si}">+ Заветы</button>''',
    "кнопки добавления",
)

# ------------------------------------------------------- 5. обработчики ---
rep(
    '    } else if (act === "del-item") {',
    '''    } else if (act === "add-hbhead") {
      sections[si].items = sections[si].items || [];
      sections[si].items.unshift({ type: "hbhead", num: "01", kanji: "章", tail: "раздел", title: "Заголовок раздела", sub: "" });
    } else if (act === "add-steps") {
      sections[si].items = sections[si].items || [];
      sections[si].items.push({ type: "steps", cls: "hb-path__steps", items: [{ num: "01", badge: "", title: "Ступень", text: "", tags: [] }] });
    } else if (act === "add-principles") {
      sections[si].items = sections[si].items || [];
      sections[si].items.push({ type: "principles", cls: "hb-codex__grid", items: [{ n: "01", title: "Принцип", text: "" }] });
    } else if (act === "add-vows") {
      sections[si].items = sections[si].items || [];
      sections[si].items.push({ type: "vows", cls: "hb-vows", items: [{ num: "壱", icon: "drops", title: "Завет", text: "" }] });
    } else if (act === "nest-add") {
      const kind = actBtn.dataset.kind;
      const arr = sections[si].items[ii].items;
      if (kind === "steps") arr.push({ num: String(arr.length + 1).padStart(2, "0"), badge: "", title: "Ступень", text: "", tags: [] });
      else if (kind === "principles") arr.push({ n: String(arr.length + 1).padStart(2, "0"), title: "Принцип", text: "" });
      else if (kind === "vows") arr.push({ num: "", icon: "drops", title: "Завет", text: "" });
    } else if (act === "nest-del") {
      sections[si].items[ii].items.splice(+actBtn.dataset.ni, 1);
    } else if (act === "arr-add") {
      const ni = +actBtn.dataset.ni;
      const key = actBtn.dataset.arr || "tags";
      const node = sections[si].items[ii].items[ni];
      node[key] = node[key] || [];
      node[key].push("метка");
    } else if (act === "arr-del") {
      const ni = +actBtn.dataset.ni;
      const node = sections[si].items[ii].items[ni];
      (node.tags || []).splice(+actBtn.dataset.ai, 1);
    } else if (act === "del-item") {''',
    "обработчики: hb-* и вложенные",
)

# ------------------------------------------- 6. поля вложенных элементов ---
rep(
    '''  if (el.dataset.itemField) {
    const slug = el.dataset.slug;''',
    '''  if (el.dataset.nested) {
    const [ns, nsi, nii, nidx] = el.dataset.nested.split(".");
    const key = el.dataset.nestedKey || "";
    const secs = parseHtmlSections(state.models[ns].html || "");
    const it2 = secs[+nsi] && secs[+nsi].items && secs[+nsi].items[+nii];
    if (it2 && it2.items && it2.items[+nidx] && key) {
      it2.items[+nidx][key] = el.value;
      state.models[ns].html = serializeHtmlSections(secs);
      markDirty(ns);
    }
    return;
  }

  if (el.dataset.nestedArr) {
    const [ns, nsi, nii, nidx, key, aidx] = el.dataset.nestedArr.split(".");
    const secs = parseHtmlSections(state.models[ns].html || "");
    const it2 = secs[+nsi] && secs[+nsi].items && secs[+nsi].items[+nii];
    const node = it2 && it2.items && it2.items[+nidx];
    if (node && node[key]) {
      node[key][+aidx] = el.value;
      state.models[ns].html = serializeHtmlSections(secs);
      markDirty(ns);
    }
    return;
  }

  if (el.dataset.itemField) {
    const slug = el.dataset.slug;''',
    "поля: вложенные элементы и метки",
)

io.open(PATH, "w", encoding="utf-8").write(s)
print(f"\nадминка воды: {orig // 1024} KB -> {len(s) // 1024} KB")
