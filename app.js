const MANAGER_ID = 1;
const API_BASE =
  window.location.protocol === "file:" || (window.location.port && window.location.port !== "8000")
    ? "http://127.0.0.1:8000"
    : "";

const state = {
  activeTab: "pick-team",
  bootstrap: null,
  picks: [],
  chips: [],
  manager: null,
  clubsById: {},
  playersById: {},
  selectedPickId: null,
  swapModePickId: null,
  dirtySquad: false,

  // Points state
  pointsGw: 11,
  pointsData: null,
  selectedPointsPickId: null,

  // Transfers state
  transferOutId: null,
  pendingTransfers: [], // [{ out_player_id, in_player_id }]
  marketFilterPos: "ALL",
  marketFilterClub: "ALL",
  marketSearch: "",
  marketSort: "total_points",

  // Leagues state
  leaguesData: null,
  selectedLeagueId: null,

  // Fixtures state
  fixturesGw: 12,
  fixturesData: null,
};

const FORMATIONS = {
  "3-4-3": { GKP: 1, DEF: 3, MID: 4, FWD: 3 },
  "3-5-2": { GKP: 1, DEF: 3, MID: 5, FWD: 2 },
  "4-3-3": { GKP: 1, DEF: 4, MID: 3, FWD: 3 },
  "4-4-2": { GKP: 1, DEF: 4, MID: 4, FWD: 2 },
  "4-5-1": { GKP: 1, DEF: 4, MID: 5, FWD: 1 },
  "5-3-2": { GKP: 1, DEF: 5, MID: 3, FWD: 2 },
  "5-4-1": { GKP: 1, DEF: 5, MID: 4, FWD: 1 },
};

// ---------------------------------------------------------------------------
// API & Utilities
// ---------------------------------------------------------------------------
async function api(url, options = {}) {
  const fullUrl = url.startsWith("http") ? url : `${API_BASE}${url}`;
  const res = await fetch(fullUrl, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const contentType = res.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    throw new Error(
      `Backend API is not reachable at ${API_BASE || window.location.origin}. Start FastAPI on http://127.0.0.1:8000 and open that URL.`
    );
  }
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

function assetUrl(path) {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return `${API_BASE}${path}`;
}

function showToast(message, isError = false) {
  const wrap = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = `toast ${isError ? "error" : ""}`;
  el.textContent = message;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3400);
}

function logoImg(club, cls = "club-logo-sm") {
  const remote = club.logo_remote_url || club.logo_url || "";
  const local = assetUrl(club.logo_local_path || club.logo_local || `/assets/logos/${club.id || club.club_id}.svg`);
  return `<img class="${cls}" src="${remote}" referrerpolicy="no-referrer" alt="${club.short_en || club.club_short || ""}" onerror="this.onerror=null;this.src='${local}';" />`;
}

function formatCairoKickoff(isoStr) {
  if (!isoStr) return "";
  const d = new Date(isoStr);
  return d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) +
    " • " +
    d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
}

function updateHeaderStats() {
  if (!state.manager) return;
  document.getElementById("hdrTeamName").textContent = state.manager.team_name;
  document.getElementById("hdrTotalPts").textContent = `${state.manager.total_points} pts • #${state.manager.overall_rank.toLocaleString()}`;
}

async function loadBootstrap() {
  const data = await api(`/api/bootstrap?manager_id=${MANAGER_ID}`);
  state.bootstrap = data;
  state.manager = data.manager;
  state.picks = data.picks;
  state.chips = data.chips;
  state.clubsById = Object.fromEntries(data.clubs.map((c) => [c.id, c]));
  state.playersById = Object.fromEntries(data.players.map((p) => [p.id, p]));
  if (!state.selectedPickId && state.picks.length) {
    const cap = state.picks.find((p) => p.is_captain) || state.picks[0];
    state.selectedPickId = cap.player_id;
  }
  updateHeaderStats();
}

// ---------------------------------------------------------------------------
// Navigation
// ---------------------------------------------------------------------------
function setActiveTab(tab) {
  state.activeTab = tab;
  document.querySelectorAll(".nav-tab, .mobile-nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tab);
  });
  renderCurrentTab();
}

async function renderCurrentTab() {
  const container = document.getElementById("mainContainer");
  try {
    if (state.activeTab === "pick-team") {
      renderPickTeam(container);
    } else if (state.activeTab === "points") {
      await renderPoints(container);
    } else if (state.activeTab === "transfers") {
      renderTransfers(container);
    } else if (state.activeTab === "leagues") {
      await renderLeagues(container);
    } else if (state.activeTab === "fixtures") {
      await renderFixtures(container);
    }
  } catch (err) {
    showToast(err.message, true);
  }
}

// ---------------------------------------------------------------------------
// 1. PICK TEAM & PITCH VIEW
// ---------------------------------------------------------------------------
function getCurrentFormation() {
  const starters = state.picks.filter((p) => p.is_starter);
  const c = { DEF: 0, MID: 0, FWD: 0 };
  starters.forEach((p) => {
    if (c[p.player.position] !== undefined) c[p.player.position]++;
  });
  return `${c.DEF}-${c.MID}-${c.FWD}`;
}

function applyFormationPreset(formationStr) {
  const target = FORMATIONS[formationStr];
  if (!target) return;
  const gkp = state.picks.filter((p) => p.player.position === "GKP");
  const def = state.picks.filter((p) => p.player.position === "DEF");
  const mid = state.picks.filter((p) => p.player.position === "MID");
  const fwd = state.picks.filter((p) => p.player.position === "FWD");

  const sortPreferred = (arr) =>
    [...arr].sort((a, b) => (b.is_starter - a.is_starter) || (b.player.total_points - a.player.total_points));

  const starters = [
    ...sortPreferred(gkp).slice(0, target.GKP),
    ...sortPreferred(def).slice(0, target.DEF),
    ...sortPreferred(mid).slice(0, target.MID),
    ...sortPreferred(fwd).slice(0, target.FWD),
  ];
  const starterIds = new Set(starters.map((p) => p.player_id));
  const bench = state.picks.filter((p) => !starterIds.has(p.player_id));

  // Keep GKP first on bench
  bench.sort((a, b) => (a.player.position === "GKP" ? -1 : 1) - (b.player.position === "GKP" ? -1 : 1));

  starters.forEach((p, idx) => {
    p.is_starter = true;
    p.bench_order = 0;
    p.slot_index = idx;
  });
  bench.forEach((p, idx) => {
    p.is_starter = false;
    p.bench_order = idx;
    p.slot_index = 11 + idx;
    if (p.is_captain) {
      p.is_captain = false;
      starters[4].is_captain = true;
    }
    if (p.is_vice) {
      p.is_vice = false;
      starters[5].is_vice = true;
    }
  });

  state.dirtySquad = true;
  state.swapModePickId = null;
  renderPickTeam(document.getElementById("mainContainer"));
}

function swapPlayers(pidA, pidB) {
  const a = state.picks.find((p) => p.player_id === pidA);
  const b = state.picks.find((p) => p.player_id === pidB);
  if (!a || !b || a.player_id === b.player_id) return;

  // GKP can only swap with GKP
  if ((a.player.position === "GKP") !== (b.player.position === "GKP")) {
    showToast("Goalkeepers can only be substituted with another Goalkeeper.", true);
    return;
  }

  // Test swap validity if one is starter and one is bench
  if (a.is_starter !== b.is_starter) {
    const nextStarters = state.picks
      .map((p) => {
        if (p.player_id === a.player_id) return { ...p, is_starter: b.is_starter };
        if (p.player_id === b.player_id) return { ...p, is_starter: a.is_starter };
        return p;
      })
      .filter((p) => p.is_starter);

    const cnt = { GKP: 0, DEF: 0, MID: 0, FWD: 0 };
    nextStarters.forEach((p) => cnt[p.player.position]++);
    if (cnt.GKP !== 1 || cnt.DEF < 3 || cnt.MID < 2 || cnt.FWD < 1) {
      showToast("Invalid formation: Starting XI needs at least 3 DEF, 2 MID, and 1 FWD.", true);
      return;
    }
  }

  const tmpStarter = a.is_starter;
  const tmpBench = a.bench_order;
  const tmpSlot = a.slot_index;
  a.is_starter = b.is_starter;
  a.bench_order = b.bench_order;
  a.slot_index = b.slot_index;
  b.is_starter = tmpStarter;
  b.bench_order = tmpBench;
  b.slot_index = tmpSlot;

  // Ensure captain/vice remain in starting XI
  if (!a.is_starter && (a.is_captain || a.is_vice)) {
    b.is_captain = a.is_captain;
    b.is_vice = a.is_vice;
    a.is_captain = false;
    a.is_vice = false;
  } else if (!b.is_starter && (b.is_captain || b.is_vice)) {
    a.is_captain = b.is_captain;
    a.is_vice = b.is_vice;
    b.is_captain = false;
    b.is_vice = false;
  }

  state.dirtySquad = true;
  state.swapModePickId = null;
  state.selectedPickId = b.player_id;
  renderPickTeam(document.getElementById("mainContainer"));
}

function renderPitchToken(pick, { showPoints = false, selectedId = null, swapCandidateId = null } = {}) {
  const p = pick.player;
  const club = state.clubsById[p.club_id];
  const isSel = selectedId === p.player_id;
  const isCand = swapCandidateId && swapCandidateId !== p.player_id;

  let subText = p.next_fixture ? p.next_fixture.label : "";
  let subCls = "";
  if (showPoints) {
    const pts = pick.display_points ?? 0;
    subText = `${pts} pts${pick.multiplier > 1 ? ` (${pick.multiplier}x)` : ""}`;
    subCls = pts >= 8 ? "pts-high" : pts >= 4 ? "pts-mid" : "";
  }

  return `
    <div class="player-token ${isSel ? "selected" : ""} ${isCand ? "swap-candidate" : ""}" data-pid="${p.player_id}">
      <div class="kit-wrap">
        <img class="kit-img" src="${assetUrl(p.kit_path)}" alt="${club.short_en} 26/27 kit" />
        ${pick.is_captain ? `<span class="armband-badge captain">C</span>` : ""}
        ${pick.is_vice ? `<span class="armband-badge vice">V</span>` : ""}
        <span class="token-club-dot">${logoImg(club, "club-logo-xs")}</span>
      </div>
      <div class="token-name" title="${p.name}">${p.short_name}</div>
      <div class="token-sub ${subCls}">${subText}</div>
    </div>
  `;
}

function renderPickTeam(container) {
  const m = state.manager;
  const gwInfo = state.bootstrap.gameweeks.find((g) => g.gw === state.bootstrap.season.current_gw);
  const formation = getCurrentFormation();
  const starters = state.picks.filter((p) => p.is_starter);
  const bench = state.picks.filter((p) => !p.is_starter).sort((a, b) => a.bench_order - b.bench_order);

  const byPos = {
    GKP: starters.filter((p) => p.player.position === "GKP"),
    DEF: starters.filter((p) => p.player.position === "DEF"),
    MID: starters.filter((p) => p.player.position === "MID"),
    FWD: starters.filter((p) => p.player.position === "FWD"),
  };

  const selectedPick = state.picks.find((p) => p.player_id === state.selectedPickId) || starters[0];
  const sp = selectedPick.player;
  const spClub = state.clubsById[sp.club_id];

  container.innerHTML = `
    <section class="gw-banner">
      <div class="gw-banner-left">
        <div>
          <div class="gw-title-row">
            <h1 class="gw-title">Gameweek ${m ? state.bootstrap.season.current_gw : 12}</h1>
            <span class="status-pill open">${gwInfo ? gwInfo.status : "OPEN"}</span>
            ${m.active_chip ? `<span class="status-pill live">CHIP: ${m.active_chip.replace("_", " ").toUpperCase()}</span>` : ""}
          </div>
          <p class="gw-meta">Deadline: ${formatCairoKickoff(gwInfo?.deadline)} • Select your starting 11, captain &amp; bench order</p>
        </div>
      </div>

      <div class="gw-stats-group">
        <div class="stat-box">
          <span class="stat-label">Squad Value</span>
          <span class="stat-value">${m.squad_value.toFixed(1)}M</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">In Bank</span>
          <span class="stat-value emerald">${m.bank.toFixed(1)}M</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">Free Transfers</span>
          <span class="stat-value">${m.free_transfers >= 99 ? "∞" : m.free_transfers}</span>
        </div>
        <button class="btn-primary" id="saveTeamBtn">${state.dirtySquad ? "Save Team *" : "Save Team"}</button>
      </div>
    </section>

    <div class="workspace-grid">
      <aside class="sidebar-stack">
        <!-- Modifiers & Chips -->
        <div class="card">
          <div class="card-title-row">
            <h2 class="card-title">Modifiers &amp; Chips</h2>
            <span class="card-subtitle">1 per GW</span>
          </div>
          <div class="chips-grid">
            ${state.chips
              .map(
                (c) => `
              <button class="chip-card ${c.status === "ACTIVE" ? "active" : ""} ${c.status === "USED" ? "used" : ""}"
                      data-chip="${c.chip_key}" ${c.status === "USED" ? "disabled" : ""}>
                <div class="chip-top">
                  <span>${c.chip_name}</span>
                  <span class="chip-status">${c.status}</span>
                </div>
                <div class="chip-desc">${c.description}</div>
              </button>
            `
              )
              .join("")}
          </div>
        </div>

        <!-- Selected Player Inspector -->
        <div class="card">
          <div class="card-title-row">
            <h2 class="card-title">Selected Player</h2>
            <span class="pos-badge pos-${sp.position}">${sp.position}</span>
          </div>
          <div class="inspector-header">
            <img class="inspector-kit" src="${assetUrl(sp.kit_path)}" alt="${spClub.short_en} kit" />
            <div>
              <div class="inspector-name">${sp.name}</div>
              <div class="inspector-club-row">
                ${logoImg(spClub, "club-logo-xs")}
                <span>${spClub.name_en} • #${sp.shirt_number}</span>
              </div>
              <div class="card-subtitle" style="margin-top:3px;">Next: ${sp.next_fixture.label}</div>
            </div>
          </div>

          <div class="inspector-metrics">
            <div class="metric-tile"><div class="m-lbl">Price</div><div class="m-val">${sp.price.toFixed(1)}M</div></div>
            <div class="metric-tile"><div class="m-lbl">Form</div><div class="m-val">${sp.form.toFixed(1)}</div></div>
            <div class="metric-tile"><div class="m-lbl">Total</div><div class="m-val">${sp.total_points}</div></div>
            <div class="metric-tile"><div class="m-lbl">Own%</div><div class="m-val">${sp.ownership}%</div></div>
          </div>

          <div class="inspector-actions">
            <button class="btn-chip-sm ${selectedPick.is_captain ? "active" : ""}" id="setCaptainBtn" ${!selectedPick.is_starter ? "disabled" : ""}>
              Captain (C)
            </button>
            <button class="btn-chip-sm ${selectedPick.is_vice ? "active" : ""}" id="setViceBtn" ${!selectedPick.is_starter ? "disabled" : ""}>
              Vice (V)
            </button>
            <button class="btn-chip-sm ${state.swapModePickId === sp.id ? "active" : ""}" id="toggleSwapBtn">
              ${state.swapModePickId === sp.id ? "Cancel Swap" : "Substitute"}
            </button>
          </div>
        </div>

        <!-- Compact Squad List -->
        <div class="card">
          <div class="card-title-row">
            <h2 class="card-title">Squad List (15)</h2>
            <span class="card-subtitle">Click to inspect</span>
          </div>
          <div class="squad-compact-list">
            ${state.picks
              .map((pk) => {
                const c = state.clubsById[pk.player.club_id];
                return `
                <div class="squad-compact-item ${pk.player_id === state.selectedPickId ? "selected" : ""}" data-pid="${pk.player_id}">
                  <div class="squad-compact-left">
                    ${logoImg(c, "club-logo-xs")}
                    <span class="pos-badge pos-${pk.player.position}">${pk.player.position}</span>
                    <span class="squad-compact-name">${pk.player.short_name}${pk.is_captain ? " (C)" : pk.is_vice ? " (V)" : ""}</span>
                  </div>
                  <span class="card-subtitle">${pk.is_starter ? pk.player.next_fixture.opponent_short : "BENCH"} • ${pk.player.price.toFixed(1)}M</span>
                </div>
              `;
              })
              .join("")}
          </div>
        </div>
      </aside>

      <!-- Pitch View -->
      <section class="card pitch-card">
        <div class="pitch-toolbar">
          <div>
            <h2 class="card-title">Starting XI • ${formation}</h2>
            <p class="card-subtitle">${state.swapModePickId ? "Select another player on the pitch or bench to complete substitution" : "Click any player to inspect, set Captain, or substitute"}</p>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <label for="formationSelect" class="card-subtitle">Formation</label>
            <select id="formationSelect" class="formation-select">
              ${Object.keys(FORMATIONS)
                .map((f) => `<option value="${f}" ${f === formation ? "selected" : ""}>${f}</option>`)
                .join("")}
            </select>
          </div>
        </div>

        <div class="pitch-board">
          <div class="pitch-penalty-top"></div>
          <div class="pitch-center-circle"></div>
          <div class="pitch-penalty-bottom"></div>

          <div class="pitch-row">${byPos.GKP.map((pk) => renderPitchToken(pk, { selectedId: state.selectedPickId, swapCandidateId: state.swapModePickId })).join("")}</div>
          <div class="pitch-row">${byPos.DEF.map((pk) => renderPitchToken(pk, { selectedId: state.selectedPickId, swapCandidateId: state.swapModePickId })).join("")}</div>
          <div class="pitch-row">${byPos.MID.map((pk) => renderPitchToken(pk, { selectedId: state.selectedPickId, swapCandidateId: state.swapModePickId })).join("")}</div>
          <div class="pitch-row">${byPos.FWD.map((pk) => renderPitchToken(pk, { selectedId: state.selectedPickId, swapCandidateId: state.swapModePickId })).join("")}</div>
        </div>

        <div class="bench-tray">
          <div class="bench-header">
            <span>Substitutes Bench</span>
            <span>Auto-sub priority: GKP → 1 → 2 → 3</span>
          </div>
          <div class="bench-grid">
            ${bench
              .map(
                (pk, idx) => `
              <div class="bench-slot">
                <div class="bench-slot-label">${idx === 0 ? "GKP" : `Sub ${idx}`}</div>
                ${renderPitchToken(pk, { selectedId: state.selectedPickId, swapCandidateId: state.swapModePickId })}
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      </section>
    </div>
  `;

  // Bind Events
  container.querySelectorAll("[data-pid]").forEach((el) => {
    el.addEventListener("click", () => {
      const pid = Number(el.dataset.pid);
      if (state.swapModePickId && state.swapModePickId !== pid) {
        swapPlayers(state.swapModePickId, pid);
      } else {
        state.selectedPickId = pid;
        renderPickTeam(container);
      }
    });
  });

  document.getElementById("formationSelect").addEventListener("change", (e) => {
    applyFormationPreset(e.target.value);
  });

  document.getElementById("toggleSwapBtn").addEventListener("click", () => {
    state.swapModePickId = state.swapModePickId === sp.id ? null : sp.id;
    renderPickTeam(container);
  });

  document.getElementById("setCaptainBtn").addEventListener("click", () => {
    if (!selectedPick.is_starter) return;
    state.picks.forEach((pk) => {
      if (pk.player_id === sp.id) {
        if (pk.is_vice) pk.is_vice = false;
        pk.is_captain = true;
      } else {
        pk.is_captain = false;
      }
    });
    if (!state.picks.some((pk) => pk.is_vice && pk.is_starter)) {
      const fallback = state.picks.find((pk) => pk.is_starter && !pk.is_captain);
      if (fallback) fallback.is_vice = true;
    }
    state.dirtySquad = true;
    renderPickTeam(container);
  });

  document.getElementById("setViceBtn").addEventListener("click", () => {
    if (!selectedPick.is_starter) return;
    state.picks.forEach((pk) => {
      if (pk.player_id === sp.id) {
        if (pk.is_captain) pk.is_captain = false;
        pk.is_vice = true;
      } else {
        pk.is_vice = false;
      }
    });
    if (!state.picks.some((pk) => pk.is_captain && pk.is_starter)) {
      const fallback = state.picks.find((pk) => pk.is_starter && !pk.is_vice);
      if (fallback) fallback.is_captain = true;
    }
    state.dirtySquad = true;
    renderPickTeam(container);
  });

  container.querySelectorAll("[data-chip]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        const res = await api(`/api/squad/${MANAGER_ID}/chip`, {
          method: "POST",
          body: JSON.stringify({ chip_key: btn.dataset.chip }),
        });
        state.chips = res.chips;
        state.manager = res.manager;
        updateHeaderStats();
        showToast("Chip status updated!");
        renderPickTeam(container);
      } catch (err) {
        showToast(err.message, true);
      }
    });
  });

  document.getElementById("saveTeamBtn").addEventListener("click", async () => {
    try {
      const payload = {
        formation: getCurrentFormation(),
        picks: state.picks.map((pk) => ({
          player_id: pk.player_id,
          slot_index: pk.slot_index,
          is_starter: pk.is_starter,
          bench_order: pk.bench_order,
          is_captain: pk.is_captain,
          is_vice: pk.is_vice,
        })),
      };
      const res = await api(`/api/squad/${MANAGER_ID}/save`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      state.picks = res.picks;
      state.manager = res.manager;
      state.dirtySquad = false;
      updateHeaderStats();
      showToast(`Team saved (${res.formation})!`);
      renderPickTeam(container);
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

// ---------------------------------------------------------------------------
// 2. POINTS & LIVE PITCH
// ---------------------------------------------------------------------------
async function renderPoints(container) {
  const data = await api(`/api/points/${MANAGER_ID}?gw=${state.pointsGw}`);
  state.pointsData = data;
  const picks = data.picks;
  if (!state.selectedPointsPickId && picks.length) {
    state.selectedPointsPickId = (picks.find((p) => p.is_captain) || picks[0]).player_id;
  }

  const starters = picks.filter((p) => p.is_starter);
  const bench = picks.filter((p) => !p.is_starter).sort((a, b) => a.bench_order - b.bench_order);
  const byPos = {
    GKP: starters.filter((p) => p.player.position === "GKP"),
    DEF: starters.filter((p) => p.player.position === "DEF"),
    MID: starters.filter((p) => p.player.position === "MID"),
    FWD: starters.filter((p) => p.player.position === "FWD"),
  };

  const sel = picks.find((p) => p.player_id === state.selectedPointsPickId) || starters[0];
  const st = sel.gw_stats;
  const selClub = state.clubsById[sel.player.club_id];
  const gwObj = data.gameweek;

  container.innerHTML = `
    <section class="gw-banner">
      <div class="gw-banner-left">
        <div class="points-hero-box">
          <div class="points-hero-num">${data.gw_total_points}</div>
          <div class="points-hero-lbl">PTS</div>
        </div>
        <div>
          <div class="gw-title-row">
            <h1 class="gw-title">${gwObj.name} ${gwObj.status === "LIVE" ? "Live" : "Points"}</h1>
            <span class="status-pill ${gwObj.status === "LIVE" ? "live" : "finished"}">${gwObj.status}</span>
          </div>
          <p class="gw-meta">${data.manager.team_name} • Formation ${data.manager.formation}</p>
        </div>
      </div>

      <div class="gw-stats-group">
        <div class="stat-box">
          <span class="stat-label">Average</span>
          <span class="stat-value">${gwObj.average_pts}</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">Highest</span>
          <span class="stat-value emerald">${gwObj.highest_pts}</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">GW Rank</span>
          <span class="stat-value">#${data.manager.overall_rank.toLocaleString()}</span>
        </div>
        <div style="display:flex;gap:8px;align-items:center;">
          <button class="btn-chip-sm ${state.pointsGw === 11 ? "active" : ""}" id="ptsGw11Btn">GW 11</button>
          <button class="btn-chip-sm ${state.pointsGw === 12 ? "active" : ""}" id="ptsGw12Btn">GW 12</button>
          <button class="btn-primary" id="simLiveGwBtn">Simulate Live GW12</button>
        </div>
      </div>
    </section>

    <div class="workspace-grid">
      <aside class="sidebar-stack">
        <!-- Player Breakdown -->
        <div class="card">
          <div class="card-title-row">
            <h2 class="card-title">${sel.player.name}</h2>
            <span class="status-pill open">${sel.display_points} pts</span>
          </div>
          <div class="inspector-header">
            <img class="inspector-kit" src="${assetUrl(sel.player.kit_path)}" alt="${selClub.short_en} kit" />
            <div>
              <div class="inspector-club-row">
                ${logoImg(selClub, "club-logo-xs")}
                <span>${selClub.name_en} • ${sel.player.position}</span>
              </div>
              <div class="card-subtitle" style="margin-top:4px;">
                ${st.is_home ? "vs" : "@"} ${st.opponent_short} • Multiplier: ${sel.multiplier}x
              </div>
            </div>
          </div>
          <div class="breakdown-list">
            <div class="breakdown-row"><span>Minutes played</span><strong>${st.minutes}'</strong></div>
            <div class="breakdown-row"><span>Goals scored</span><strong>${st.goals}</strong></div>
            <div class="breakdown-row"><span>Assists</span><strong>${st.assists}</strong></div>
            <div class="breakdown-row"><span>Clean sheet</span><strong>${st.clean_sheet ? "Yes" : "No"}</strong></div>
            <div class="breakdown-row"><span>Saves</span><strong>${st.saves}</strong></div>
            <div class="breakdown-row"><span>Bonus points (BPS)</span><strong>+${st.bonus}</strong></div>
          </div>
        </div>

        <!-- Best This Week -->
        <div class="card">
          <div class="card-title-row">
            <h2 class="card-title">Best This Week</h2>
            <span class="card-subtitle">GW ${state.pointsGw}</span>
          </div>
          <div class="breakdown-list">
            ${
              data.top_scorers.length
                ? data.top_scorers
                    .map(
                      (t) => `
                <div class="breakdown-row">
                  <div style="display:flex;align-items:center;gap:8px;">
                    <img class="kit-mini" src="${assetUrl(t.kit_path)}" alt="" />
                    <div>
                      <div style="font-weight:700;font-size:12.5px;">${t.short_name}</div>
                      <div style="font-size:10.5px;color:var(--text-secondary);">${t.club_short} • ${t.position}</div>
                    </div>
                  </div>
                  <strong style="color:#34d399;">${t.points} pts</strong>
                </div>
              `
                    )
                    .join("")
                : `<p class="card-subtitle">GW ${state.pointsGw} hasn't kicked off yet. Click "Simulate Live GW12" to stream live scores!</p>`
            }
          </div>
        </div>
      </aside>

      <section class="card pitch-card">
        <div class="pitch-toolbar">
          <h2 class="card-title">Live Pitch View</h2>
          <span class="card-subtitle">Click a player to inspect GW${state.pointsGw} points breakdown</span>
        </div>

        <div class="pitch-board">
          <div class="pitch-penalty-top"></div>
          <div class="pitch-center-circle"></div>
          <div class="pitch-penalty-bottom"></div>

          <div class="pitch-row">${byPos.GKP.map((pk) => renderPitchToken(pk, { showPoints: true, selectedId: state.selectedPointsPickId })).join("")}</div>
          <div class="pitch-row">${byPos.DEF.map((pk) => renderPitchToken(pk, { showPoints: true, selectedId: state.selectedPointsPickId })).join("")}</div>
          <div class="pitch-row">${byPos.MID.map((pk) => renderPitchToken(pk, { showPoints: true, selectedId: state.selectedPointsPickId })).join("")}</div>
          <div class="pitch-row">${byPos.FWD.map((pk) => renderPitchToken(pk, { showPoints: true, selectedId: state.selectedPointsPickId })).join("")}</div>
        </div>

        <div class="bench-tray">
          <div class="bench-header">
            <span>Bench (${data.manager.active_chip === "bench_boost" ? "Bench Boost Active!" : "Unused Points"})</span>
            <span>${bench.reduce((acc, b) => acc + b.display_points, 0)} pts on bench</span>
          </div>
          <div class="bench-grid">
            ${bench
              .map(
                (pk, idx) => `
              <div class="bench-slot">
                <div class="bench-slot-label">${idx === 0 ? "GKP" : `Sub ${idx}`}</div>
                ${renderPitchToken(pk, { showPoints: true, selectedId: state.selectedPointsPickId })}
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      </section>
    </div>
  `;

  container.querySelectorAll("[data-pid]").forEach((el) => {
    el.addEventListener("click", () => {
      state.selectedPointsPickId = Number(el.dataset.pid);
      renderPoints(container);
    });
  });

  document.getElementById("ptsGw11Btn").addEventListener("click", () => {
    state.pointsGw = 11;
    renderPoints(container);
  });
  document.getElementById("ptsGw12Btn").addEventListener("click", () => {
    state.pointsGw = 12;
    renderPoints(container);
  });
  document.getElementById("simLiveGwBtn").addEventListener("click", async () => {
    try {
      await api(`/api/admin/simulate-gw/12?manager_id=${MANAGER_ID}`, { method: "POST" });
      state.pointsGw = 12;
      showToast("Gameweek 12 live matchday scores & points updated!");
      await renderPoints(container);
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

// ---------------------------------------------------------------------------
// 3. TRANSFERS & PLAYER MARKET
// ---------------------------------------------------------------------------
function getEffectiveSquadAndBank() {
  let bank = state.manager.bank;
  const outIds = new Set(state.pendingTransfers.map((t) => t.out_player_id));
  const inIds = new Set(state.pendingTransfers.map((t) => t.in_player_id));

  const effectivePicks = state.picks.map((pk) => {
    const match = state.pendingTransfers.find((t) => t.out_player_id === pk.player_id);
    if (!match) return { ...pk, pendingIn: false };
    const pIn = state.playersById[match.in_player_id];
    bank = Number((bank + pk.player.price - pIn.price).toFixed(1));
    return { ...pk, player_id: pIn.id, player: pIn, pendingIn: true, replacedName: pk.player.short_name };
  });

  const isFreeChip = state.manager.active_chip === "wildcard" || state.manager.active_chip === "free_hit";
  const paid = isFreeChip ? 0 : Math.max(0, state.pendingTransfers.length - state.manager.free_transfers);
  const cost = paid * 4;

  return { effectivePicks, bank, cost, outIds, inIds };
}

function renderTransfers(container) {
  const { effectivePicks, bank, cost } = getEffectiveSquadAndBank();
  const effectiveIds = new Set(effectivePicks.map((p) => p.player_id));
  const selectedOutPick = effectivePicks.find((p) => p.player_id === state.transferOutId) || null;

  // Club counts in current effective squad
  const clubCounts = {};
  effectivePicks.forEach((p) => {
    clubCounts[p.player.club_id] = (clubCounts[p.player.club_id] || 0) + 1;
  });

  // Filter Player Market
  const q = state.marketSearch.trim().toLowerCase();
  const posFilter = selectedOutPick ? selectedOutPick.player.position : state.marketFilterPos;
  let marketPlayers = state.bootstrap.players.filter((p) => {
    if (posFilter !== "ALL" && p.position !== posFilter) return false;
    if (state.marketFilterClub !== "ALL" && p.club_id !== state.marketFilterClub) return false;
    if (q && !p.name.toLowerCase().includes(q) && !p.club_name.toLowerCase().includes(q) && !p.short_name.toLowerCase().includes(q)) {
      return false;
    }
    return true;
  });

  marketPlayers.sort((a, b) => {
    if (state.marketSort === "price_desc") return b.price - a.price;
    if (state.marketSort === "price_asc") return a.price - b.price;
    if (state.marketSort === "form") return b.form - a.form;
    return b.total_points - a.total_points;
  });

  container.innerHTML = `
    <section class="gw-banner">
      <div>
        <div class="gw-title-row">
          <h1 class="gw-title">Transfers &amp; Player Market</h1>
          <span class="status-pill open">GW ${state.bootstrap.season.current_gw}</span>
        </div>
        <p class="gw-meta">Click a player in your squad on the left, then sign a replacement from the 2026/27 EPL market.</p>
      </div>

      <div class="gw-stats-group">
        <div class="stat-box">
          <span class="stat-label">Free Transfers</span>
          <span class="stat-value">${state.manager.free_transfers >= 99 ? "∞" : state.manager.free_transfers}</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">Cost</span>
          <span class="stat-value ${cost > 0 ? "crimson" : ""}">${cost > 0 ? `-${cost} pts` : "0 pts"}</span>
        </div>
        <div class="stat-box">
          <span class="stat-label">In Bank</span>
          <span class="stat-value ${bank < 0 ? "crimson" : "emerald"}">${bank.toFixed(1)}M</span>
        </div>
        <button class="btn-secondary" id="resetTxBtn" ${!state.pendingTransfers.length ? "disabled" : ""}>Reset</button>
        <button class="btn-primary" id="confirmTxBtn" ${!state.pendingTransfers.length || bank < 0 ? "disabled" : ""}>
          Confirm Transfers (${state.pendingTransfers.length})
        </button>
      </div>
    </section>

    <div class="workspace-grid wide-right">
      <!-- Left: Your Squad -->
      <div class="card">
        <div class="card-title-row">
          <h2 class="card-title">Your Squad (Click to Replace)</h2>
          <span class="card-subtitle">${selectedOutPick ? `Replacing ${selectedOutPick.player.short_name} (${selectedOutPick.player.position})` : "Select slot"}</span>
        </div>
        <div style="display:flex;flex-direction:column;gap:6px;">
          ${effectivePicks
            .map((pk) => {
              const p = pk.player;
              const club = state.clubsById[p.club_id];
              const isSelected = state.transferOutId === p.id;
              return `
              <div class="squad-compact-item ${isSelected ? "selected" : ""}" data-out-pid="${p.id}" style="padding:8px 10px;">
                <div class="squad-compact-left">
                  <img class="kit-mini" src="${assetUrl(p.kit_path)}" alt="" />
                  <div>
                    <div style="font-weight:700;font-size:12.5px;">
                      ${p.short_name} ${pk.pendingIn ? `<span style="color:#34d399;font-size:10px;">(NEW)</span>` : ""}
                    </div>
                    <div style="font-size:10.5px;color:var(--text-secondary);">
                      <span class="pos-badge pos-${p.position}">${p.position}</span> ${club.short_en} • Form ${p.form}
                    </div>
                  </div>
                </div>
                <div style="text-align:right;">
                  <div style="font-weight:800;font-size:12.5px;">${p.price.toFixed(1)}M</div>
                  <div style="font-size:10.5px;color:var(--text-muted);">${p.total_points} pts</div>
                </div>
              </div>
            `;
            })
            .join("")}
        </div>
      </div>

      <!-- Right: Player Market -->
      <div class="card">
        <div class="card-title-row">
          <h2 class="card-title">Player Market (${marketPlayers.length})</h2>
          ${selectedOutPick ? `<button class="btn-chip-sm" id="clearOutSelectionBtn">Clear ${selectedOutPick.player.position} lock</button>` : ""}
        </div>

        <div class="market-controls">
          <input class="search-input" id="marketSearchInput" type="text" placeholder="Search player or club..." value="${state.marketSearch}" />
          <select class="select-input" id="marketClubSelect">
            <option value="ALL">All 20 Clubs</option>
            ${state.bootstrap.clubs.map((c) => `<option value="${c.id}" ${state.marketFilterClub === c.id ? "selected" : ""}>${c.name_en}</option>`).join("")}
          </select>
          <select class="select-input" id="marketSortSelect">
            <option value="total_points" ${state.marketSort === "total_points" ? "selected" : ""}>Sort: Total Pts</option>
            <option value="form" ${state.marketSort === "form" ? "selected" : ""}>Sort: Form</option>
            <option value="price_desc" ${state.marketSort === "price_desc" ? "selected" : ""}>Sort: Price High</option>
            <option value="price_asc" ${state.marketSort === "price_asc" ? "selected" : ""}>Sort: Price Low</option>
          </select>
        </div>

        <div class="filter-pills">
          ${["ALL", "GKP", "DEF", "MID", "FWD"]
            .map((pos) => `<button class="filter-pill ${posFilter === pos ? "active" : ""}" data-pos="${pos}">${pos === "ALL" ? "All" : pos}</button>`)
            .join("")}
        </div>

        <div class="market-table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Player</th>
                <th>Price</th>
                <th>Form</th>
                <th>Pts</th>
                <th>Own%</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              ${marketPlayers
                .slice(0, 60)
                .map((p) => {
                  const club = state.clubsById[p.club_id];
                  const inSquad = effectiveIds.has(p.id);
                  const clubFull = (clubCounts[p.club_id] || 0) >= 3 && (!selectedOutPick || selectedOutPick.player.club_id !== p.club_id);
                  const maxBudget = selectedOutPick ? bank + selectedOutPick.player.price : bank;
                  const tooExpensive = selectedOutPick && p.price > maxBudget + 0.001;
                  const canSign = selectedOutPick && !inSquad && !clubFull && !tooExpensive && selectedOutPick.player.position === p.position;

                  return `
                  <tr>
                    <td>
                      <div class="player-cell">
                        <img class="kit-mini" src="${assetUrl(p.kit_path)}" alt="" />
                        ${logoImg(club, "club-logo-xs")}
                        <div>
                          <div style="font-weight:700;">${p.name}</div>
                          <div style="font-size:11px;color:var(--text-secondary);">
                            <span class="pos-badge pos-${p.position}">${p.position}</span> ${club.short_en} • ${p.next_fixture.label}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td><strong>${p.price.toFixed(1)}M</strong></td>
                    <td>${p.form.toFixed(1)}</td>
                    <td><strong>${p.total_points}</strong></td>
                    <td>${p.ownership}%</td>
                    <td>
                      <button class="sign-btn" data-sign-pid="${p.id}" ${!canSign ? "disabled" : ""}
                        title="${inSquad ? "In squad" : clubFull ? "Max 3 per club" : tooExpensive ? "Insufficient funds" : "Sign player"}">
                        ${inSquad ? "Owned" : "+ Sign"}
                      </button>
                    </td>
                  </tr>
                `;
                })
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;

  container.querySelectorAll("[data-out-pid]").forEach((el) => {
    el.addEventListener("click", () => {
      const pid = Number(el.dataset.outPid);
      state.transferOutId = state.transferOutId === pid ? null : pid;
      renderTransfers(container);
    });
  });

  const clearBtn = document.getElementById("clearOutSelectionBtn");
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      state.transferOutId = null;
      renderTransfers(container);
    });
  }

  document.getElementById("marketSearchInput").addEventListener("input", (e) => {
    state.marketSearch = e.target.value;
    renderTransfers(container);
    const inp = document.getElementById("marketSearchInput");
    inp.focus();
    inp.setSelectionRange(inp.value.length, inp.value.length);
  });

  document.getElementById("marketClubSelect").addEventListener("change", (e) => {
    state.marketFilterClub = e.target.value;
    renderTransfers(container);
  });

  document.getElementById("marketSortSelect").addEventListener("change", (e) => {
    state.marketSort = e.target.value;
    renderTransfers(container);
  });

  container.querySelectorAll("[data-pos]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.transferOutId = null;
      state.marketFilterPos = btn.dataset.pos;
      renderTransfers(container);
    });
  });

  container.querySelectorAll("[data-sign-pid]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!selectedOutPick) return;
      const inPid = Number(btn.dataset.signPid);
      // Find original squad player ID if replacing an already staged player
      const existingIdx = state.pendingTransfers.findIndex((t) => t.in_player_id === selectedOutPick.player_id);
      if (existingIdx >= 0) {
        const origOut = state.pendingTransfers[existingIdx].out_player_id;
        if (origOut === inPid) {
          state.pendingTransfers.splice(existingIdx, 1);
        } else {
          state.pendingTransfers[existingIdx].in_player_id = inPid;
        }
      } else {
        state.pendingTransfers.push({ out_player_id: selectedOutPick.player_id, in_player_id: inPid });
      }
      state.transferOutId = null;
      renderTransfers(container);
    });
  });

  document.getElementById("resetTxBtn").addEventListener("click", () => {
    state.pendingTransfers = [];
    state.transferOutId = null;
    renderTransfers(container);
  });

  document.getElementById("confirmTxBtn").addEventListener("click", async () => {
    try {
      const res = await api(`/api/transfers/${MANAGER_ID}`, {
        method: "POST",
        body: JSON.stringify({ transfers: state.pendingTransfers }),
      });
      state.picks = res.picks;
      state.manager = res.manager;
      state.pendingTransfers = [];
      state.transferOutId = null;
      updateHeaderStats();
      showToast(`Transfers confirmed!${res.cost_pts ? ` (-${res.cost_pts} pts)` : ""}`);
      renderTransfers(container);
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

// ---------------------------------------------------------------------------
// 4. LEAGUES & STANDINGS
// ---------------------------------------------------------------------------
async function renderLeagues(container) {
  const data = await api(`/api/leagues/${MANAGER_ID}`);
  state.leaguesData = data;
  if (!state.selectedLeagueId && data.leagues.length) {
    state.selectedLeagueId = data.leagues[0].id;
  }
  const activeLeague = data.leagues.find((l) => l.id === state.selectedLeagueId) || data.leagues[0];
  const h2h = data.h2h_matchup;

  container.innerHTML = `
    <section class="gw-banner">
      <div>
        <div class="gw-title-row">
          <h1 class="gw-title">Leagues &amp; Standings</h1>
          <span class="status-pill open">${data.leagues.length} Active</span>
        </div>
        <p class="gw-meta">Compete in Classic, Head-to-Head, and Global Egyptian Premier League mini-leagues.</p>
      </div>
      <button class="btn-primary" id="openLeagueModalBtn">+ Create / Join League</button>
    </section>

    <div class="workspace-grid">
      <aside class="sidebar-stack">
        <div class="card">
          <div class="card-title-row">
            <h2 class="card-title">Your Leagues</h2>
          </div>
          ${data.leagues
            .map(
              (l) => `
            <div class="league-list-item ${l.id === activeLeague.id ? "active" : ""}" data-lid="${l.id}">
              <div>
                <div style="font-weight:700;font-size:13px;">${l.name}</div>
                <div style="font-size:11px;color:var(--text-secondary);">${l.league_type} • Code: <code>${l.invite_code}</code></div>
              </div>
              <div style="text-align:right;">
                <div style="font-weight:800;font-size:14px;color:#34d399;">#${l.user_rank || "-"}</div>
                <div style="font-size:10px;color:var(--text-muted);">${l.members.length} teams</div>
              </div>
            </div>
          `
            )
            .join("")}
        </div>

        ${
          h2h
            ? `
          <div class="h2h-card">
            <div class="card-title-row" style="margin-bottom:4px;">
              <h2 class="card-title">Head-to-Head Duel</h2>
              <span class="status-pill live">GW ${h2h.gw}</span>
            </div>
            <p class="card-subtitle">${h2h.league_name}</p>
            <div class="h2h-teams">
              <div>
                <div style="font-weight:800;font-size:13px;">${h2h.home.team_name}</div>
                <div style="font-size:11px;color:var(--text-secondary);">${h2h.home.manager_name}</div>
              </div>
              <div class="h2h-score">${h2h.home.gw_points} - ${h2h.away.gw_points}</div>
              <div>
                <div style="font-weight:800;font-size:13px;">${h2h.away.team_name}</div>
                <div style="font-size:11px;color:var(--text-secondary);">${h2h.away.manager_name}</div>
              </div>
            </div>
          </div>
        `
            : ""
        }
      </aside>

      <section class="card">
        <div class="card-title-row">
          <div>
            <h2 class="card-title">${activeLeague.name}</h2>
            <p class="card-subtitle">Invite Code: <strong>${activeLeague.invite_code}</strong> • ${activeLeague.league_type} Scoring</p>
          </div>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Team &amp; Manager</th>
              <th>GW</th>
              <th>Total</th>
            </tr>
          </thead>
          <tbody>
            ${activeLeague.members
              .map(
                (m) => `
              <tr class="${m.is_user ? "user-row" : ""}">
                <td><strong>#${m.rank}</strong></td>
                <td>
                  <div style="font-weight:700;">${m.team_name}</div>
                  <div style="font-size:11px;color:var(--text-secondary);">${m.manager_name}</div>
                </td>
                <td>${m.gw_points}</td>
                <td><strong>${m.total_points}</strong></td>
              </tr>
            `
              )
              .join("")}
          </tbody>
        </table>
      </section>
    </div>
  `;

  container.querySelectorAll("[data-lid]").forEach((el) => {
    el.addEventListener("click", () => {
      state.selectedLeagueId = Number(el.dataset.lid);
      renderLeagues(container);
    });
  });

  document.getElementById("openLeagueModalBtn").addEventListener("click", openCreateJoinLeagueModal);
}

// ---------------------------------------------------------------------------
// 5. FIXTURES & FDR
// ---------------------------------------------------------------------------
async function renderFixtures(container) {
  const data = await api(`/api/fixtures?gw=${state.fixturesGw}`);
  state.fixturesData = data;

  container.innerHTML = `
    <section class="gw-banner">
      <div>
        <div class="gw-title-row">
          <h1 class="gw-title">Gameweek ${data.gw} Fixtures &amp; FDR</h1>
          <span class="status-pill open">2026/27 ORA League</span>
        </div>
        <p class="gw-meta">All kickoff times in Cairo Time (EET +02:00) • Difficulty scale: 1 (Easiest) to 5 (Hardest)</p>
      </div>
      <div style="display:flex;align-items:center;gap:8px;">
        <button class="btn-secondary" id="prevFxGwBtn" ${data.gw <= 10 ? "disabled" : ""}>← Prev</button>
        <span style="font-weight:800;font-size:14px;min-width:60px;text-align:center;">GW ${data.gw}</span>
        <button class="btn-secondary" id="nextFxGwBtn" ${data.gw >= 16 ? "disabled" : ""}>Next →</button>
      </div>
    </section>

    <div class="workspace-grid wide-right">
      <div class="card">
        <div class="card-title-row">
          <h2 class="card-title">Gameweek ${data.gw} Schedule</h2>
          <span class="card-subtitle">${data.fixtures.length} matches</span>
        </div>
        ${data.fixtures
          .map(
            (fx) => `
          <div class="fixture-row">
            <div class="fixture-team home">
              <span>${fx.home_club.name_en}</span>
              ${logoImg(fx.home_club, "club-logo-sm")}
            </div>
            <div class="fixture-center">
              <div class="fixture-score">
                ${fx.status === "UPCOMING" ? new Date(fx.kickoff).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }) : `${fx.home_score} - ${fx.away_score}`}
              </div>
              <div class="fixture-venue">${fx.status}</div>
            </div>
            <div class="fixture-team away">
              ${logoImg(fx.away_club, "club-logo-sm")}
              <span>${fx.away_club.name_en}</span>
            </div>
          </div>
        `
          )
          .join("")}
      </div>

      <div class="card">
        <div class="card-title-row">
          <h2 class="card-title">Fixture Difficulty Tracker (GW12 – GW16)</h2>
          <span class="card-subtitle">All 20 Clubs</span>
        </div>
        <div class="market-table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Club</th>
                ${data.fdr_rounds.map((r) => `<th style="text-align:center;">GW${r}</th>`).join("")}
                <th style="text-align:center;">Avg</th>
              </tr>
            </thead>
            <tbody>
              ${data.fdr_matrix
                .map(
                  (row) => `
                <tr>
                  <td>
                    <div style="display:flex;align-items:center;gap:8px;">
                      ${logoImg(row.club, "club-logo-xs")}
                      <span style="font-weight:700;">${row.club.name_en}</span>
                    </div>
                  </td>
                  ${row.cells
                    .map(
                      (cell) => `
                    <td style="min-width:74px;">
                      <span class="fdr-pill fdr-${cell.fdr}">${cell.opponent_short} (${cell.venue})</span>
                    </td>
                  `
                    )
                    .join("")}
                  <td style="text-align:center;font-weight:800;">${row.avg_fdr.toFixed(1)}</td>
                </tr>
              `
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;

  document.getElementById("prevFxGwBtn").addEventListener("click", () => {
    if (state.fixturesGw > 10) {
      state.fixturesGw--;
      renderFixtures(container);
    }
  });
  document.getElementById("nextFxGwBtn").addEventListener("click", () => {
    if (state.fixturesGw < 16) {
      state.fixturesGw++;
      renderFixtures(container);
    }
  });
}

// ---------------------------------------------------------------------------
// MODALS (Create/Join League + 2026/27 Kits & Logos Showcase)
// ---------------------------------------------------------------------------
function openModal(html) {
  const bd = document.getElementById("modalBackdrop");
  const card = document.getElementById("modalCard");
  card.innerHTML = html;
  bd.classList.remove("hidden");
}

function closeModal() {
  document.getElementById("modalBackdrop").classList.add("hidden");
}

function openCreateJoinLeagueModal() {
  openModal(`
    <div class="card-title-row">
      <h2 class="card-title" style="font-size:18px;">Create or Join a Mini-League</h2>
      <button class="btn-outline-sm" id="closeModalBtn">Close</button>
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:12px;">
      <div class="card">
        <h3 class="card-title" style="margin-bottom:8px;">Create New League</h3>
        <input class="search-input" id="newLeagueName" placeholder="e.g. Zamalek vs Ahly Friends" style="width:100%;margin-bottom:10px;" />
        <select class="select-input" id="newLeagueType" style="width:100%;margin-bottom:12px;">
          <option value="CLASSIC">Classic Scoring</option>
          <option value="H2H">Head-to-Head</option>
        </select>
        <button class="btn-primary" id="createLeagueSubmitBtn" style="width:100%;">Create League</button>
      </div>
      <div class="card">
        <h3 class="card-title" style="margin-bottom:8px;">Join via Invite Code</h3>
        <input class="search-input" id="joinLeagueCode" placeholder="e.g. CAI-2627 or ALX-2027" style="width:100%;margin-bottom:12px;" />
        <button class="btn-secondary" id="joinLeagueSubmitBtn" style="width:100%;">Join League</button>
      </div>
    </div>
  `);

  document.getElementById("closeModalBtn").addEventListener("click", closeModal);
  document.getElementById("createLeagueSubmitBtn").addEventListener("click", async () => {
    try {
      const name = document.getElementById("newLeagueName").value;
      const league_type = document.getElementById("newLeagueType").value;
      const res = await api(`/api/leagues/${MANAGER_ID}/create`, {
        method: "POST",
        body: JSON.stringify({ name, league_type }),
      });
      state.selectedLeagueId = res.league_id;
      closeModal();
      showToast(`League created! Share invite code: ${res.invite_code}`);
      renderLeagues(document.getElementById("mainContainer"));
    } catch (err) {
      showToast(err.message, true);
    }
  });

  document.getElementById("joinLeagueSubmitBtn").addEventListener("click", async () => {
    try {
      const invite_code = document.getElementById("joinLeagueCode").value;
      const res = await api(`/api/leagues/${MANAGER_ID}/join`, {
        method: "POST",
        body: JSON.stringify({ invite_code }),
      });
      state.selectedLeagueId = res.league_id;
      closeModal();
      showToast("Successfully joined league!");
      renderLeagues(document.getElementById("mainContainer"));
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

function openKitsGalleryModal() {
  if (!state.bootstrap) return;
  openModal(`
    <div class="card-title-row">
      <div>
        <h2 class="card-title" style="font-size:18px;">Egyptian Premier League 2026/27 — Club Logos &amp; Kits</h2>
        <p class="card-subtitle">All 20 clubs • Outfield Home &amp; Goalkeeper 2026/27 kits</p>
      </div>
      <button class="btn-outline-sm" id="closeModalBtn">Close</button>
    </div>
    <div class="kits-gallery-grid">
      ${state.bootstrap.clubs
        .map(
          (c) => `
        <div class="kit-club-card">
          <div class="kit-club-head">
            ${logoImg(c, "club-logo-md")}
            <div>
              <div style="font-weight:800;font-size:13px;">${c.name_en}</div>
              <div style="font-size:11px;color:var(--text-secondary);">${c.name_ar} • ${c.kit_manufacturer}</div>
            </div>
          </div>
          <div class="kit-pair">
            <div class="kit-pair-col">
              <img src="${assetUrl(c.home_kit_path)}" alt="${c.short_en} Home Kit" />
              <div>26/27 Home</div>
            </div>
            <div class="kit-pair-col">
              <img src="${assetUrl(c.gk_kit_path)}" alt="${c.short_en} GK Kit" />
              <div>26/27 GK</div>
            </div>
          </div>
          <div style="font-size:10.5px;color:var(--text-muted);margin-top:8px;">${c.kit_description}</div>
        </div>
      `
        )
        .join("")}
    </div>
  `);
  document.getElementById("closeModalBtn").addEventListener("click", closeModal);
}

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------
document.addEventListener("DOMContentLoaded", async () => {
  document.querySelectorAll(".nav-tab, .mobile-nav-item").forEach((btn) => {
    btn.addEventListener("click", () => setActiveTab(btn.dataset.tab));
  });

  document.getElementById("brandHomeBtn").addEventListener("click", () => setActiveTab("pick-team"));
  document.getElementById("openKitsGalleryBtn").addEventListener("click", openKitsGalleryModal);
  document.getElementById("modalBackdrop").addEventListener("click", (e) => {
    if (e.target.id === "modalBackdrop") closeModal();
  });

  try {
    await loadBootstrap();
    renderCurrentTab();
  } catch (err) {
    document.getElementById("mainContainer").innerHTML = `
      <div class="card">
        <h2>Failed to load backend API</h2>
        <p class="card-subtitle">${err.message}</p>
      </div>
    `;
  }
});
