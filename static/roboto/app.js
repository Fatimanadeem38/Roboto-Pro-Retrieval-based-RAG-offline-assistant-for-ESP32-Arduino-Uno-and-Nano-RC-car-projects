/* Roboto — interface. Plain JavaScript, no libraries, works fully offline. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var MD = window.RobotoMD, DG = window.RobotoDiagram;
  var boards = JSON.parse($("boards-data").textContent);
  var ORDER = ["esp32", "uno", "nano"];
  boards.sort(function (a, b) { return ORDER.indexOf(a.id) - ORDER.indexOf(b.id); });
  var boardById = {};
  boards.forEach(function (b) { boardById[b.id] = b; });

  var CODE_FILES = [
    ["motor_test", "gear", "Motor test", "Spin each motor to check wiring"],
    ["manual_voice", "phone", "Phone and voice control", "Bluetooth app and voice commands"],
    ["obstacle", "radar", "Obstacle avoidance", "Ultrasonic sensor logic"],
    ["line_follow", "route", "Line following", "Three IR sensors"],
    ["ir_test", "chip", "IR sensor test", "See the sensor numbers"],
    ["all_in_one", "car", "All four features", "One sketch, all modes"]
  ];

  var PIN_LABELS = [
    ["ENA", "Left motor speed (ENA)"], ["ENB", "Right motor speed (ENB)"],
    ["IN1", "Left motor IN1"], ["IN2", "Left motor IN2"], ["IN3", "Right motor IN3"], ["IN4", "Right motor IN4"],
    ["TRIG", "Ultrasonic Trig"], ["ECHO", "Ultrasonic Echo"],
    ["IR_LEFT", "Left IR sensor"], ["IR_CENTER", "Center IR sensor"], ["IR_RIGHT", "Right IR sensor"],
    ["HC05_TX", "HC-05 TXD → board"], ["HC05_RX", "HC-05 RXD ← board"]
  ];

  var MODULE_COLORS = { motor: "#4A7BFF", ultra: "#E59A17", ir: "#16A37A", bt: "#8B5CF6" };

  var state = { board: null, busy: false, asked: 0, view: "home", tab: "wiring" };
  var reduceMotion = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- small helpers ---------- */
  function store(key, value) { try { if (value === undefined) return localStorage.getItem(key); localStorage.setItem(key, value); } catch (e) {} return null; }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function csrf() { var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/); return m ? decodeURIComponent(m[1]) : ""; }
  function icon(id) { return '<svg class="ic"><use href="#i-' + id + '"/></svg>'; }
  function esc(s) { return MD.escape(String(s)); }
  function shortName(b) { return b.name.replace(/\s*\(.*?\)/g, ""); }

  var toastTimer;
  function toast(text) {
    var t = $("toast"); t.textContent = text; t.hidden = false;
    t.style.animation = "none"; void t.offsetWidth; t.style.animation = "";
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { t.hidden = true; }, 2400);
  }

  function post(url, body) {
    return fetch(url, {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
      body: JSON.stringify(body || {})
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (!r.ok) throw new Error(data.error || ("Server answered " + r.status));
        return data;
      });
    });
  }

  function copyText(text) {
    function fallback() {
      var ta = document.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      var ok = false; try { ok = document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(ta); return ok ? Promise.resolve() : Promise.reject();
    }
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).catch(fallback);
    return fallback();
  }

  /* ---------- sliding pill for segmented controls ---------- */
  function movePill(seg) {
    var pill = seg.querySelector(".seg-pill");
    var active = seg.querySelector('[aria-checked="true"], .on');
    if (!pill || !active) return;
    pill.style.left = active.offsetLeft + "px";
    pill.style.width = active.offsetWidth + "px";
  }
  function moveAllPills() { document.querySelectorAll(".seg").forEach(movePill); }
  window.addEventListener("resize", moveAllPills);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(moveAllPills);

  /* ---------- fit every screen: one scale from the window size ---------- */
  function fit() {
    var s = 0.8 * Math.min(window.innerWidth / 1560, window.innerHeight / 780);
    s = Math.max(0.62, Math.min(0.95, s));
    document.documentElement.style.setProperty("--s", window.innerWidth > 900 ? s.toFixed(3) : "1");
    moveAllPills();
  }
  window.addEventListener("resize", fit); fit();

  /* ---------- theme ---------- */
  function applyTheme(t) {
    document.documentElement.dataset.theme = t;
    $("themeBtn").querySelector("use").setAttribute("href", t === "dark" ? "#i-sun" : "#i-moon");
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "dark" ? "#0A0F26" : "#EAEFFA");
  }
  $("themeBtn").addEventListener("click", function () {
    var t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    applyTheme(t); store("roboto-theme", t);
  });
  applyTheme(document.documentElement.dataset.theme || "light");

  /* ---------- board ---------- */
  function boardBadge(b) { return b.logic_voltage + "V logic · " + (b.bluetooth_builtin ? "Bluetooth built in" : "HC-05 Bluetooth"); }

  function buildBoardSwitch() {
    var wrap = $("boardSwitch");
    boards.forEach(function (b) {
      var btn = el("button", null, esc(b.short));
      btn.type = "button"; btn.setAttribute("role", "radio"); btn.dataset.board = b.id; btn.title = b.name;
      btn.addEventListener("click", function () { setBoard(b.id, true); });
      wrap.appendChild(btn);
    });
    wrap.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      var i = boards.findIndex(function (b) { return b.id === state.board; });
      i = (i + (e.key === "ArrowRight" ? 1 : boards.length - 1)) % boards.length;
      setBoard(boards[i].id, true);
      wrap.querySelector('[data-board="' + boards[i].id + '"]').focus();
    });
  }

  function modules(b) {
    var P = b.pins, out = [];
    function mod(color, ic, title, keys, hint) {
      var rows = keys.filter(function (k) { return P[k[0]]; }).map(function (k) {
        return '<div class="kv"><span>' + esc(k[1]) + "</span><b>" + esc(P[k[0]]) + "</b></div>";
      }).join("");
      if (!rows) return;
      out.push('<div class="mod" style="--mc:' + color + '"><h3><i>' + icon(ic) + "</i>" + esc(title) + '</h3><div class="mod-grid">' + rows + "</div>" +
        (hint ? '<p class="hint">' + esc(hint) + "</p>" : "") + "</div>");
    }
    mod(MODULE_COLORS.motor, "gear", "L298N motor driver",
      [["ENA", "ENA"], ["ENB", "ENB"], ["IN1", "IN1"], ["IN2", "IN2"], ["IN3", "IN3"], ["IN4", "IN4"]]);
    mod(MODULE_COLORS.ultra, "radar", "HC-SR04 ultrasonic", [["TRIG", "Trig"], ["ECHO", "Echo"]],
      b.logic_voltage < 4.5 ? "Echo sends 5V. Use a 1k + 2k divider before this pin." : "");
    mod(MODULE_COLORS.ir, "route", "IR line sensors", [["IR_LEFT", "Left"], ["IR_CENTER", "Center"], ["IR_RIGHT", "Right"]]);
    if (b.bluetooth_builtin) {
      out.push('<div class="mod" style="--mc:' + MODULE_COLORS.bt + '"><h3><i>' + icon("bt") + "</i>Bluetooth</h3>" +
        '<div class="kv"><span>Built in</span><b>no wires</b></div></div>');
    } else {
      mod(MODULE_COLORS.bt, "bt", "HC-05 Bluetooth", [["HC05_TX", "TXD →"], ["HC05_RX", "RXD ←"]],
        "RXD needs a 1k + 2k divider because the Uno sends 5V.");
    }
    return out.join("");
  }

  function renderPanel() {
    var b = boardById[state.board]; if (!b) return;
    $("panelSub").textContent = b.name + " · " + boardBadge(b);
    var html = "";
    if (state.tab === "wiring") html = modules(b);
    else if (state.tab === "pins") {
      html = '<div class="mod" style="--mc:var(--p2)"><h3><i>' + icon("chip") + "</i>All pins</h3>" +
        PIN_LABELS.filter(function (p) { return b.pins[p[0]]; }).map(function (p) {
          return '<div class="kv" style="margin-bottom:7px"><span>' + esc(p[1]) + "</span><b>" + esc(b.pins[p[0]]) + "</b></div>";
        }).join("") + "</div>";
    } else {
      html = CODE_FILES.map(function (c) {
        return '<a class="dl-link" href="/api/code/' + c[0] + "/" + b.id + '/" download="roboto_' + c[0] + "_" + b.id + '.ino"><span class="cm-ic grad">' +
          icon(c[1]) + "</span><span>" + esc(c[2]) + "<small>" + esc(c[3]) + "</small></span></a>";
      }).join("");
    }
    $("panelBody").innerHTML = html;
    $("panelBody").querySelectorAll(".mod, .dl-link").forEach(function (n, i) { n.style.animationDelay = (i * 60) + "ms"; });
  }

  function setBoard(id, announce) {
    if (!boardById[id]) return;
    var previous = state.board, b = boardById[id];
    state.board = id; store("roboto-board", id);
    $("boardSwitch").querySelectorAll("button").forEach(function (o) {
      var on = o.dataset.board === id;
      o.setAttribute("aria-checked", on); o.tabIndex = on ? 0 : -1;
    });
    movePill($("boardSwitch"));
    $("sideBoardName").textContent = shortName(b);
    $("sideBoardNote").textContent = boardBadge(b);
    $("boardNote").textContent = "Answers for " + b.name;
    $("chatTitleSub").textContent = b.name + " · answers from verified guides";
    renderPanel();
    if (announce && previous && previous !== id && state.asked > 0) {
      addNote("Switched to " + b.name + ". New answers use its pins.");
      setChips([{ label: "Show my last answer for " + b.short, query: "what about " + b.short + "?" }]);
    }
  }

  /* ---------- views: home <-> chat ---------- */
  var app = $("app"), messages = $("messages"), scroller = $("scroll");

  function setView(v) { state.view = v; app.dataset.view = v; requestAnimationFrame(moveAllPills); }

  function enterChat(done) {
    if (state.view === "chat") { done(); return; }
    if (reduceMotion) { setView("chat"); done(); return; }
    setView("leaving");
    setTimeout(function () { setView("chat"); scroller.scrollTop = 0; done(); }, 330);
  }

  function goHome() {
    messages.innerHTML = ""; setChips([]); state.asked = 0;
    $("sessionList").innerHTML = ""; $("sessionGroup").hidden = true;
    $("chatTitleText").textContent = "Roboto";
    setView("home"); scroller.scrollTop = 0; $("homeMsg").focus({ preventScroll: true });
  }

  /* ---------- messages ---------- */
  function scrollToEnd() { scroller.scrollTo({ top: scroller.scrollHeight, behavior: reduceMotion ? "auto" : "smooth" }); }

  function addUser(text) {
    var m = el("div", "msg user"); var b = el("div", "bubble user"); b.textContent = text;
    m.appendChild(b); m.appendChild(el("span", "you", "You")); messages.appendChild(m); scrollToEnd();
    return m;
  }
  function addNote(text) { messages.appendChild(el("div", "board-note", esc(text))); scrollToEnd(); }

  function botShell() {
    var m = el("div", "msg bot");
    m.appendChild(el("span", "avatar", '<img src="' + window.ROBOTO.headUrl + '" alt="">'));
    var body = el("div", "bot-body"); m.appendChild(body);
    return { msg: m, body: body };
  }

  function addTyping() {
    var s = botShell(); s.msg.id = "typing";
    var b = boardById[state.board];
    s.body.appendChild(el("div", "bubble bot compact",
      '<span class="typing" aria-label="Roboto is typing"><i></i><i></i><i></i></span>' +
      '<span class="think-text">Roboto is finding the right guide for <b>' + esc(b ? b.name : "your board") + "</b>…</span>"));
    messages.appendChild(s.msg); scrollToEnd(); return s.msg;
  }

  function addBot(reply) {
    var s = botShell();
    var bubble = el("div", "bubble bot");
    if (reply.mode === "kb_guess") bubble.appendChild(el("span", "badge", "🤔 Best guess — is this what you meant?"));
    if (reply.mode === "llm") bubble.appendChild(el("span", "badge", "💬 Helper answer — check the pin table if unsure"));
    bubble.appendChild(el("div", "md", MD.render(reply.text)));

    var actions = el("div", "actions");
    (reply.downloads || []).forEach(function (d) {
      var a = el("a", "act dl", icon("download") + "<span>" + esc(d.label) + " (.ino)</span>");
      a.href = d.url; a.setAttribute("download", d.filename); actions.appendChild(a);
    });
    if (reply.chunk_id === "wiring.circuit") {
      var mp = el("button", "act dl", icon("map") + "<span>Open wiring map</span>"); mp.type = "button";
      mp.addEventListener("click", openWiring); actions.appendChild(mp);
    }
    actions.appendChild(el("span", "act-gap"));
    var canRate = reply.message_id && ["kb", "kb_guess", "llm", "fallback"].indexOf(reply.mode) >= 0;
    if (canRate) {
      [["up", true, "Helpful"], ["down", false, "Not helpful"]].forEach(function (r) {
        var b = el("button", "act rate", icon(r[0])); b.type = "button"; b.title = r[2]; b.setAttribute("aria-label", r[2]);
        b.addEventListener("click", function () {
          post("/api/feedback/", { message_id: reply.message_id, helpful: r[1] }).then(function () {
            actions.querySelectorAll("button.rate").forEach(function (x) { x.classList.remove("on"); });
            b.classList.add("on"); toast(r[1] ? "Thanks! 😊" : "Thanks — I will learn from this.");
          }).catch(function () { toast("Could not save your vote."); });
        });
        actions.appendChild(b);
      });
    }
    var cp = el("button", "act", icon("copy") + "<span>Copy</span>"); cp.type = "button";
    cp.addEventListener("click", function () { copyText(reply.text).then(function () { toast("Answer copied"); }, function () { toast("Copy not allowed here"); }); });
    actions.appendChild(cp);
    bubble.appendChild(actions);

    s.body.appendChild(bubble); messages.appendChild(s.msg);
    // long guides: show the START of the answer, not the end
    requestAnimationFrame(function () {
      s.msg.scrollIntoView({ block: "start", behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

  function setChips(list) {
    var box = $("chips"); box.innerHTML = "";
    (list || []).slice(0, 5).forEach(function (s, i) {
      var c = el("button", "chip"); c.type = "button"; c.textContent = s.label; c.dataset.query = s.query;
      c.style.animationDelay = (i * 70) + "ms"; box.appendChild(c);
    });
  }

  function addSession(text, node) {
    var b = el("button", "nav-item", icon("sparkle") + "<span>" + esc(text) + "</span>");
    b.type = "button"; b.title = text;
    b.addEventListener("click", function () {
      node.scrollIntoView({ block: "start", behavior: "smooth" }); closeOverlays();
    });
    $("sessionList").appendChild(b); $("sessionGroup").hidden = false;
  }

  /* ---------- sending ---------- */
  function send(text) {
    text = (text || "").trim();
    if (!text || state.busy) return;
    state.busy = true; $("sendBtn").disabled = true;
    closeOverlays();
    enterChat(function () {
      var node = addUser(text); state.asked++;
      if (state.asked === 1) $("chatTitleText").textContent = text.length > 60 ? text.slice(0, 57) + "…" : text;
      addSession(text.length > 40 ? text.slice(0, 38) + "…" : text, node);
      setChips([]);
      var typing = addTyping(), started = Date.now();

      post("/api/chat/", { message: text, board: state.board }).then(function (reply) {
        var wait = Math.max(0, 650 - (Date.now() - started));   // a short calm pause feels natural
        return new Promise(function (r) { setTimeout(function () { r(reply); }, wait); });
      }).then(function (reply) {
        typing.remove();
        if (reply.board && reply.board !== state.board) setBoard(reply.board, false);
        addBot(reply); setChips(reply.suggestions);
      }).catch(function (err) {
        typing.remove();
        addBot({ mode: "error", text: "# 😕 I could not reach the helper\n\nThe page lost its connection to Roboto.\n\n" +
          "- Is the server window still open?\n- Try again in a few seconds.\n\n`" + String(err.message || err).replace(/`/g, "'") + "`" });
        setChips([{ label: "Try again", query: text }]);
      }).then(function () {
        state.busy = false; updateSend(); $("msg").focus({ preventScroll: true });
      });
    });
  }

  /* ---------- composers ---------- */
  var ta = $("msg");
  function updateSend() { $("sendBtn").disabled = state.busy || !ta.value.trim(); }
  function autosize() { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight, 140) + "px"; }
  ta.addEventListener("input", function () { autosize(); updateSend(); });
  ta.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("form").requestSubmit(); }
  });
  $("form").addEventListener("submit", function (e) {
    e.preventDefault(); var t = ta.value; ta.value = ""; autosize(); updateSend(); send(t);
  });
  $("homeForm").addEventListener("submit", function (e) {
    e.preventDefault(); var i = $("homeMsg"), t = i.value; i.value = ""; send(t);
  });

  /* clicks on topics, chips, code copy (event delegation) */
  document.addEventListener("click", function (e) {
    var q = e.target.closest("[data-query]");
    if (q) { send(q.dataset.query); return; }
    var c = e.target.closest("[data-copy-code]");
    if (c) {
      var code = c.closest(".codeblock").querySelector("pre code").textContent;
      copyText(code).then(function () {
        var s = c.querySelector("span"); s.textContent = "Copied!"; setTimeout(function () { s.textContent = "Copy"; }, 1600);
      }, function () { toast("Copy not allowed here"); });
      return;
    }
    var p = e.target.closest("[data-open-panel]");
    if (p) { openPanel(p.dataset.openPanel); }
  });

  $("newChat").addEventListener("click", function () {
    post("/api/reset/", {}).catch(function () {});
    closeOverlays(); goHome();
  });

  /* ---------- sidebar (phones) + overlays ---------- */
  function openSidebar() { $("sidebar").classList.add("open"); $("scrim").hidden = false; }
  function closeOverlays() {
    $("sidebar").classList.remove("open"); closePanel(true); $("scrim").hidden = true;
  }
  $("openSidebar").addEventListener("click", openSidebar);
  $("closeSidebar").addEventListener("click", closeOverlays);
  $("scrim").addEventListener("click", closeOverlays);

  /* ---------- reference panel ---------- */
  function setTab(tab) {
    state.tab = tab;
    $("panelTabs").querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b.dataset.tab === tab); b.setAttribute("aria-selected", b.dataset.tab === tab); });
    movePill($("panelTabs")); renderPanel();
  }
  function openPanel(tab) {
    $("sidebar").classList.remove("open");
    $("panel").classList.add("open"); $("panel").setAttribute("aria-hidden", "false"); $("scrim").hidden = false;
    setTab(tab || state.tab);
    setTimeout(function () { $("closePanel").focus({ preventScroll: true }); }, 60);
  }
  function closePanel(keepScrim) {
    $("panel").classList.remove("open"); $("panel").setAttribute("aria-hidden", "true");
    if (!keepScrim && !$("sidebar").classList.contains("open")) $("scrim").hidden = true;
  }
  $("panelBtn").addEventListener("click", function () { $("panel").classList.contains("open") ? closeOverlays() : openPanel(); });
  $("closePanel").addEventListener("click", closeOverlays);
  $("panelTabs").addEventListener("click", function (e) { var b = e.target.closest("button[data-tab]"); if (b) setTab(b.dataset.tab); });

  /* ---------- full wiring map ---------- */
  var lastFocus = null;
  function openWiring() {
    var b = boardById[state.board];
    $("wiringTitle").textContent = "Wiring map — " + b.name;
    $("wiringSub").textContent = "Signal wires only (power wires are in the guides). Made from your pin map, so it always matches the code you download.";
    $("wiringDiagram").innerHTML = DG.wiringSVG(b);
    $("wiringLegend").innerHTML = DG.legend();
    lastFocus = document.activeElement; $("wiringModal").hidden = false; closeOverlays();
    // wires draw themselves from the board to each module
    if (!reduceMotion) {
      $("wiringDiagram").querySelectorAll(".wire").forEach(function (w, i) {
        var len = 0; try { len = w.getTotalLength(); } catch (e) {}
        if (!len) return;
        w.style.strokeDasharray = len; w.style.strokeDashoffset = len;
        w.style.animation = "draw .8s var(--ease) " + (120 + i * 60) + "ms forwards";
      });
    } else {
      $("wiringDiagram").querySelectorAll(".dot").forEach(function (d) { d.style.opacity = 1; d.style.animation = "none"; });
    }
    $("closeWiring").focus();
  }
  function closeWiring() { $("wiringModal").hidden = true; if (lastFocus) lastFocus.focus(); }
  $("openFullMap").addEventListener("click", openWiring);
  $("closeWiring").addEventListener("click", closeWiring);
  $("wiringModal").addEventListener("click", function (e) { if (e.target === $("wiringModal")) closeWiring(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { if (!$("wiringModal").hidden) closeWiring(); else closeOverlays(); }
  });
  /* ---------- mouse parallax on the hero ---------- */
  (function () {
    if (reduceMotion || !window.matchMedia("(hover: hover)").matches) return;
    var home = $("welcome"), pars = home.querySelectorAll(".par"), raf = 0, mx = 0, my = 0;
    function apply() {
      raf = 0;
      pars.forEach(function (p) {
        var d = parseFloat(p.dataset.depth) || 10;
        p.style.transform = "translate3d(" + (mx * d).toFixed(1) + "px," + (my * d).toFixed(1) + "px,0)";
      });
    }
    home.addEventListener("mousemove", function (e) {
      var r = home.getBoundingClientRect();
      mx = ((e.clientX - r.left) / r.width - .5) * 2; my = ((e.clientY - r.top) / r.height - .5) * 2;
      if (!raf) raf = requestAnimationFrame(apply);
    });
    home.addEventListener("mouseleave", function () { mx = 0; my = 0; if (!raf) raf = requestAnimationFrame(apply); });
  })();

  /* ---------- show problems on screen instead of failing silently ---------- */
  window.addEventListener("error", function (e) { toast("Page problem: " + (e.message || "unknown")); });
  window.addEventListener("unhandledrejection", function () { toast("Something went wrong. Please try again."); });

  /* ---------- start ---------- */
  buildBoardSwitch();
  var saved = store("roboto-board");
  var first = boardById[saved] ? saved : (boardById[window.ROBOTO.defaultBoard] ? window.ROBOTO.defaultBoard : boards[0].id);
  setBoard(first, false);
  setTab("wiring");
  updateSend();
  post("/api/reset/", {}).catch(function () {});   // a fresh page = a fresh chat
  window.__roboto = { send: send, setBoard: setBoard, state: state };
})();
