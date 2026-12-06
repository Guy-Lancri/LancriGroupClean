/**
 * Branches LancriGroup — machine à 3 états (Guy) :
 * 1) Picker compact + chips uniquement
 * 2) Chip ✓ LinguAmigo sans langue choisie (menu fermé)
 * 3) Clic chip → cadre langues à droite ; V vert sur les lignes choisies (multi)
 *    Désélection dernière langue → fermeture menu (retour 2)
 */
(function () {
  function ready(fn) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", fn);
    } else {
      fn();
    }
  }

  function parseJson(id, fallback) {
    const node = document.getElementById(id);
    if (!node) return fallback;
    try {
      return JSON.parse(node.textContent);
    } catch (e) {
      return fallback;
    }
  }

  ready(function () {
    const root = document.getElementById("bloc-branches-lg");
    if (!root || root.dataset.bpReady === "1") return;
    root.dataset.bpReady = "1";

    const native = root.querySelector(".bp-native") || root;
    const boxes = Array.from(
      native.querySelectorAll('input[type="checkbox"][name="branches"]')
    );
    if (!boxes.length) return;

    const laBrancheId = String(parseJson("linguamigo-branche-id", "") || "");
    const languesLa = parseJson("langues-la-data", []) || [];
    let selectedLangs = (parseJson("langues-a-apprendre-ids", []) || []).map(String);
    const selectCom = document.getElementById("id_langue_communication");
    let hiddenBox = document.getElementById("langues-a-apprendre-hiddens");
    if (!hiddenBox) {
      hiddenBox = document.createElement("div");
      hiddenBox.id = "langues-a-apprendre-hiddens";
      root.appendChild(hiddenBox);
    }

    // Ligne : label (déplacé) + picker
    let row = root.closest(".bp-row");
    if (!row) {
      row = document.createElement("div");
      row.className = "bp-row";
      const labelEl = root.previousElementSibling;
      if (labelEl && /Branches/i.test(labelEl.textContent || "")) {
        labelEl.classList.add("bp-label");
        root.parentNode.insertBefore(row, labelEl);
        row.appendChild(labelEl);
      } else {
        root.parentNode.insertBefore(row, root);
      }
      row.appendChild(root);
    }

    const ui = document.createElement("div");
    ui.className = "branches-picker";

    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "bp-trigger empty";
    trigger.setAttribute("aria-expanded", "false");
    trigger.innerHTML =
      '<span class="bp-trigger-label">Choisir des branches…</span><span class="bp-trigger-caret">▾</span>';

    const menu = document.createElement("div");
    menu.className = "bp-menu";
    menu.setAttribute("role", "listbox");

    const chips = document.createElement("div");
    chips.className = "bp-chips";

    ui.appendChild(chips);
    ui.appendChild(trigger);
    ui.appendChild(menu);
    root.insertBefore(ui, root.firstChild);

    boxes.forEach(function (box) {
      const li = box.closest("li") || box.parentElement;
      if (li) li.style.display = "none";
      const ul = box.closest("ul");
      if (ul) ul.style.display = "none";
    });

    function optionMeta(box) {
      const label = box.closest("label");
      let text = "";
      if (label) {
        text = label.textContent.replace(/\s+/g, " ").trim();
      }
      return {
        box: box,
        id: String(box.value),
        name: text || ("Branche " + box.value),
        slug: box.dataset.slug || "",
      };
    }

    const options = boxes.map(optionMeta);
    options.forEach(function (opt) {
      if (opt.id === laBrancheId) {
        opt.slug = "linguamigo";
        opt.box.dataset.slug = "linguamigo";
      }
    });

    function selectedOptions() {
      return options.filter(function (o) {
        return o.box.checked;
      });
    }

    function syncLangIdsScript() {
      const node = document.getElementById("langues-a-apprendre-ids");
      if (node) {
        node.textContent = JSON.stringify(
          selectedLangs.map(function (x) {
            return parseInt(x, 10);
          }).filter(function (n) {
            return !isNaN(n);
          })
        );
      }
    }

    function syncLangHiddens() {
      // Neutralise tout input serveur hors de notre boîte (sinon POST doublon / stale)
      document.querySelectorAll('input[name="langues_a_apprendre"]').forEach(function (inp) {
        if (!hiddenBox.contains(inp)) {
          inp.disabled = true;
          inp.removeAttribute("name");
        }
      });
      hiddenBox.innerHTML = "";
      selectedLangs.forEach(function (id) {
        const input = document.createElement("input");
        input.type = "hidden";
        input.name = "langues_a_apprendre";
        input.value = id;
        hiddenBox.appendChild(input);
      });
      syncLangIdsScript();
    }

    function comId() {
      return selectCom ? String(selectCom.value || "") : "";
    }

    function languesMenu() {
      const c = comId();
      return languesLa.filter(function (l) {
        return String(l.id) !== c;
      });
    }

    function closeLangMenus() {
      root.querySelectorAll(".la-lang-menu.open").forEach(function (m) {
        m.classList.remove("open");
      });
    }

    function toggleLangId(id) {
      id = String(id);
      const idx = selectedLangs.indexOf(id);
      if (idx >= 0) {
        selectedLangs.splice(idx, 1);
      } else {
        selectedLangs.push(id);
      }
      syncLangHiddens();
    }

    function fillLangMenu(menuEl) {
      menuEl.innerHTML = "";
      const opts = languesMenu();
      if (!opts.length) {
        const empty = document.createElement("div");
        empty.className = "la-menu-empty";
        empty.textContent = "Aucune langue disponible";
        menuEl.appendChild(empty);
        return;
      }
      opts.forEach(function (lang) {
        const id = String(lang.id);
        const isOn = selectedLangs.indexOf(id) !== -1;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.setAttribute("data-lang-id", id);
        if (isOn) btn.classList.add("selected");
        btn.innerHTML = '<span class="la-check">✓</span>';
        const txt = document.createElement("span");
        txt.textContent = lang.nom;
        btn.appendChild(txt);
        menuEl.appendChild(btn);
      });

      // Délégation : lit selectedLangs au clic (pas de closure stale)
      menuEl.onclick = function (e) {
        const btn = e.target.closest("button[data-lang-id]");
        if (!btn || !menuEl.contains(btn)) return;
        e.preventDefault();
        e.stopPropagation();
        toggleLangId(btn.getAttribute("data-lang-id"));
        // After pick/deselect: close menu; re-click chip for multi
        closeLangMenus();
      };
    }

    function renderMenu() {
      menu.innerHTML = "";
      options.forEach(function (opt) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "bp-option" + (opt.box.checked ? " selected" : "");
        btn.innerHTML =
          '<span class="bp-check">✓</span><span class="bp-name"></span>';
        btn.querySelector(".bp-name").textContent = opt.name;
        btn.addEventListener("click", function (e) {
          e.preventDefault();
          e.stopPropagation();
          const wasChecked = opt.box.checked;
          opt.box.checked = !wasChecked;
          opt.box.dispatchEvent(new Event("change", { bubbles: true }));
          if (opt.slug === "linguamigo" && wasChecked) {
            selectedLangs = [];
            syncLangHiddens();
          }
          renderAll();
          if (opt.slug === "linguamigo" && opt.box.checked) {
            closeLangMenus();
          }
        });
        menu.appendChild(btn);
      });
    }

    function renderTrigger() {
      const sels = selectedOptions();
      const label = trigger.querySelector(".bp-trigger-label");
      const caret = trigger.querySelector(".bp-trigger-caret");
      if (!sels.length) {
        trigger.classList.add("empty");
        trigger.classList.remove("has-chips");
        trigger.hidden = false;
        label.textContent = "Choisir des branches…";
        if (caret) caret.hidden = false;
      } else {
        trigger.classList.remove("empty");
        trigger.classList.add("has-chips");
        trigger.hidden = false;
        label.textContent = "+";
        if (caret) caret.hidden = true;
        trigger.setAttribute("aria-label", "Ajouter une branche");
        trigger.title = "Ajouter une branche";
      }
    }

    function renderChips() {
      chips.innerHTML = "";
      selectedOptions().forEach(function (opt) {
        if (opt.slug === "linguamigo") {
          const wrap = document.createElement("span");
          wrap.className = "bp-chip-la-wrap";

          const chip = document.createElement("span");
          chip.className = "bp-chip bp-chip-la";
          chip.innerHTML = '<span class="bp-v">✓</span> ';
          const name = document.createElement("span");
          name.textContent = opt.name;
          chip.appendChild(name);

          const langMenu = document.createElement("div");
          langMenu.className = "la-lang-menu";
          langMenu.setAttribute("role", "menu");

          chip.addEventListener("click", function (e) {
            e.preventDefault();
            e.stopPropagation();
            const open = langMenu.classList.contains("open");
            closeLangMenus();
            menu.classList.remove("open");
            trigger.setAttribute("aria-expanded", "false");
            if (!open) {
              fillLangMenu(langMenu);
              langMenu.classList.add("open");
            }
          });

          wrap.appendChild(chip);
          wrap.appendChild(langMenu);
          chips.appendChild(wrap);
          return;
        }

        const chip = document.createElement("span");
        chip.className = "bp-chip";
        chip.innerHTML = '<span class="bp-v">✓</span> ';
        const name = document.createElement("span");
        name.textContent = opt.name;
        chip.appendChild(name);
        const rm = document.createElement("button");
        rm.type = "button";
        rm.className = "bp-chip-remove";
        rm.setAttribute("aria-label", "Retirer " + opt.name);
        rm.textContent = "×";
        rm.addEventListener("click", function (e) {
          e.preventDefault();
          e.stopPropagation();
          opt.box.checked = false;
          opt.box.dispatchEvent(new Event("change", { bubbles: true }));
          renderAll();
        });
        chip.appendChild(rm);
        chips.appendChild(chip);
      });
    }

    function renderAll() {
      renderMenu();
      renderTrigger();
      renderChips();
      syncLangHiddens();
    }

    trigger.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      closeLangMenus();
      const open = menu.classList.toggle("open");
      trigger.setAttribute("aria-expanded", open ? "true" : "false");
    });

    // Clic extérieur : ferme le menu langues (et le menu branches hors trigger)
    document.addEventListener("click", function (e) {
      const t = e.target;
      const inLang =
        t.closest && (t.closest(".la-lang-menu") || t.closest(".bp-chip-la"));
      if (!inLang) {
        closeLangMenus();
      }
      const inBranchesMenu =
        t.closest && (t.closest(".bp-menu") || t.closest(".bp-trigger"));
      if (!inBranchesMenu) {
        menu.classList.remove("open");
        trigger.setAttribute("aria-expanded", "false");
      }
    });

    if (selectCom) {
      selectCom.addEventListener("change", function () {
        const c = comId();
        selectedLangs = selectedLangs.filter(function (id) {
          return id !== c;
        });
        syncLangHiddens();
        if (!selectedLangs.length) {
          closeLangMenus();
          return;
        }
        const openMenu = root.querySelector(".la-lang-menu.open");
        if (openMenu) fillLangMenu(openMenu);
      });
    }

    renderAll();
  });
})();
