/* Draws a wiring map (SVG) from the board's pin map. Nothing is hard-coded per board:
   change a pin in knowledge/boards/*.json and this picture changes with it. */
(function () {
  "use strict";

  var COLORS = { motor: "#3b82f6", ultra: "#f59e0b", ir: "#22c55e", bt: "#a855f7" };
  var ROW = 34, HEAD = 34, PAD = 10, GAP = 26;

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }

  function groups(board) {
    var hasHC05 = !board.bluetooth_builtin;
    var left = [{
      key: "motor", title: "L298N MOTOR DRIVER",
      rows: [["ENA", "ENA"], ["IN1", "IN1"], ["IN2", "IN2"], ["IN3", "IN3"], ["IN4", "IN4"], ["ENB", "ENB"]]
    }];
    var right = [
      { key: "ultra", title: "HC-SR04 ULTRASONIC", rows: [["TRIG", "Trig"], ["ECHO", "Echo"]] },
      { key: "ir", title: "IR LINE SENSORS (3)", rows: [["IR_LEFT", "OUT · left"], ["IR_CENTER", "OUT · center"], ["IR_RIGHT", "OUT · right"]] }
    ];
    if (hasHC05 && board.pins.HC05_TX) {
      right.push({ key: "bt", title: "HC-05 BLUETOOTH", rows: [["HC05_TX", "TXD"], ["HC05_RX", "RXD"]] });
    }
    return { left: left, right: right };
  }

  function layout(side) {
    var y = PAD, boxes = [];
    side.forEach(function (g) {
      var top = y;
      var rows = g.rows.map(function (r, i) { return { sig: r[0], name: r[1], y: top + HEAD + i * ROW + ROW / 2 }; });
      var h = HEAD + g.rows.length * ROW + 8;
      boxes.push({ g: g, top: top, h: h, rows: rows });
      y += h + GAP;
    });
    return { boxes: boxes, height: y - GAP + PAD };
  }

  function wiringSVG(board) {
    var g = groups(board);
    var L = layout(g.left), R = layout(g.right);
    var rightExtra = board.bluetooth_builtin ? 70 : 0;   // room for the "Bluetooth built in" note
    var H = Math.max(L.height, R.height + rightExtra) + 44;  // + GND note at the bottom
    var W = 860, bx = 300, bw = 260, lx = 10, lw = 192, rx = 658, rw = 192;
    var needDiv = board.logic_voltage < 4.5;
    var out = [];
    out.push('<svg class="wd" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Wiring map for ' + esc(board.name) + '" xmlns="http://www.w3.org/2000/svg">');

    // board
    var bh = Math.max(L.height, R.height + rightExtra);
    out.push('<rect class="board" x="' + bx + '" y="0" width="' + bw + '" height="' + bh + '" rx="18"/>');
    out.push('<text class="btitle" x="' + (bx + bw / 2) + '" y="' + (bh / 2 - 8) + '" text-anchor="middle">' + esc(board.short) + "</text>");
    out.push('<text class="sub" x="' + (bx + bw / 2) + '" y="' + (bh / 2 + 12) + '" text-anchor="middle">' + board.logic_voltage + "V logic</text>");

    function drawSide(boxes, isLeft) {
      boxes.forEach(function (b) {
        var col = COLORS[b.g.key];
        var x = isLeft ? lx : rx, w = isLeft ? lw : rw;
        out.push('<rect class="box" x="' + x + '" y="' + b.top + '" width="' + w + '" height="' + b.h + '" rx="14"/>');
        out.push('<rect x="' + x + '" y="' + b.top + '" width="6" height="' + b.h + '" rx="3" fill="' + col + '"/>');
        out.push('<text class="gtitle" x="' + (x + 16) + '" y="' + (b.top + 22) + '" fill="' + col + '" style="fill:' + col + '">' + esc(b.g.title) + "</text>");
        b.rows.forEach(function (r) {
          var label = board.pins[r.sig];
          if (!label) return;
          var edgeT = isLeft ? lx + lw : rx;           // target edge
          var edgeB = isLeft ? bx : bx + bw;           // board edge
          out.push('<line class="wire" x1="' + edgeT + '" y1="' + r.y + '" x2="' + edgeB + '" y2="' + r.y + '" stroke="' + col + '"/>');
          out.push('<circle class="dot" cx="' + edgeT + '" cy="' + r.y + '" r="5.5" fill="' + col + '"/>');
          out.push('<circle class="dot" cx="' + edgeB + '" cy="' + r.y + '" r="5.5" fill="' + col + '"/>');
          out.push('<text class="pin" x="' + (isLeft ? x + 16 : x + 16) + '" y="' + (r.y + 4.5) + '">' + esc(r.name) + "</text>");
          out.push('<text class="pin" x="' + (isLeft ? bx + 16 : bx + bw - 16) + '" y="' + (r.y + 4.5) + '" text-anchor="' + (isLeft ? "start" : "end") + '">' + esc(label) + "</text>");
          // 3.3V boards / HC-05 RX need a voltage divider on 5V signals
          var needs = (r.sig === "ECHO" && needDiv) || (r.sig === "HC05_RX");
          if (needs) {
            var cx = (edgeT + edgeB) / 2;
            out.push('<g class="pill"><rect x="' + (cx - 46) + '" y="' + (r.y + 7) + '" width="92" height="20" rx="10"/><text x="' + cx + '" y="' + (r.y + 21) + '" text-anchor="middle">1k + 2k divider</text></g>');
          }
        });
      });
    }
    drawSide(L.boxes, true);
    drawSide(R.boxes, false);

    if (board.bluetooth_builtin) {
      var ny = R.height + 10;
      out.push('<rect class="box" x="' + rx + '" y="' + ny + '" width="' + rw + '" height="54" rx="14"/>');
      out.push('<rect x="' + rx + '" y="' + ny + '" width="6" height="54" rx="3" fill="' + COLORS.bt + '"/>');
      out.push('<text class="gtitle" x="' + (rx + 16) + '" y="' + (ny + 22) + '" style="fill:' + COLORS.bt + '">BLUETOOTH</text>');
      out.push('<text class="sub" x="' + (rx + 16) + '" y="' + (ny + 40) + '">Built in — no wires!</text>');
    }

    out.push('<text class="note" x="' + W / 2 + '" y="' + (H - 12) + '" text-anchor="middle">⏚  Join ALL grounds together: battery −, L298N GND, board GND and every sensor GND.</text>');
    out.push("</svg>");
    return out.join("");
  }

  function legend() {
    return [["motor", "Motor driver"], ["ultra", "Ultrasonic sensor"], ["ir", "Line sensors"], ["bt", "Bluetooth"]]
      .map(function (c) { return '<span><i style="background:' + COLORS[c[0]] + '"></i>' + c[1] + "</span>"; }).join("");
  }

  window.RobotoDiagram = { wiringSVG: wiringSVG, legend: legend };
})();
