(() => {
  const MINIPC_API = "https://reels-api.yepzhi.com";
  const PREFS_KEY = "yepzhi_reels_prefs_v2";

  const state = {
    catalog: null,
    prefilled: {},     // key ("0.1_reel1") -> bespoke script object
    extraSlots: {},    // moduleId -> [3, 4, ...]
    selectedModuleId: null,
    selectedSlot: "1",
    galleryFilter: "all",
    ssdItems: {},      // key ("0.1_reel1" | "0.1_youtube") -> item from /api/files?summary=1
    ssdList: [],       // sorted array from /api/files?summary=1
    ssdScriptCache: {},// key -> { updatedAt, data } loaded on-demand via /api/script/<key>
    jobs: [],
    health: null,
    online: false,
    dirtyForm: false,
    gallerySig: "",    // smart DOM diff signature so polling never interrupts <video>
    previewSig: "",    // smart DOM diff signature for inline preview video
    ytPreviewSig: "",
    ytSbModId: "",     // moduleId currently loaded in storyboard panel
    ytSbDirty: false,
    styleLoaded: false,
    prefs: (() => {
      try { return JSON.parse(localStorage.getItem(PREFS_KEY) || "{}"); } catch { return {}; }
    })(),
  };

  function savePrefs() {
    localStorage.setItem(PREFS_KEY, JSON.stringify(state.prefs));
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatBytes(b) {
    if (!b) return "0 B";
    if (b < 1024) return `${b} B`;
    if (b < 1024 * 1024) return `${(b / 1024).toFixed(0)} KB`;
    return `${(b / (1024 * 1024)).toFixed(2)} MB`;
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => { el.hidden = true; }, 2600);
  }

  function reelKey(moduleId, slot) {
    return slot === "youtube" ? `${moduleId}_youtube` : `${moduleId}_reel${slot}`;
  }

  function getModuleSlots(moduleId) {
    const set = new Set([1, 2]);
    const prefix = `${moduleId}_reel`;
    for (const k of Object.keys(state.prefilled)) {
      if (k.startsWith(prefix)) {
        const n = Number(k.slice(prefix.length));
        if (Number.isInteger(n) && n >= 1) set.add(n);
      }
    }
    for (const k of Object.keys(state.ssdItems)) {
      if (k.startsWith(prefix)) {
        const n = Number(k.slice(prefix.length));
        if (Number.isInteger(n) && n >= 1) set.add(n);
      }
    }
    for (const n of state.extraSlots[moduleId] || []) {
      if (Number.isInteger(n) && n >= 1) set.add(n);
    }
    return Array.from(set).sort((a, b) => a - b);
  }

  const IG_CH_META = {
    0: ["⚡", ["#EducacionSTEM", "#FuturoSTEM", "#CienciaYTecnologia"]],
    1: ["🌌", ["#Astrofisica", "#Universo", "#Cosmos"]],
    2: ["⚛️", ["#Fisica", "#Quimica", "#Biologia"]],
    3: ["📡", ["#Redes", "#Telecomunicaciones", "#Tecnologia"]],
    4: ["🔌", ["#Electronica", "#Hardware", "#Ingenieria"]],
    5: ["💻", ["#Programacion", "#InteligenciaArtificial", "#Codigo"]],
    6: ["🚀", ["#NuevasTecnologias", "#Innovacion", "#Futuro"]],
  };

  function buildIgCaption(item) {
    const existing = String(item?.igCaption || item?.ig_caption || "").trim();
    if (existing && !/stemos/i.test(existing)) return existing;
    const modId = String(item?.moduleId || item?.module_id || "0.1");
    const chNum = parseInt(modId.split(".")[0], 10) || 0;
    const [emoji, chTags] = IG_CH_META[chNum] || IG_CH_META[0];
    let lead = String(item?.hook || item?.title || `Módulo ${modId}`).replace(/\s+/g, " ").replace(/\bstemos(\.org)?\b/gi, "").trim();
    if (lead.length > 135) lead = lead.slice(0, 135).replace(/\s+\S*$/, "") + "…";
    const isYt = String(item?.slot) === "youtube";
    const cta = isYt
      ? "📺 Clase completa en YouTube · Aprende gratis con tutor IA en 👉 jovenesstem.com"
      : "🎬 Clase completa en YouTube · Aprende gratis con tutor IA en 👉 jovenesstem.com";
    const tags = ["#JovenesSTEM", "#STEM", ...chTags].slice(0, 5).join(" ");
    return `${emoji} ${lead}\n\n${cta}\n\nCreado por @yepzhi · Síguenos en @jovenesstem\n${tags}`;
  }

  function fallbackCopyText(text) {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.contentEditable = "true";
      ta.readOnly = false;
      ta.style.position = "fixed";
      ta.style.top = "0";
      ta.style.left = "-9999px";
      ta.style.fontSize = "16px";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.focus({ preventScroll: true });
      const sel = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(ta);
      if (sel) {
        sel.removeAllRanges();
        sel.addRange(range);
      }
      ta.select();
      ta.setSelectionRange(0, text.length);
      const ok = document.execCommand("copy");
      if (sel) sel.removeAllRanges();
      ta.remove();
      return ok;
    } catch {
      return false;
    }
  }

  async function copyTextToClipboard(text) {
    if (!window.isSecureContext || !navigator.clipboard?.writeText) {
      return fallbackCopyText(text);
    }
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      return fallbackCopyText(text);
    }
  }

  function renderCopyIgControl(caption) {
    const encoded = encodeURIComponent(caption);
    return `
      <span class="copy-ig-wrap">
        <button class="btn-secondary btn-sm copy-ig-btn" type="button" data-copy-ig="${encoded}">Copy</button>
        <span class="copy-ig-tooltip" role="tooltip">${escapeHtml(caption)}</span>
      </span>
    `;
  }

  function bindCopyIgButtons(container) {
    if (!container) return;
    container.querySelectorAll("[data-copy-ig]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const text = decodeURIComponent(btn.dataset.copyIg || "");
        const ok = await copyTextToClipboard(text);
        if (ok) {
          const prev = btn.textContent;
          btn.textContent = "✓ Copiado";
          btn.classList.add("copied");
          showToast("Caption de Instagram copiado");
          setTimeout(() => {
            btn.textContent = prev || "Copy";
            btn.classList.remove("copied");
          }, 1600);
        } else {
          showToast("No se pudo copiar");
        }
      });
    });
  }

  function getScriptItem(moduleId, slot) {
    const k = reelKey(moduleId, slot);
    const cached = state.ssdScriptCache[k]?.data;
    if (cached && cached.script) return cached;
    const ssd = state.ssdItems[k];
    if (ssd && ssd.script) return ssd;
    return state.prefilled[k] || ssd || null;
  }

  async function ensureSsdScriptLoaded(moduleId, slot) {
    if (slot === "youtube") return;
    const k = reelKey(moduleId, slot);
    const ssd = state.ssdItems[k];
    if (!ssd?.files?.json) return;
    if (state.ssdScriptCache[k]?.updatedAt === ssd.updatedAt) return;
    try {
      const res = await fetch(`${MINIPC_API}/api/script/${encodeURIComponent(k)}`, { cache: "no-store" });
      if (!res.ok) return;
      const body = await res.json();
      if (!body.ok || !body.exists || !body.data) return;
      state.ssdScriptCache[k] = { updatedAt: ssd.updatedAt, data: body.data };
      if (state.selectedModuleId === moduleId && String(state.selectedSlot) === String(slot) && !state.dirtyForm) {
        document.getElementById("ed-hook").value = body.data.hook || "";
        document.getElementById("ed-script").value = body.data.script || "";
        document.getElementById("ed-visuals").value = body.data.visuals || "";
        updateWordCount();
      }
    } catch {}
  }

  function isJobActive(j) {
    return j && (j.status === "running" || j.status === "queued");
  }

  function getSlotState(moduleId, slot) {
    const it = state.ssdItems[reelKey(moduleId, slot)];
    if (it?.files?.mp4) return "mp4";
    if (it?.files?.json || (slot !== "youtube" && state.prefilled[reelKey(moduleId, slot)])) return "json";
    return "pendiente";
  }

  // Navigation (3 tabs)
  const TITLES = {
    create: "Crear y Editar Reels",
    gallery: "Galería de Videos en SSD",
    system: "Estilo Maestro y Mini PC"
  };

  function pauseAllVideos(except = null) {
    document.querySelectorAll("video").forEach(v => {
      if (v !== except && !v.paused) v.pause();
    });
  }

  // Only allow one <video> playing at a time across the entire studio
  document.addEventListener("play", e => {
    if (e.target && e.target.tagName === "VIDEO") {
      pauseAllVideos(e.target);
    }
  }, true);

  function switchTab(tab) {
    pauseAllVideos();
    document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === `view-${tab}`));
    document.querySelectorAll(".nav-item").forEach(b => {
      const active = b.dataset.tab === tab;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll(".dock-item").forEach(b => b.classList.toggle("active", b.dataset.tab === tab));
    document.getElementById("page-title").textContent = TITLES[tab] || "Yepzhi Reels Studio";
  }

  document.querySelectorAll("[data-tab]").forEach(b => b.addEventListener("click", () => switchTab(b.dataset.tab)));
  document.querySelectorAll("[data-goto]").forEach(b => b.addEventListener("click", () => switchTab(b.dataset.goto)));

  // Locked render settings for Reels (cannot be changed in UI)
  const elEngine = document.getElementById("ed-engine");
  const elFps = document.getElementById("ed-fps");
  const elRate = document.getElementById("ed-rate");
  elEngine.value = "hyperframes";
  elFps.value = "60";
  elRate.value = "+0%";

  // Word count helper
  function updateWordCount() {
    const txt = (document.getElementById("ed-script").value || "").trim();
    const words = txt ? txt.split(/\s+/).length : 0;
    const estSec = Math.round(words / 2.55);
    document.getElementById("script-word-count").textContent = `${words} palabras · ~${estSec} s`;
  }
  ["ed-hook", "ed-script", "ed-visuals", "ed-voice"].forEach(id => {
    document.getElementById(id).addEventListener("input", () => {
      state.dirtyForm = true;
      if (id === "ed-script") updateWordCount();
    });
  });

  // Render Real SSD KPIs
  function updateKpis() {
    const totalMods = state.catalog?.modules?.length || 234;
    const totalPotential = totalMods * 2;
    let scripts = 0, mp4s = 0;
    for (const it of state.ssdList) {
      if (it.files?.json) scripts++;
      if (it.files?.mp4) mp4s++;
    }
    const pct = totalPotential ? Math.round((mp4s / totalPotential) * 100) : 0;

    document.getElementById("stat-modules").textContent = String(totalMods);
    document.getElementById("nav-count-modules").textContent = String(totalMods);
    document.getElementById("stat-scripts").textContent = String(scripts);
    document.getElementById("stat-mp4").textContent = String(mp4s);
    document.getElementById("nav-count-mp4").textContent = String(mp4s);
    document.getElementById("stat-pct").textContent = `${pct}% de ${totalPotential}`;
    if (state.health) {
      document.getElementById("stat-disk").textContent = `${state.health.diskFreeGb} GB`;
      document.getElementById("stat-model").textContent = "Guiones protegidos";
    }
  }

  // Filter & render 234 modules with REAL SSD badges
  function getFilteredModules() {
    const mods = state.catalog?.modules || [];
    const q = document.getElementById("search-modules").value.trim().toLowerCase();
    const ch = document.getElementById("filter-chapter").value;
    const st = document.getElementById("filter-status").value;
    return mods.filter(m => {
      if (ch !== "all" && String(m.chapterId) !== ch) return false;
      if (q && !`${m.id} ${m.title} ${m.sectionTitle} ${m.excerpt}`.toLowerCase().includes(q)) return false;
      if (st !== "all") {
        const slots = getModuleSlots(m.id).map(String);
        const states = slots.map(sl => getSlotState(m.id, sl));
        if (st === "pendiente") return states.every(x => x === "pendiente");
        if (!states.includes(st)) return false;
      }
      return true;
    });
  }

  function renderModuleList() {
    const list = document.getElementById("module-list");
    const items = getFilteredModules();
    if (!items.length) {
      list.innerHTML = `<div class="empty-state">Sin resultados con esos filtros.</div>`;
      return;
    }
    const labelMap = { mp4: "MP4", json: "Guion", pendiente: "—" };
    list.innerHTML = items.map(m => {
      const slots = getModuleSlots(m.id);
      const active = m.id === state.selectedModuleId ? "active" : "";
      const pillsHtml = slots.map(sl => {
        const st = getSlotState(m.id, String(sl));
        return `<span class="mini-pill ${st}">R${sl} ${labelMap[st]}</span>`;
      }).join("");
      return `
        <button class="mod-item ${active}" type="button" data-mod-id="${escapeHtml(m.id)}">
          <div class="mod-top">
            <span class="mod-id">${escapeHtml(m.id)}</span>
            <div class="status-pills">${pillsHtml}</div>
          </div>
          <div class="mod-title">${escapeHtml(m.title)}</div>
          <div class="mod-sub">${escapeHtml(m.sectionTitle || m.chapterTitle)}</div>
        </button>
      `;
    }).join("");

    list.querySelectorAll("[data-mod-id]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.selectedModuleId = btn.dataset.modId;
        state.dirtyForm = false;
        state.previewSig = "";
        renderModuleList();
        renderEditor(true);
      });
    });
  }

  function renderEditor(forceFields = false) {
    const empty = document.getElementById("editor-empty");
    const content = document.getElementById("editor-content");
    const mod = (state.catalog?.modules || []).find(m => m.id === state.selectedModuleId);
    if (!mod) {
      empty.hidden = false;
      content.hidden = true;
      return;
    }
    empty.hidden = true;
    content.hidden = false;

    const slots = getModuleSlots(mod.id);
    if (state.selectedSlot !== "youtube" && !slots.includes(Number(state.selectedSlot))) {
      state.selectedSlot = "1";
    }
    const kyt = getSlotState(mod.id, "youtube");
    const isYt = state.selectedSlot === "youtube";
    const curState = isYt ? kyt : getSlotState(mod.id, state.selectedSlot);
    const ssdItem = state.ssdItems[reelKey(mod.id, state.selectedSlot)];
    const scriptItem = isYt ? ssdItem : getScriptItem(mod.id, state.selectedSlot);

    document.getElementById("ed-chapter").textContent = mod.chapterTitle || `Cap. ${mod.chapterId}`;
    document.getElementById("ed-id").textContent = `ID ${mod.id}`;
    const badgeEl = document.getElementById("ed-ssd-badge");
    badgeEl.className = `chip ${curState === "mp4" ? "emerald" : curState === "json" ? "sky" : "muted"}`;
    badgeEl.textContent = curState === "mp4" ? "MP4 en SSD" : curState === "json" ? (ssdItem?.files?.json ? "Guion en SSD" : "Guion prellenado") : "Sin generar";

    document.getElementById("ed-title").textContent = mod.title;
    document.getElementById("ed-excerpt").textContent = mod.excerpt || mod.content || "";
    document.getElementById("ed-keypoints").innerHTML =
      (mod.keyPoints || []).map(k => `<li>${escapeHtml(k)}</li>`).join("") || "<li>Sin puntos clave.</li>";

    const lbl = { mp4: "MP4", json: "Guion", pendiente: "—" };
    const slotLabel = n => (n === 1 ? "Reel 1 · Gancho" : n === 2 ? "Reel 2 · Dato" : `Reel ${n} · Extra`);
    const switchEl = document.getElementById("reel-switch");
    switchEl.innerHTML = [
      ...slots.map(n => {
        const st = getSlotState(mod.id, String(n));
        const active = !isYt && Number(state.selectedSlot) === n ? "active" : "";
        const pillText = n >= 3 && st === "pendiente" ? "Nuevo" : lbl[st];
        const removeChip = n >= 3
          ? `<span class="slot-remove" role="button" tabindex="0" data-remove-slot="${n}" title="Quitar Reel ${n}" aria-label="Quitar Reel ${n}">×</span>`
          : "";
        return `<button class="reel-tab ${active}" data-slot="${n}" type="button"><span>${slotLabel(n)}</span><span class="mini-pill ${st}">${pillText}</span>${removeChip}</button>`;
      }),
      `<button class="reel-tab add-slot" id="btn-add-slot" type="button" title="Agregar otro reel para este módulo">+ Reel</button>`,
      `<button class="reel-tab ${isYt ? "active" : ""}" data-slot="youtube" type="button"><span>📺 YouTube</span><span class="mini-pill ${kyt === "mp4" ? "yt" : ""}">${kyt === "mp4" ? "Listo" : "—"}</span></button>`,
    ].join("");

    switchEl.querySelectorAll("[data-remove-slot]").forEach(rm => {
      const handleRemove = async (e) => {
        e.stopPropagation();
        e.preventDefault();
        const slotNum = Number(rm.dataset.removeSlot);
        const key = reelKey(mod.id, slotNum);
        const hasSsd = Boolean(state.ssdItems[key]);
        if (hasSsd && !confirm(`¿Eliminar Reel ${slotNum} (${key}) y sus archivos de la SSD?`)) return;
        state.extraSlots[mod.id] = (state.extraSlots[mod.id] || []).filter(x => Number(x) !== slotNum);
        if (hasSsd) {
          await deleteReel(key);
        }
        if (Number(state.selectedSlot) === slotNum) {
          state.selectedSlot = "1";
          state.dirtyForm = false;
          state.previewSig = "";
        }
        renderModuleList();
        renderEditor(true);
        showToast(`Reel ${slotNum} quitado`);
      };
      rm.addEventListener("click", handleRemove);
      rm.addEventListener("keydown", e => {
        if (e.key === "Enter" || e.key === " ") handleRemove(e);
      });
    });

    switchEl.querySelectorAll("[data-slot]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.selectedSlot = btn.dataset.slot;
        state.dirtyForm = false;
        state.previewSig = "";
        state.ytPreviewSig = "";
        renderEditor(true);
      });
    });
    switchEl.querySelector("#btn-add-slot")?.addEventListener("click", () => {
      const nextSlot = Math.max(...slots, 2) + 1;
      if (nextSlot > 20) {
        showToast("Máximo 20 reels por módulo");
        return;
      }
      state.extraSlots[mod.id] = [...(state.extraSlots[mod.id] || []), nextSlot];
      state.selectedSlot = String(nextSlot);
      state.dirtyForm = false;
      state.previewSig = "";
      renderModuleList();
      renderEditor(true);
      showToast(`Listo: Reel ${nextSlot} agregado. Escribe tu guion y pulsa Guardar cambios en Mini PC`);
    });

    const reelPane = document.getElementById("reel-pane");
    const ytPane = document.getElementById("youtube-pane");
    if (reelPane && ytPane) {
      reelPane.hidden = isYt;
      ytPane.hidden = !isYt;
    }

    if (isYt) {
      const words = mod.fullWords || 0;
      const mins = mod.estMin || Math.max(1, Math.round(words / 145));
      document.getElementById("yt-lecture-stats").textContent =
        `Lectura completa original: ${words.toLocaleString("es-MX")} palabras · ~${mins} min (formato horizontal 16:9)`;

      if (forceFields || state.ytSbModId !== mod.id) {
        loadStoryboardForModule(mod.id);
      }

      const ytKey = reelKey(mod.id, "youtube");
      const ytJob = state.jobs.find(j => isJobActive(j) && j.target === ytKey);
      const ytProg = document.getElementById("yt-inline-progress");
      if (ytJob) {
        ytProg.hidden = false;
        const pct = ytJob.status === "queued" ? 4 : Math.max(1, Math.min(100, Number(ytJob.progress || 10)));
        document.getElementById("yt-prog-fill").style.width = `${pct}%`;
        document.getElementById("yt-prog-text").textContent = ytJob.status === "queued"
          ? "YouTube · en cola (esperando turno)"
          : `YouTube · ${ytJob.stage || "procesando"} (${pct.toFixed(1)}%)${fmtEtaShort(ytJob.etaSec)}`;
      } else {
        ytProg.hidden = true;
      }

      const ytItem = state.ssdItems[ytKey];
      const yf = ytItem?.files || {};
      const seoBtn = document.getElementById("btn-copy-yt-seo");
      seoBtn.hidden = !(ytItem?.title && ytItem?.description);

      const ySig = yf.mp4 ? `${ytKey}:${Math.floor(ytItem.updatedAt)}:${yf.mp4.size}` : `${ytKey}:none`;
      if (ySig !== state.ytPreviewSig) {
        state.ytPreviewSig = ySig;
        const ytPreview = document.getElementById("yt-preview-area");
        if (yf.mp4) {
          const bust = Math.floor(ytItem.updatedAt || Date.now() / 1000);
          ytPreview.innerHTML = `
            <div class="inline-yt-wrap">
              <video class="gen-video yt" controls preload="none" src="${MINIPC_API}${yf.mp4.url}?t=${bust}"></video>
              <div class="gen-links">
                <a class="btn-primary btn-sm" href="${MINIPC_API}${yf.mp4.url}?download=1">Descargar YouTube MP4 (${formatBytes(yf.mp4.size)})</a>
                ${renderCopyIgControl(buildIgCaption({ ...ytItem, moduleId: mod.id, slot: "youtube", title: ytItem?.title || mod.title }))}
                ${yf.mp3 ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${yf.mp3.url}?download=1">Audio MP3</a>` : ""}
              </div>
              ${ytItem.description ? `<div class="yt-seo-box"><strong>${escapeHtml(ytItem.title)}</strong>\n\n${escapeHtml(ytItem.description)}</div>` : ""}
            </div>
          `;
          bindCopyIgButtons(ytPreview);
        } else {
          ytPreview.innerHTML = `<p class="muted">Todavía no hay video de YouTube para este módulo. Pulsa <strong>🎬 Renderizar YouTube</strong>.</p>`;
        }
      }
      return;
    }

    // Only overwrite form fields if forced or user hasn't typed unsaved edits
    if (forceFields || !state.dirtyForm) {
      document.getElementById("ed-voice").value = "es-MX-DaliaNeural";
      document.getElementById("ed-hook").value = scriptItem?.hook || "";
      document.getElementById("ed-script").value = scriptItem?.script || "";
      document.getElementById("ed-visuals").value = scriptItem?.visuals || "";
      updateWordCount();
    }
    if (forceFields) {
      ensureSsdScriptLoaded(mod.id, state.selectedSlot);
    }

    // Inline progress bar if THIS reel is actively running or queued
    const targetKey = reelKey(mod.id, state.selectedSlot);
    const activeJob = state.jobs.find(j => isJobActive(j) && (j.target === targetKey || j.target === mod.id));
    const inlineProg = document.getElementById("ed-inline-progress");
    if (activeJob) {
      inlineProg.hidden = false;
      const pct = activeJob.status === "queued" ? 4 : Math.max(1, Math.min(100, Number(activeJob.progress || 8)));
      document.getElementById("ed-prog-fill").style.width = `${pct}%`;
      document.getElementById("ed-prog-text").textContent = activeJob.status === "queued"
        ? "En cola · esperando a que termine el render actual…"
        : `Renderizando MP4 · ${activeJob.stage || "procesando"} (${pct.toFixed(1)}%)${fmtEtaShort(activeJob.etaSec)}`;
    } else {
      inlineProg.hidden = true;
    }

    // Inline video preview (smart signature prevents interrupting playback)
    const previewEl = document.getElementById("ed-preview-area");
    const f = ssdItem?.files || {};
    const sig = f.mp4 ? `${targetKey}:${Math.floor(ssdItem.updatedAt)}:${f.mp4.size}` : `${targetKey}:none`;
    if (sig !== state.previewSig) {
      state.previewSig = sig;
      if (f.mp4) {
        const bust = Math.floor(ssdItem.updatedAt || Date.now() / 1000);
        previewEl.innerHTML = `
          <div class="inline-video-wrap">
            <video class="gen-video" controls preload="none" src="${MINIPC_API}${f.mp4.url}?t=${bust}"></video>
            <div class="inline-video-info">
              <strong>✓ Listo en SSD (${formatBytes(f.mp4.size)})</strong>
              <p class="muted">Guardado en <code>~/reels/exportar/${escapeHtml(f.mp4.name)}</code></p>
              <div class="gen-links">
                <a class="btn-primary btn-sm" href="${MINIPC_API}${f.mp4.url}?download=1">Descargar MP4</a>
                ${renderCopyIgControl(buildIgCaption({ ...ssdItem, moduleId: mod.id, slot: state.selectedSlot, title: ssdItem?.title || mod.title, hook: ssdItem?.hook || scriptItem?.hook || "" }))}
                ${f.mp3 ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${f.mp3.url}?download=1">MP3</a>` : ""}
                ${f.json ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${f.json.url}" target="_blank" rel="noopener">JSON</a>` : ""}
              </div>
            </div>
          </div>
        `;
        bindCopyIgButtons(previewEl);
      } else {
        previewEl.innerHTML = `<p class="muted">${f.json ? "Guion curado listo en SSD. Pulsa <strong>Renderizar MP4</strong> para crear el video." : "Todavía no hay MP4 para este reel. Escribe el guion o usa un guion curado y pulsa <strong>Renderizar MP4</strong>."}</p>`;
      }
    }
  }

  document.querySelectorAll(".reel-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      state.selectedSlot = btn.dataset.slot;
      state.dirtyForm = false;
      state.previewSig = "";
      state.ytPreviewSig = "";
      renderEditor(true);
    });
  });

  document.querySelectorAll("[data-gal-filter]").forEach(btn => {
    btn.addEventListener("click", () => {
      state.galleryFilter = btn.dataset.galFilter;
      document.querySelectorAll("[data-gal-filter]").forEach(b => b.classList.toggle("active", b === btn));
      state.gallerySig = "";
      renderGallery();
    });
  });

  // Smart Gallery Rendering (compact list only — zero <video> overhead on load)
  function renderGallery() {
    const galleryEl = document.getElementById("generated-gallery");
    if (galleryEl) galleryEl.classList.add("compact");
    const statusEl = document.getElementById("ssd-status");
    if (!state.online) {
      statusEl.textContent = "○ Mini PC yzai fuera de línea (reels-api.yepzhi.com)";
      if (state.gallerySig !== "offline") {
        state.gallerySig = "offline";
        galleryEl.innerHTML = `<div class="empty-state">No se pudo conectar con la Mini PC <code>reels-api.yepzhi.com</code>.</div>`;
      }
      return;
    }

    const filteredList = state.ssdList
      .filter(it => {
        if (!Boolean(it.files?.mp4)) return false;
        if (state.galleryFilter === "youtube") return it.slot === "youtube";
        if (state.galleryFilter === "reel") return it.slot !== "youtube";
        return true;
      })
      .sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));

    statusEl.textContent = `● Conectado a Mini PC yzai SSD · ${filteredList.length} archivo(s) de video en SSD`;
    const sig = `${state.galleryFilter}|` + (filteredList.map(it => {
      const p = it.published || {};
      return `${it.key}:${Math.floor(it.updatedAt)}:${Object.keys(it.files || {}).join(",")}:${p.ig ? 1 : 0}${p.yt ? 1 : 0}${p.tk ? 1 : 0}`;
    }).join("|") || "empty");
    if (sig === state.gallerySig) return;
    state.gallerySig = sig;

    if (!filteredList.length) {
      galleryEl.innerHTML = `<div class="empty-state">Todavía no hay videos renderizados en este filtro. Genera o renderiza uno desde "Crear Reels".</div>`;
      return;
    }

    galleryEl.innerHTML = filteredList.map(it => {
      const f = it.files || {};
      const isYt = it.slot === "youtube";
      const bust = Math.floor(it.updatedAt || Date.now() / 1000);
      const mp4 = f.mp4 ? `${MINIPC_API}${f.mp4.url}?t=${bust}` : "";
      const pub = it.published || {};
      const pubBtn = (plat, label) => {
        const active = Boolean(pub[plat]);
        return `<button class="pub-pill${active ? " active" : ""}" type="button" aria-pressed="${active}" data-pub-key="${escapeHtml(it.key)}" data-pub-plat="${plat}" title="Marcar como publicado en ${label}">${active ? "✓ " : ""}${label}</button>`;
      };
      return `
        <article class="gen-card">
          <div class="gen-card-info">
            <div class="mod-top">
              <span class="mod-id">${escapeHtml(it.moduleId)} · ${isYt ? "YouTube" : `Reel ${it.slot}`}</span>
              <span class="mini-pill ${mp4 ? (isYt ? "yt" : "mp4") : "json"}">${mp4 ? (isYt ? "YouTube" : "MP4 listo") : "Solo guion"}</span>
            </div>
            <div class="mod-title">${escapeHtml(it.title || it.key)}</div>
          </div>
          ${mp4 ? "" : `<div class="gen-placeholder">Guion JSON listo en SSD.</div>`}
          <div class="pub-group" role="group" aria-label="Estado de publicación">
            ${isYt ? pubBtn("yt", "YT") : `${pubBtn("ig", "IG")}${pubBtn("yt", "YT")}${pubBtn("tk", "TK")}`}
          </div>
          <div class="gen-links">
            ${f.mp4 ? `<a class="btn-primary btn-sm" href="${MINIPC_API}${f.mp4.url}?download=1">MP4 (${formatBytes(f.mp4.size)})</a>` : ""}
            ${renderCopyIgControl(buildIgCaption(it))}
            ${f.mp3 ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${f.mp3.url}?download=1">MP3</a>` : ""}
            <button class="btn-secondary btn-sm" type="button" data-gal-edit="${escapeHtml(it.moduleId)}" data-gal-slot="${escapeHtml(String(it.slot))}">Editar</button>
            <button class="btn-danger btn-sm" type="button" data-gal-del="${escapeHtml(it.key)}">Eliminar</button>
          </div>
        </article>
      `;
    }).join("");

    bindCopyIgButtons(galleryEl);

    galleryEl.querySelectorAll("[data-pub-key][data-pub-plat]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const key = btn.dataset.pubKey;
        const platform = btn.dataset.pubPlat;
        const label = platform.toUpperCase();
        const prevVal = btn.getAttribute("aria-pressed") === "true";
        const nextVal = !prevVal;
        const applyBtn = val => {
          btn.classList.toggle("active", val);
          btn.setAttribute("aria-pressed", String(val));
          btn.textContent = val ? `✓ ${label}` : label;
        };
        applyBtn(nextVal);
        if (state.ssdItems[key]) {
          state.ssdItems[key].published = { ...(state.ssdItems[key].published || {}), [platform]: nextVal };
        }
        try {
          const res = await postJson("/api/published", { key, platform, published: nextVal });
          if (state.ssdItems[key] && res?.published) {
            state.ssdItems[key].published = res.published;
          }
          showToast(`${key}: ${label} ${nextVal ? "marcado como publicado" : "desmarcado"}`);
        } catch (err) {
          applyBtn(prevVal);
          if (state.ssdItems[key]) {
            state.ssdItems[key].published = { ...(state.ssdItems[key].published || {}), [platform]: prevVal };
          }
          showToast(`Error guardando ${label}: ${err.message}`);
        }
      });
    });

    galleryEl.querySelectorAll("[data-gal-edit]").forEach(b => {
      b.addEventListener("click", () => {
        state.selectedModuleId = b.dataset.galEdit;
        state.selectedSlot = b.dataset.galSlot;
        state.dirtyForm = false;
        state.previewSig = "";
        switchTab("create");
        renderModuleList();
        renderEditor(true);
      });
    });

    galleryEl.querySelectorAll("[data-gal-del]").forEach(b => {
      b.addEventListener("click", async () => {
        const key = b.dataset.galDel;
        if (!confirm(`¿Eliminar ${key} y sus archivos MP4/MP3/SRT de la SSD?`)) return;
        await deleteReel(key);
      });
    });
  }

  function renderTelemetryAndJobBar() {
    const topDot = document.getElementById("top-dot");
    const topText = document.getElementById("top-status-text");
    const sideDot = document.getElementById("sidebar-dot");
    const sideNode = document.getElementById("sidebar-node");
    const sideSub = document.getElementById("sidebar-node-sub");
    const localBtn = document.getElementById("local-repo-btn");
    const mobileLocalBtn = document.getElementById("mobile-local-btn");
    const localSub = document.getElementById("local-repo-sub");

    if (state.online && state.health) {
      topDot.className = "dot live";
      sideDot.className = "dot live";
      sideNode.classList.remove("offline");
      topText.textContent = `Mini PC yzai · ${state.health.diskFreeGb} GB libres`;
      sideSub.textContent = `${state.health.diskFreeGb} GB SSD · En línea`;
      const localUrl = state.health.localUrl || localStorage.getItem("reels_last_local_url") || "http://192.168.1.152:8790/local";
      const lanIp = state.health.lanIp || localStorage.getItem("reels_last_lan_ip") || "192.168.1.152";
      try {
        if (state.health.localUrl) localStorage.setItem("reels_last_local_url", state.health.localUrl);
        if (state.health.lanIp) localStorage.setItem("reels_last_lan_ip", state.health.lanIp);
      } catch {}
      if (localBtn) localBtn.href = localUrl;
      if (mobileLocalBtn) mobileLocalBtn.href = localUrl;
      if (localSub) localSub.textContent = `LAN · ${lanIp}`;
      document.getElementById("tele-model").textContent = state.health.model || "—";
      document.getElementById("tele-endpoint").textContent = state.health.qwenEndpoint || "—";
      document.getElementById("tele-disk").textContent = `${state.health.diskFreeGb} / ${state.health.diskTotalGb} GB`;
      document.getElementById("tele-load").textContent = `${(state.health.loadAvg || []).join(" · ")} (PID ${state.health.pid || "—"})`;
      if (state.health.tools) {
        document.getElementById("tele-tools").innerHTML = Object.entries(state.health.tools)
          .map(([n, ok]) => `<span class="mini-pill ${ok ? "mp4" : ""}">${ok ? "✓" : "✕"} ${escapeHtml(n)}</span>`).join("");
      }
    } else {
      topDot.className = "dot offline";
      sideDot.className = "dot offline";
      sideNode.classList.add("offline");
      topText.textContent = "Mini PC fuera de línea";
      sideSub.textContent = "Sin conexión";
      try {
        const savedUrl = localStorage.getItem("reels_last_local_url") || "http://192.168.1.152:8790/local";
        const savedIp = localStorage.getItem("reels_last_lan_ip") || "192.168.1.152";
        if (localBtn) localBtn.href = savedUrl;
        if (mobileLocalBtn) mobileLocalBtn.href = savedUrl;
        if (localSub) localSub.textContent = `LAN · ${savedIp}`;
      } catch {}
    }

    // Global progress bar
    const bar = document.getElementById("global-job-bar");
    const running = state.jobs.find(j => j.status === "running");
    const queuedCount = state.jobs.filter(j => j.status === "queued").length;
    const queuedFirst = state.jobs.find(j => j.status === "queued");
    const latest = state.jobs[0];
    if (running) {
      bar.hidden = false;
      bar.classList.remove("error");
      const pct = Math.max(1, Math.min(100, Number(running.progress || 5)));
      document.getElementById("job-bar-title").textContent =
        `⏳ Renderizando MP4: ${running.target}${queuedCount ? ` (+${queuedCount} en cola)` : ""}`;
      document.getElementById("job-bar-meta").textContent = `${pct.toFixed(1)}%`;
      document.getElementById("job-bar-fill").style.width = `${pct}%`;
      document.getElementById("job-bar-stage").textContent = `Etapa: ${running.stage || "procesando"}${running.totalFrames ? ` · ${running.doneFrames || 0}/${running.totalFrames}f` : ""}${fmtEtaShort(running.etaSec)}`;
    } else if (_wasLiveActive) {
      // Mantener barra visible cuando hay un render CLI/systemd activo
      bar.hidden = false;
    } else if (queuedFirst) {
      bar.hidden = false;
      bar.classList.remove("error");
      document.getElementById("job-bar-title").textContent = `⏳ En cola (${queuedCount}): ${queuedFirst.target}`;
      document.getElementById("job-bar-meta").textContent = "En cola";
      document.getElementById("job-bar-fill").style.width = "4%";
      document.getElementById("job-bar-stage").textContent = "Etapa: esperando inicio en cola FIFO";
    } else if (latest && latest.status === "error") {
      bar.hidden = false;
      bar.classList.add("error");
      document.getElementById("job-bar-title").textContent = `⚠️ Error en ${latest.kind} (${latest.target})`;
      document.getElementById("job-bar-meta").textContent = latest.error || "error";
      document.getElementById("job-bar-fill").style.width = "100%";
      document.getElementById("job-bar-stage").textContent = "Abre 'Estilo y Mini PC' para ver el detalle completo.";
    } else {
      bar.hidden = true;
    }

    function setVerboseAndScroll(el, text, forceBottom = false) {
      if (!el) return;
      const nearBottom = (el.scrollHeight - el.scrollTop - el.clientHeight) < 60;
      const changed = el.dataset.lastLen !== String(text.length) || el.textContent !== text;
      if (changed) {
        el.textContent = text;
        el.dataset.lastLen = String(text.length);
      }
      if (forceBottom || nearBottom || changed) {
        requestAnimationFrame(() => { el.scrollTop = el.scrollHeight; });
      }
    }

    // Full Verbose Console (chronological: oldest top, newest/active bottom)
    const consoleEl = document.getElementById("verbose-console");
    if (!state.jobs.length) {
      const emptyMsg = state.online
        ? `Mini PC yzai-local conectada.\nModelo: ${state.health?.model}\nAlmacenamiento: ${state.health?.storage}\nReels en SSD: ${state.ssdList.length}\nSin procesos recientes en esta sesión.`
        : "Sin conexión con reels-api.yepzhi.com";
      setVerboseAndScroll(consoleEl, emptyMsg, true);
    } else {
      const chronoText = [...state.jobs].reverse().map(j => {
        const hdr = `=== [${j.status.toUpperCase()}] ${j.kind} · ${j.target} · ${j.progress ?? 0}% ${j.durationSec != null ? `(${j.durationSec}s)` : ""} ===`;
        return `${hdr}\n${(j.log || []).join("\n") || "(sin salida)"}`;
      }).join("\n\n");
      setVerboseAndScroll(consoleEl, chronoText, Boolean(running));
    }

    // Inline Verbose Consoles (under Paso 3 Reels & Video y SEO YouTube)
    const updateInlineVerbose = (targetKey, logId, statusId, fallbackMsg) => {
      const logEl = document.getElementById(logId);
      const stEl = document.getElementById(statusId);
      if (!logEl) return;
      const match = (targetKey && state.jobs.find(j => j.target === targetKey))
        || running
        || state.jobs[0]
        || null;
      if (!match) {
        if (stEl) stEl.textContent = state.online ? "En espera" : "Sin conexión";
        setVerboseAndScroll(logEl, fallbackMsg, false);
        return;
      }
      if (stEl) {
        const label = match.status === "running"
          ? `● En vivo · ${match.target} · ${match.progress ?? 0}% (${match.stage || "procesando"})`
          : match.status === "queued"
            ? `⏳ En cola · ${match.target}`
            : match.status === "done"
              ? `✓ Terminado · ${match.target} (100%)`
              : `⚠️ Error · ${match.target}`;
        stEl.textContent = label;
      }
      const tail = (match.log || []).slice(-80).join("\n") || "(sin salida)";
      const hdr = `=== [${match.status.toUpperCase()}] ${match.kind} · ${match.target} · ${match.progress ?? 0}% ===`;
      setVerboseAndScroll(logEl, `${hdr}\n${tail}`, match.status === "running");
    };

    const curMod = state.selectedModuleId;
    const edKey = curMod && state.selectedSlot !== "youtube" ? reelKey(curMod, state.selectedSlot) : null;
    const ytKey = curMod ? reelKey(curMod, "youtube") : null;
    updateInlineVerbose(edKey, "ed-verbose-log", "ed-verbose-status", "Sin actividad reciente para este reel.");
    updateInlineVerbose(ytKey, "yt-verbose-log", "yt-verbose-status", "Sin actividad reciente para este video.");
  }

  // Ultra-low-bandwidth live progress + HW telemetry poller: 1 s ONLY while active, 0 polling when idle!
  let _liveProgTimer = null;
  let _wasLiveActive = false;
  let _liveErrStreak = 0;
  function fmtEtaShort(sec) {
    if (sec == null || !isFinite(sec) || sec <= 0) return "";
    const m = Math.floor(sec / 60);
    const s = Math.round(sec % 60);
    return m > 0 ? ` · ETA ~${m}m ${String(s).padStart(2, "0")}s` : ` · ETA ~${s}s`;
  }
  function fmtHwShort(hw) {
    if (!hw || typeof hw !== "object") return "";
    const p = [];
    if (hw.gpu != null) p.push(`GPU ${hw.gpu}%`);
    if (hw.cpu != null) p.push(`CPU ${hw.cpu}%`);
    if (hw.ramGb != null && hw.ramTot != null) p.push(`RAM ${hw.ramGb}/${hw.ramTot}GB`);
    if (hw.tempC != null) p.push(`${hw.tempC}°C`);
    return p.length ? `  |  ${p.join(" · ")}` : "";
  }
  async function pollLiveProgress() {
    clearTimeout(_liveProgTimer);
    _liveProgTimer = null;
    if (document.hidden) return;
    let nextDelay = 0;
    let abortId = null;
    try {
      const ctrl = new AbortController();
      abortId = setTimeout(() => ctrl.abort(), 4000);
      const r = await fetch(`${MINIPC_API}/api/live-progress`, { cache: "no-store", signal: ctrl.signal });
      clearTimeout(abortId);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const d = await r.json();
      _liveErrStreak = 0;
      const active = Boolean(d.active);
      const bar = document.getElementById("global-job-bar");
      if (active && bar) {
        _wasLiveActive = true;
        const pct = Math.max(1, Math.min(100, Number(d.pct || 0)));
        const etaTxt = fmtEtaShort(d.etaSec);
        const framesTxt = d.totalFrames ? ` · ${d.doneFrames || 0}/${d.totalFrames}f` : "";
        bar.hidden = false;
        bar.classList.remove("error");
        const tEl = document.getElementById("job-bar-title");
        const mEl = document.getElementById("job-bar-meta");
        const fEl = document.getElementById("job-bar-fill");
        const sEl = document.getElementById("job-bar-stage");
        if (tEl) tEl.textContent = `⏳ Renderizando: ${d.target || ""}${d.queued ? ` (+${d.queued} en cola)` : ""}`;
        if (mEl) mEl.textContent = `${pct.toFixed(1)}%`;
        if (fEl) fEl.style.width = `${pct}%`;
        if (sEl) sEl.textContent = `Etapa: ${d.stage || "procesando"}${framesTxt}${etaTxt}${fmtHwShort(d.hw)}`;
        // Sincronizar también barra inline del Reel o YouTube abierto si coincide
        const curMod = state.selectedModId;
        const curKey = curMod ? reelKey(curMod, state.selectedSlot) : "";
        if (d.target && d.target === curKey) {
          if (state.selectedSlot === "youtube") {
            const yp = document.getElementById("yt-inline-progress");
            if (yp) {
              yp.hidden = false;
              document.getElementById("yt-prog-fill").style.width = `${pct}%`;
              document.getElementById("yt-prog-text").textContent = `YouTube · ${d.stage || "procesando"} (${pct.toFixed(1)}%)${etaTxt}`;
            }
          } else {
            const ep = document.getElementById("ed-inline-progress");
            if (ep) {
              ep.hidden = false;
              document.getElementById("ed-prog-fill").style.width = `${pct}%`;
              document.getElementById("ed-prog-text").textContent = `Renderizando MP4 · ${d.stage || "procesando"} (${pct.toFixed(1)}%)${etaTxt}`;
            }
          }
        }
        nextDelay = 1000;
      } else if (_wasLiveActive) {
        _wasLiveActive = false;
        syncFromMiniPC(false);
      }
    } catch {
      if (abortId) clearTimeout(abortId);
      if (_wasLiveActive && _liveErrStreak < 15) {
        _liveErrStreak += 1;
        nextDelay = 2000;
      }
    }
    // Solo consulta cada 1 s mientras hay render activo (2 s al reintentar) — 0 polling en reposo
    if (nextDelay > 0 && !document.hidden) {
      _liveProgTimer = setTimeout(pollLiveProgress, nextDelay);
    }
  }

  let _pollTimer = null;
  let _prevActiveIds = new Set();
  function schedulePoll(hasRunning, retryDelayMs = 0) {
    clearTimeout(_pollTimer);
    if (hasRunning) {
      const delay = retryDelayMs || 15000;
      _pollTimer = setTimeout(syncFromMiniPC, delay);
      if (!_liveProgTimer) pollLiveProgress();
    }
  }

  async function syncFromMiniPC(forceEditorFields = false) {
    try {
      const [hRes, fRes, jRes] = await Promise.all([
        fetch(`${MINIPC_API}/api/health`, { cache: "no-store" }),
        fetch(`${MINIPC_API}/api/files?summary=1`, { cache: "no-store" }),
        fetch(`${MINIPC_API}/api/jobs`, { cache: "no-store" })
      ]);
      if (!hRes.ok || !fRes.ok || !jRes.ok) throw new Error("API error");
      state.health = await hRes.json();
      const fData = await fRes.json();
      const jData = await jRes.json();
      state.ssdList = fData.items || [];
      state.ssdItems = {};
      for (const it of state.ssdList) state.ssdItems[it.key] = it;
      const newJobs = jData.jobs || [];
      const newActiveIds = new Set(newJobs.filter(isJobActive).map(j => j.id));
      let anyFinished = false;
      for (const id of _prevActiveIds) {
        if (!newActiveIds.has(id)) anyFinished = true;
      }
      _prevActiveIds = newActiveIds;
      state.jobs = newJobs;
      if (anyFinished) {
        state.previewSig = "";
        state.ytPreviewSig = "";
      }
      state.online = true;

      updateKpis();
      renderModuleList();
      renderEditor(forceEditorFields);
      renderGallery();
      renderTelemetryAndJobBar();
      schedulePoll(newActiveIds.size > 0);
      if (!_liveProgTimer) pollLiveProgress();
    } catch {
      state.online = false;
      renderGallery();
      renderTelemetryAndJobBar();
      schedulePoll(state.jobs.some(isJobActive), 6000);
    }
  }

  function renderStoryboardPreview(sb) {
    const badge = document.getElementById("yt-sb-badge");
    const listEl = document.getElementById("yt-sb-preview");
    const scenes = Array.isArray(sb?.scenes) ? sb.scenes : [];
    if (!badge || !listEl) return;
    if (!scenes.length) {
      badge.className = "chip muted";
      badge.textContent = "Fallback spotlight";
      listEl.innerHTML = `<p class="muted">Sin guion gráfico personalizado aún. Se usarán tarjetas <code>spotlight</code> estrictas. Edita el JSON abajo para definir cada escena.</p>`;
      return;
    }
    badge.className = "chip emerald";
    badge.textContent = `${scenes.length} escena(s)`;
    const typeLabels = {
      spotlight: "Spotlight",
      stat_card: "Cifra clave",
      equation_triad: "Tríada",
      before_after: "Antes → Después",
      device_grid: "Cuadrícula 4×",
    };
    listEl.innerHTML = scenes.map((sc, i) => {
      const tp = String(sc.type || "spotlight").toLowerCase();
      const trig = sc.trigger ? `Disparador: "${escapeHtml(sc.trigger)}"` : "Inicio (t = 0s)";
      const extra = sc.stat ? `${escapeHtml(sc.stat)} · ` : "";
      const sub = sc.subtitle ? ` — ${escapeHtml(sc.subtitle)}` : "";
      return `
        <div class="sb-row">
          <span class="sb-num">${i + 1}</span>
          <span class="sb-type ${escapeHtml(tp)}">${escapeHtml(typeLabels[tp] || tp)}</span>
          <div class="sb-body">
            <strong>${extra}${escapeHtml(sc.title || "(Sin título)")}${sub ? `<span style="font-weight:400;color:#475569;">${sub}</span>` : ""}</strong>
            <small class="sb-trig">${trig}</small>
          </div>
        </div>
      `;
    }).join("");
  }

  async function loadStoryboardForModule(modId) {
    state.ytSbModId = modId;
    state.ytSbDirty = false;
    const badge = document.getElementById("yt-sb-badge");
    const ta = document.getElementById("yt-storyboard-json");
    const listEl = document.getElementById("yt-sb-preview");
    if (badge) { badge.className = "chip muted"; badge.textContent = "Cargando…"; }
    if (listEl) listEl.innerHTML = `<p class="muted">Cargando guion gráfico desde la Mini PC…</p>`;
    try {
      const res = await fetch(`${MINIPC_API}/api/storyboard/${encodeURIComponent(modId)}`, { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (state.ytSbModId !== modId) return;
      const sb = data.storyboard || { module_id: modId, scenes: [] };
      renderStoryboardPreview(sb);
      if (ta && !state.ytSbDirty) ta.value = JSON.stringify(sb, null, 2);
    } catch {
      if (state.ytSbModId !== modId) return;
      if (badge) { badge.className = "chip muted"; badge.textContent = "Sin conexión"; }
      if (listEl) listEl.innerHTML = `<p class="muted">No se pudo leer el guion gráfico desde la Mini PC.</p>`;
    }
  }

  document.getElementById("yt-storyboard-json")?.addEventListener("input", () => {
    state.ytSbDirty = true;
  });

  document.getElementById("btn-save-storyboard")?.addEventListener("click", async () => {
    if (!state.selectedModuleId) return;
    const ta = document.getElementById("yt-storyboard-json");
    let parsed;
    try {
      parsed = JSON.parse(ta.value);
    } catch (err) {
      showToast(`JSON inválido: ${err.message}`);
      return;
    }
    if (!parsed || typeof parsed !== "object" || !Array.isArray(parsed.scenes)) {
      showToast("El JSON debe tener un arreglo 'scenes'");
      return;
    }
    try {
      const res = await postJson("/api/storyboard", {
        moduleId: state.selectedModuleId,
        storyboard: parsed,
      });
      state.ytSbDirty = false;
      parsed.module_id = state.selectedModuleId;
      renderStoryboardPreview(parsed);
      ta.value = JSON.stringify(parsed, null, 2);
      showToast(`Guion gráfico guardado (${res.sceneCount} escenas) en Mini PC`);
    } catch (err) {
      showToast(`Error guardando guion gráfico: ${err.message}`);
    }
  });

  async function loadStyleFromMiniPC() {
    try {
      const res = await fetch(`${MINIPC_API}/api/style`, { cache: "no-store" });
      if (!res.ok) throw new Error();
      const data = await res.json();
      document.getElementById("style-editor").value = data.content || "";
      state.styleLoaded = true;
    } catch {
      try {
        const fallback = await fetch("./estilo.md");
        if (fallback.ok) document.getElementById("style-editor").value = await fallback.text();
      } catch {}
    }
  }

  // Actions
  async function postJson(path, payload) {
    const res = await fetch(`${MINIPC_API}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  async function deleteReel(key) {
    try {
      let res = await fetch(`${MINIPC_API}/api/reel/${encodeURIComponent(key)}`, { method: "DELETE" });
      if (res.status === 405 || res.status === 403) {
        res = await fetch(`${MINIPC_API}/api/reel/delete`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ key })
        });
      }
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "No se pudo eliminar");
      showToast(`Eliminado ${key} de la SSD`);
      state.previewSig = "";
      await syncFromMiniPC(true);
    } catch (err) {
      showToast(`Error: ${err.message}`);
    }
  }

  document.getElementById("btn-save-script").addEventListener("click", async () => {
    if (!state.selectedModuleId) return;
    const mod = (state.catalog?.modules || []).find(m => m.id === state.selectedModuleId);
    try {
      const saved = await postJson("/api/script", {
        moduleId: state.selectedModuleId,
        slot: state.selectedSlot,
        title: mod?.title || "",
        voice: document.getElementById("ed-voice").value,
        hook: document.getElementById("ed-hook").value.trim(),
        script: document.getElementById("ed-script").value.trim(),
        visuals: document.getElementById("ed-visuals").value.trim()
      });
      const kSaved = reelKey(state.selectedModuleId, state.selectedSlot);
      if (saved?.data) state.ssdScriptCache[kSaved] = { updatedAt: Date.now() / 1000, data: saved.data };
      state.dirtyForm = false;
      document.getElementById("save-hint").textContent = "✓ Guardado directamente en la SSD de la Mini PC";
      showToast("Guion guardado en SSD");
      await syncFromMiniPC(false);
    } catch (err) {
      showToast(`Error guardando: ${err.message}`);
    }
  });

  async function runPreview3D(mode) {
    if (!state.selectedModuleId) return;
    const areaId = mode === "youtube" ? "yt-preview3d-area" : "ed-preview3d-area";
    const btnId = mode === "youtube" ? "btn-preview-3d-yt" : "btn-preview-3d-reel";
    const area = document.getElementById(areaId);
    const btn = document.getElementById(btnId);
    if (!area || !btn) return;
    btn.disabled = true;
    area.hidden = false;
    area.innerHTML = `<p class="muted" style="margin:0;">⏳ Generando Preview 3D rápido (3 cuadros en ~12 s en Blender 5.0.1)…</p>`;
    try {
      const res = await postJson("/api/preview-3d", {
        moduleId: state.selectedModuleId,
        slot: state.selectedSlot,
        mode
      });
      const frames = Array.isArray(res?.frames) ? res.frames : [];
      area.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;flex-wrap:wrap;">
          <strong style="font-size:13px;color:#7dd3fc;">👁️ Preview 3D · ${escapeHtml(res?.engine || "Cinema 3D")}</strong>
          <button type="button" class="btn-secondary btn-sm" onclick="document.getElementById('${areaId}').hidden=true">Cerrar</button>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;">
          ${frames.map(fr => `
            <div style="background:#070b14;border-radius:10px;padding:6px;border:1px solid rgba(148,163,184,0.22);text-align:center;">
              <img src="${MINIPC_API}${fr.url}" alt="${escapeHtml(fr.label)}" style="width:100%;height:auto;border-radius:7px;display:block;margin-bottom:4px;" />
              <span class="muted" style="font-size:11px;">${escapeHtml(fr.label)}</span>
            </div>
          `).join("")}
        </div>`;
      showToast(`👁️ Preview 3D listo (${res?.engine || "Blender 3D"})`);
    } catch (err) {
      area.innerHTML = `<p style="margin:0;color:#fda4af;font-size:13px;">⚠️ ${escapeHtml(err.message)}</p>`;
      showToast(`Preview 3D: ${err.message}`);
    } finally {
      btn.disabled = false;
    }
  }

  document.getElementById("btn-preview-3d-reel")?.addEventListener("click", () => runPreview3D("reel"));
  document.getElementById("btn-preview-3d-yt")?.addEventListener("click", () => runPreview3D("youtube"));

  document.getElementById("btn-render-mp4").addEventListener("click", async () => {
    if (!state.selectedModuleId) return;
    const mod = (state.catalog?.modules || []).find(m => m.id === state.selectedModuleId);
    const scriptText = document.getElementById("ed-script").value.trim();
    try {
      // Auto-save edited script before rendering so user tweaks always appear in the MP4!
      if (state.dirtyForm && scriptText) {
        await postJson("/api/script", {
          moduleId: state.selectedModuleId,
          slot: state.selectedSlot,
          title: mod?.title || "",
          voice: document.getElementById("ed-voice").value,
          hook: document.getElementById("ed-hook").value.trim(),
          script: scriptText,
          visuals: document.getElementById("ed-visuals").value.trim()
        });
        state.dirtyForm = false;
      }
      const rRes = await postJson("/api/render", {
        moduleId: state.selectedModuleId,
        slot: state.selectedSlot,
        engine: "hyperframes",
        fps: 60,
        rate: "+0%"
      });
      const qMsg = (rRes?.queueLength || 0) > 1 ? ` (en cola #${rRes.queueLength})` : "";
      showToast(`🎬 Renderizando ${state.selectedModuleId} R${state.selectedSlot}${qMsg}`);
      await syncFromMiniPC(false);
    } catch (err) {
      showToast(`Error: ${err.message}`);
    }
  });

  document.getElementById("btn-render-yt").addEventListener("click", async () => {
    if (!state.selectedModuleId) return;
    try {
      const yRes = await postJson("/api/render-youtube", {
        moduleId: state.selectedModuleId,
        voice: document.getElementById("yt-voice").value,
        rate: document.getElementById("yt-rate").value,
        fps: 60
      });
      const qMsg = (yRes?.queueLength || 0) > 1 ? ` (en cola #${yRes.queueLength})` : "";
      showToast(`📺 Renderizando clase de YouTube (${state.selectedModuleId})${qMsg}`);
      await syncFromMiniPC(false);
    } catch (err) {
      showToast(`Error: ${err.message}`);
    }
  });

  document.getElementById("btn-copy-yt-seo").addEventListener("click", async () => {
    const it = state.ssdItems[reelKey(state.selectedModuleId, "youtube")];
    if (!it) return;
    const txt = `${it.title}\n\n${it.description}`;
    try {
      await navigator.clipboard.writeText(txt);
      showToast("Título y descripción YouTube copiados");
    } catch {
      showToast("No se pudo copiar");
    }
  });

  document.getElementById("btn-save-style").addEventListener("click", async () => {
    try {
      await postJson("/api/style", { content: document.getElementById("style-editor").value });
      document.getElementById("style-hint").textContent = "✓ ESTILO.md guardado en ~/reels/ESTILO.md (Mini PC)";
      showToast("ESTILO.md actualizado en SSD");
    } catch (err) {
      showToast(`Error: ${err.message}`);
    }
  });

  document.getElementById("btn-download-style").addEventListener("click", () => {
    const blob = new Blob([document.getElementById("style-editor").value], { type: "text/markdown;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "ESTILO.md";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  });

  ["btn-sync-now", "btn-refresh-gallery", "btn-refresh-verbose"].forEach(id => {
    document.getElementById(id)?.addEventListener("click", () => syncFromMiniPC(false));
  });
  ["search-modules", "filter-chapter", "filter-status"].forEach(id => {
    document.getElementById(id).addEventListener("input", renderModuleList);
    document.getElementById(id).addEventListener("change", renderModuleList);
  });

  async function init() {
    try {
      const [catRes, preRes] = await Promise.all([
        fetch("./jsweb_catalog.json"),
        fetch("./prefilled_scripts_all.json").catch(() => null)
      ]);
      if (!catRes.ok) throw new Error(`HTTP ${catRes.status}`);
      state.catalog = await catRes.json();

      if (preRes && preRes.ok) {
        const arr = await preRes.json();
        if (Array.isArray(arr)) {
          for (const s of arr) {
            state.prefilled[`${s.module_id}_reel${s.slot}`] = s;
          }
        }
      }

      const chSelect = document.getElementById("filter-chapter");
      for (const ch of state.catalog.chapters || []) {
        const opt = document.createElement("option");
        opt.value = String(ch.id);
        opt.textContent = `${ch.title} (${ch.count})`;
        chSelect.appendChild(opt);
      }
      if (state.catalog.modules?.length) {
        state.selectedModuleId = state.catalog.modules[0].id;
      }
    } catch (err) {
      document.getElementById("module-list").innerHTML = `<div class="empty-state">Error cargando catálogo JSweb (${escapeHtml(err.message)}).</div>`;
    }
    await Promise.all([syncFromMiniPC(true), loadStyleFromMiniPC()]);
    pollLiveProgress();
  }

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) {
      clearTimeout(_liveProgTimer);
      pollLiveProgress();
      syncFromMiniPC(false);
    } else {
      clearTimeout(_liveProgTimer);
      clearTimeout(_pollTimer);
    }
  });
  window.addEventListener("focus", () => syncFromMiniPC(false));
  window.addEventListener("pageshow", () => syncFromMiniPC(false));

  init();
})();
