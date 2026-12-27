(() => {
  const STORAGE_KEY = "yepzhi_reels_state_v1";
  const STYLE_KEY = "yepzhi_reels_style_v1";
  const MINIPC_API = "https://reels-api.yepzhi.com";

  const DEFAULT_STYLE = `# ESTILO.md — Hoja de Estilo Viral (Yepzhi Reels · JSweb)

## 1. Formato técnico
- Resolución: 1080×1920 (9:16 vertical)
- Cuadros por segundo: 30 fps
- Duración objetivo: 42–58 segundos (110–145 palabras)
- Codec: H.264 (libx264, crf 20, yuv420p) + AAC 128 kbps

## 2. Identidad visual (stemOS Daylight Aurora)
- Fondo base: #f3f7fc con auroras suaves sky (#0ea5e9), indigo (#6366f1) y emerald (#10b981)
- Tarjetas: cristal esmerilado blanco rgba(255,255,255,0.88), borde fino rgba(15,23,42,0.12)
- Tipografía titular / hook: Outfit ExtraBold, texto #0f172a
- Tipografía subtítulos: Inter Bold, máximo 3–4 palabras por bloque, palabra activa resaltada en #0284c7

## 3. Ritmo y transiciones (HyperFrames + FFmpeg)
- 0–3s (Hook): entrada rápida (spring 220ms) + pregunta o dato contraintuitivo
- Cambio visual cada 2.5–4.0 segundos (zoom suave 1.0 → 1.06, tarjeta de concepto o diagrama)
- Cierre (últimos 4s): llamada a la acción clara hacia jovenesstem.com / stemos.org

## 4. Audio y voz (Edge TTS + Whisper)
- Voz principal: es-MX-DaliaNeural (rate +6%) o es-MX-JorgeNeural (rate +4%)
- Subtítulos sincronizados desde Whisper (--language es)
- Música de fondo opcional a -20 dB respecto a la voz
`;

  const state = {
    catalog: null,
    selectedModuleId: null,
    selectedSlot: "1",
    saved: loadJson(STORAGE_KEY, {}),
    styleText: localStorage.getItem(STYLE_KEY) || DEFAULT_STYLE
  };

  function loadJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }

  function persistState() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.saved));
    updateStatsAndQueue();
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => { el.hidden = true; }, 2400);
  }

  function reelKey(moduleId, slot) {
    return `${moduleId}_r${slot}`;
  }

  function getReelData(moduleId, slot) {
    return state.saved[reelKey(moduleId, slot)] || {
      status: "pendiente",
      voice: "es-MX-DaliaNeural",
      hook: "",
      script: "",
      visuals: ""
    };
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // Navigation Tabs (Desktop Sidebar + Mobile Dock)
  const TITLES = {
    studio: "Estudio de Reels Automatizado",
    scripts: "Guiones de las 234 Lecturas JSweb",
    style: "Hoja de Estilo y Referencias Virales",
    queue: "Cola de Render y Exportación"
  };

  function switchTab(tab) {
    document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === `view-${tab}`));
    document.querySelectorAll(".nav-item").forEach(b => {
      const active = b.dataset.tab === tab;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll(".dock-item").forEach(b => {
      b.classList.toggle("active", b.dataset.tab === tab);
    });
    document.getElementById("page-title").textContent = TITLES[tab] || "Yepzhi Reels Studio";
  }

  document.querySelectorAll("[data-tab]").forEach(btn => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });
  document.querySelectorAll("[data-goto]").forEach(btn => {
    btn.addEventListener("click", () => switchTab(btn.dataset.goto));
  });
  document.querySelectorAll("[data-copy]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const cmd = btn.dataset.copy || "";
      try {
        await navigator.clipboard.writeText(cmd);
        showToast("Comando copiado — pégalo en Terminal");
      } catch {
        showToast(cmd);
      }
    });
  });

  // Render KPIs & Queue
  function updateStatsAndQueue() {
    const mods = state.catalog?.modules || [];
    const totalMods = mods.length || 234;
    let drafted = 0;
    let done = 0;
    const queued = [];

    for (const [k, v] of Object.entries(state.saved)) {
      if (!v) continue;
      if (v.status === "guion" || v.status === "cola" || (v.script && v.script.trim().length > 20)) drafted++;
      if (v.status === "renderizado" || v.status === "publicado") done++;
      if (v.status === "cola") {
        const match = k.match(/^(.*)_r([12])$/);
        if (match) {
          const mod = mods.find(m => m.id === match[1]);
          queued.push({ key: k, moduleId: match[1], slot: match[2], title: mod?.title || match[1], data: v });
        }
      }
    }

    document.getElementById("kpi-modules").textContent = String(totalMods);
    document.getElementById("kpi-potential").textContent = String(totalMods * 2);
    document.getElementById("kpi-drafted").textContent = String(drafted);
    document.getElementById("kpi-done").textContent = String(done);
    document.getElementById("nav-count-modules").textContent = String(totalMods);
    document.getElementById("nav-count-queue").textContent = String(queued.length);

    const pct = totalMods > 0 ? Math.round((done / (totalMods * 2)) * 100) : 0;
    document.getElementById("kpi-progress-label").textContent = `${pct}% del catálogo (${totalMods * 2} reels)`;

    const queueEl = document.getElementById("queue-list");
    if (!queued.length) {
      queueEl.innerHTML = `<div class="empty-state">No hay reels en cola todavía. Ve a <strong>Guiones JSweb</strong> y cambia el estado a <em>En cola Mini PC</em>.</div>`;
    } else {
      queueEl.innerHTML = queued.map(item => `
        <div class="queue-item">
          <div>
            <strong>${escapeHtml(item.moduleId)} · Reel ${item.slot}</strong>
            <div class="mod-sub">${escapeHtml(item.title)} · ${escapeHtml(item.data.voice)}</div>
          </div>
          <div class="btn-group">
            <button class="btn-ghost" type="button" data-open-mod="${escapeHtml(item.moduleId)}" data-open-slot="${item.slot}">Editar</button>
            <button class="btn-secondary" type="button" data-mark-done="${escapeHtml(item.key)}">Marcar renderizado</button>
          </div>
        </div>
      `).join("");

      queueEl.querySelectorAll("[data-open-mod]").forEach(b => {
        b.addEventListener("click", () => {
          state.selectedModuleId = b.dataset.openMod;
          state.selectedSlot = b.dataset.openSlot;
          switchTab("scripts");
          renderModuleList();
          renderEditor();
        });
      });
      queueEl.querySelectorAll("[data-mark-done]").forEach(b => {
        b.addEventListener("click", () => {
          if (state.saved[b.dataset.markDone]) {
            state.saved[b.dataset.markDone].status = "renderizado";
            persistState();
            renderModuleList();
            showToast("Marcado como renderizado");
          }
        });
      });
    }
  }

  // Filter & Render Module List
  function getFilteredModules() {
    const mods = state.catalog?.modules || [];
    const q = document.getElementById("search-modules").value.trim().toLowerCase();
    const ch = document.getElementById("filter-chapter").value;
    const st = document.getElementById("filter-status").value;

    return mods.filter(m => {
      if (ch !== "all" && String(m.chapterId) !== ch) return false;
      if (q) {
        const hay = `${m.id} ${m.title} ${m.sectionTitle} ${m.excerpt}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      if (st !== "all") {
        const s1 = getReelData(m.id, "1").status;
        const s2 = getReelData(m.id, "2").status;
        if (s1 !== st && s2 !== st) return false;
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

    list.innerHTML = items.map(m => {
      const r1 = getReelData(m.id, "1").status;
      const r2 = getReelData(m.id, "2").status;
      const active = m.id === state.selectedModuleId ? "active" : "";
      return `
        <button class="mod-item ${active}" type="button" data-mod-id="${escapeHtml(m.id)}">
          <div class="mod-top">
            <span class="mod-id">${escapeHtml(m.id)}</span>
            <div class="status-pills">
              <span class="mini-pill ${r1}">R1</span>
              <span class="mini-pill ${r2}">R2</span>
            </div>
          </div>
          <div class="mod-title">${escapeHtml(m.title)}</div>
          <div class="mod-sub">${escapeHtml(m.sectionTitle || m.chapterTitle)}</div>
        </button>
      `;
    }).join("");

    list.querySelectorAll("[data-mod-id]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.selectedModuleId = btn.dataset.modId;
        renderModuleList();
        renderEditor();
      });
    });
  }

  function renderEditor() {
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

    document.getElementById("ed-chapter").textContent = mod.chapterTitle || `Cap. ${mod.chapterId}`;
    document.getElementById("ed-id").textContent = `ID ${mod.id}`;
    document.getElementById("ed-duration").textContent = mod.duration || "45–60s reel";
    document.getElementById("ed-title").textContent = mod.title;
    document.getElementById("ed-excerpt").textContent = mod.excerpt || mod.content || "";

    const kpEl = document.getElementById("ed-keypoints");
    kpEl.innerHTML = (mod.keyPoints || []).map(k => `<li>${escapeHtml(k)}</li>`).join("") || "<li>Sin puntos clave registrados.</li>";

    document.querySelectorAll(".reel-tab").forEach(b => {
      b.classList.toggle("active", b.dataset.slot === state.selectedSlot);
    });

    const data = getReelData(mod.id, state.selectedSlot);
    document.getElementById("ed-status").value = data.status || "pendiente";
    document.getElementById("ed-voice").value = data.voice || "es-MX-DaliaNeural";
    document.getElementById("ed-hook").value = data.hook || "";
    document.getElementById("ed-script").value = data.script || "";
    document.getElementById("ed-visuals").value = data.visuals || "";
    document.getElementById("save-hint").textContent = "";
  }

  document.querySelectorAll(".reel-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      state.selectedSlot = btn.dataset.slot;
      renderEditor();
    });
  });

  document.getElementById("btn-save-reel").addEventListener("click", () => {
    if (!state.selectedModuleId) return;
    const key = reelKey(state.selectedModuleId, state.selectedSlot);
    state.saved[key] = {
      status: document.getElementById("ed-status").value,
      voice: document.getElementById("ed-voice").value,
      hook: document.getElementById("ed-hook").value.trim(),
      script: document.getElementById("ed-script").value.trim(),
      visuals: document.getElementById("ed-visuals").value.trim(),
      updatedAt: new Date().toISOString()
    };
    persistState();
    renderModuleList();
    document.getElementById("save-hint").textContent = `✓ Guardado ${state.selectedModuleId} (Reel ${state.selectedSlot})`;
    showToast("Guion guardado en tu navegador");
  });

  document.getElementById("btn-prefill-draft").addEventListener("click", () => {
    const mod = (state.catalog?.modules || []).find(m => m.id === state.selectedModuleId);
    if (!mod) return;
    const isHook = state.selectedSlot === "1";
    const points = (mod.keyPoints || []).slice(0, 3);
    const hook = isHook
      ? `¿Sabías por qué "${mod.title}" es clave en ingeniería y ciencia moderna?`
      : `La forma rápida de entender "${mod.title}" en 45 segundos.`;
    const script = [
      hook,
      "",
      points.length
        ? points.map(p => p.replace(/\.$/, "") + ".").join(" ")
        : mod.excerpt,
      "",
      "Si quieres dominarlo paso a paso y gratis en español e inglés, entra a jovenesstem.com."
    ].join("\n");
    const visuals = "0-3s: Titular Outfit ExtraBold sobre aurora sky/indigo. 3-38s: 3 tarjetas con los puntos clave + subtítulos Whisper. 38-45s: CTA jovenesstem.com.";
    document.getElementById("ed-hook").value = hook;
    document.getElementById("ed-script").value = script;
    document.getElementById("ed-visuals").value = visuals;
    if (document.getElementById("ed-status").value === "pendiente") {
      document.getElementById("ed-status").value = "guion";
    }
    showToast("Borrador cargado — pulsa Guardar cambios");
  });

  const btnGenQwen = document.getElementById("btn-gen-qwen");
  if (btnGenQwen) {
    btnGenQwen.addEventListener("click", async () => {
      if (!state.selectedModuleId) return;
      const voice = document.getElementById("ed-voice").value || "es-MX-DaliaNeural";
      await triggerRemoteJob("generate", { moduleId: state.selectedModuleId, voice });
    });
  }

  const btnRenderMp4 = document.getElementById("btn-render-mp4");
  if (btnRenderMp4) {
    btnRenderMp4.addEventListener("click", async () => {
      if (!state.selectedModuleId) return;
      await triggerRemoteJob("render", { moduleId: state.selectedModuleId, slot: state.selectedSlot });
    });
  }

  function formatBytes(b) {
    if (!b) return "0 B";
    if (b < 1024) return `${b} B`;
    if (b < 1024 * 1024) return `${(b / 1024).toFixed(0)} KB`;
    return `${(b / (1024 * 1024)).toFixed(2)} MB`;
  }

  async function triggerRemoteJob(kind, payload) {
    showToast(kind === "generate" ? "Enviando a Qwen en Mini PC…" : "Iniciando render MP4 en Mini PC…");
    try {
      const res = await fetch(`${MINIPC_API}/api/${kind}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok || !data.ok) {
        showToast(data.error || `Error HTTP ${res.status}`);
        return;
      }
      showToast(kind === "generate" ? `✓ Qwen generando ${payload.moduleId}` : `✓ Renderizando ${payload.moduleId} R${payload.slot}`);
      switchTab("queue");
      await loadRemoteGallery();
      pollJobsWhileRunning();
    } catch (err) {
      showToast("No se pudo conectar con Mini PC yzai");
    }
  }

  let _pollTimer = null;
  function pollJobsWhileRunning() {
    clearTimeout(_pollTimer);
    _pollTimer = setTimeout(async () => {
      const hasRunning = await loadRemoteGallery();
      if (hasRunning) pollJobsWhileRunning();
    }, 3500);
  }

  async function loadRemoteGallery() {
    const galleryEl = document.getElementById("generated-gallery");
    const statusEl = document.getElementById("ssd-status");
    const jobsEl = document.getElementById("jobs-panel");
    if (!galleryEl) return false;
    try {
      const [hRes, fRes, jRes] = await Promise.all([
        fetch(`${MINIPC_API}/api/health`, { cache: "no-store" }),
        fetch(`${MINIPC_API}/api/files`, { cache: "no-store" }),
        fetch(`${MINIPC_API}/api/jobs`, { cache: "no-store" })
      ]);
      const hData = await hRes.json();
      const fData = await fRes.json();
      const jData = await jRes.json();
      const items = fData.items || [];
      const jobs = jData.jobs || [];

      // Populate Verbose Telemetry Console
      const elModel = document.getElementById("tele-model");
      const elEndpoint = document.getElementById("tele-endpoint");
      const elDisk = document.getElementById("tele-disk");
      const elLoad = document.getElementById("tele-load");
      const elTools = document.getElementById("tele-tools");
      const elConsole = document.getElementById("verbose-console");
      if (elModel) elModel.textContent = hData.model || "qwen3.6-35b-a3b";
      if (elEndpoint) elEndpoint.textContent = hData.qwenEndpoint || "http://127.0.0.1:8080/v1";
      if (elDisk) elDisk.textContent = hData.diskFreeGb != null ? `${hData.diskFreeGb} GB / ${hData.diskTotalGb} GB` : "—";
      if (elLoad) elLoad.textContent = `${(hData.loadAvg || []).join(" · ")} (PID ${hData.pid || "—"})`;
      if (elTools && hData.tools) {
        elTools.innerHTML = Object.entries(hData.tools).map(([name, ok]) =>
          `<span class="mini-pill ${ok ? "renderizado" : ""}">${ok ? "✓" : "✕"} ${escapeHtml(name)}</span>`
        ).join("");
      }
      if (elConsole) {
        if (!jobs.length) {
          elConsole.textContent =
            `[${new Date().toLocaleTimeString()}] Mini PC yzai-local conectada.\n` +
            `Modelo: ${hData.model || "qwen3.6-35b-a3b"}\n` +
            `Almacenamiento: ${hData.storage || "/home/yepzhi/reels/exportar"}\n` +
            `Archivos en SSD: ${items.length} reel(s)\n` +
            `Sin trabajos nuevos en esta sesión del servidor. Pulsa "⚡ Generar R1+R2 (Qwen)" o "🎬 Renderizar MP4" para ver cada línea en vivo.`;
        } else {
          elConsole.textContent = jobs.map(j => {
            const head = `=== [${j.status.toUpperCase()}] ${j.kind} · ${j.target} · modelo=${j.model || hData.model || "qwen"} ${j.durationSec != null ? `(${j.durationSec}s)` : ""} ===`;
            const body = (j.log && j.log.length) ? j.log.join("\n") : (j.cmd ? `CMD: ${j.cmd}` : "(sin salida todavía)");
            return `${head}\n${body}`;
          }).join("\n\n");
          elConsole.scrollTop = 0;
        }
      }

      if (statusEl) {
        statusEl.textContent = `● Conectado a Mini PC yzai SSD · ${items.length} reel(s) detectados`;
      }

      const active = jobs.filter(j => j.status === "running");
      if (jobsEl) {
        if (active.length) {
          jobsEl.hidden = false;
          jobsEl.innerHTML = active.map(j => `
            <div>
              <strong>⏳ ${escapeHtml(j.kind === "generate" ? "Qwen generando" : "Renderizando MP4")}: ${escapeHtml(j.target)}</strong>
              ${j.log?.length ? `<div class="jobs-log">${escapeHtml(j.log.slice(-6).join("\n"))}</div>` : ""}
            </div>
          `).join("");
        } else if (jobs[0] && jobs[0].status === "error") {
          jobsEl.hidden = false;
          jobsEl.innerHTML = `<strong>⚠️ Último trabajo con error (${escapeHtml(jobs[0].target)}):</strong> ${escapeHtml(jobs[0].error || "")}`;
        } else {
          jobsEl.hidden = true;
        }
      }

      if (!items.length) {
        galleryEl.innerHTML = `<div class="empty-state">Aún no hay reels en <code>~/reels/exportar/</code>. Pulsa <strong>Generar 0.1</strong> arriba.</div>`;
        return active.length > 0;
      }

      galleryEl.innerHTML = items.map(it => {
        const f = it.files || {};
        const vBust = Math.floor(it.updatedAt || Date.now() / 1000);
        const mp4 = f.mp4 ? `${MINIPC_API}${f.mp4.url}?t=${vBust}` : "";
        return `
          <article class="gen-card">
            <div class="mod-top">
              <span class="mod-id">${escapeHtml(it.moduleId)} · Reel ${it.slot}</span>
              <span class="mini-pill ${mp4 ? "renderizado" : "guion"}">${mp4 ? "MP4 listo" : "Solo guion"}</span>
            </div>
            <div class="mod-title">${escapeHtml(it.title || it.key)}</div>
            ${mp4
              ? `<video class="gen-video" controls preload="metadata" src="${mp4}"></video>`
              : `<div class="gen-placeholder">Guion JSON listo.<br><button class="btn-primary btn-sm" style="margin-top:8px;" type="button" data-remote-render="${escapeHtml(it.moduleId)}" data-remote-slot="${it.slot}">Renderizar MP4</button></div>`
            }
            <div class="gen-links">
              ${f.mp4 ? `<a class="btn-primary btn-sm" href="${MINIPC_API}${f.mp4.url}?download=1">Descargar MP4 (${formatBytes(f.mp4.size)})</a>` : ""}
              ${f.mp3 ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${f.mp3.url}?download=1">MP3</a>` : ""}
              ${f.srt ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${f.srt.url}?download=1">SRT</a>` : ""}
              ${f.json ? `<a class="btn-ghost btn-sm" href="${MINIPC_API}${f.json.url}" target="_blank" rel="noopener">JSON</a>` : ""}
            </div>
          </article>
        `;
      }).join("");

      galleryEl.querySelectorAll("[data-remote-render]").forEach(btn => {
        btn.addEventListener("click", () => {
          triggerRemoteJob("render", { moduleId: btn.dataset.remoteRender, slot: btn.dataset.remoteSlot });
        });
      });

      const navCount = document.getElementById("nav-count-queue");
      if (navCount) navCount.textContent = String(items.length);

      return active.length > 0;
    } catch {
      if (statusEl) statusEl.textContent = "○ Mini PC yzai fuera de línea (reels-api.yepzhi.com)";
      galleryEl.innerHTML = `<div class="empty-state">No se pudo conectar con <code>reels-api.yepzhi.com</code>.</div>`;
      return false;
    }
  }

  document.getElementById("btn-refresh-ssd")?.addEventListener("click", loadRemoteGallery);
  document.getElementById("btn-refresh-verbose")?.addEventListener("click", loadRemoteGallery);
  document.getElementById("btn-quick-gen-01")?.addEventListener("click", () => {
    triggerRemoteJob("generate", { moduleId: "0.1", voice: "es-MX-DaliaNeural" });
  });

  ["search-modules", "filter-chapter", "filter-status"].forEach(id => {
    document.getElementById(id).addEventListener("input", renderModuleList);
    document.getElementById(id).addEventListener("change", renderModuleList);
  });

  // Style Sheet Editor
  const styleEditor = document.getElementById("style-editor");
  styleEditor.value = state.styleText;

  document.getElementById("btn-save-style").addEventListener("click", () => {
    state.styleText = styleEditor.value;
    localStorage.setItem(STYLE_KEY, state.styleText);
    document.getElementById("style-hint").textContent = "✓ Hoja de estilo guardada localmente";
    showToast("ESTILO.md guardado");
  });

  function downloadFile(filename, content, type = "text/plain;charset=utf-8") {
    const blob = new Blob([content], { type });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }

  document.getElementById("btn-download-style").addEventListener("click", () => {
    downloadFile("ESTILO.md", styleEditor.value, "text/markdown;charset=utf-8");
  });

  document.getElementById("btn-export-all").addEventListener("click", () => {
    downloadFile(
      "reels_progreso.json",
      JSON.stringify({ exportedAt: new Date().toISOString(), items: state.saved }, null, 2),
      "application/json"
    );
    showToast("Progreso exportado en JSON");
  });

  document.getElementById("btn-download-queue").addEventListener("click", () => {
    const batch = Object.entries(state.saved)
      .filter(([, v]) => v && v.status === "cola")
      .map(([key, v]) => ({ key, ...v }));
    downloadFile("cola_minipc_yzai.json", JSON.stringify({ generatedAt: new Date().toISOString(), batch }, null, 2), "application/json");
    showToast(`Exportados ${batch.length} reels en cola`);
  });

  // Bootstrap Catalog & Style Sheet
  async function init() {
    try {
      // Load real Qwen-generated ESTILO.md if user has no custom local override
      if (!localStorage.getItem(STYLE_KEY)) {
        try {
          const sRes = await fetch("./estilo.md?v=1.1", { cache: "no-store" });
          if (sRes.ok) {
            const md = await sRes.text();
            if (md.trim().length > 40) {
              state.styleText = md;
              styleEditor.value = md;
            }
          }
        } catch {}
      }

      const res = await fetch("./jsweb_catalog.json");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.catalog = await res.json();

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
      renderModuleList();
      renderEditor();
      updateStatsAndQueue();
      loadRemoteGallery();
    } catch (err) {
      document.getElementById("module-list").innerHTML = `<div class="empty-state">Error cargando catálogo JSweb (${escapeHtml(err.message)}).</div>`;
    }
  }

  init();
})();
