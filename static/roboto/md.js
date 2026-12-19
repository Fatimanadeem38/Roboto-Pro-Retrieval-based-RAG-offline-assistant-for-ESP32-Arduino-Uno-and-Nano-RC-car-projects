/* Tiny Markdown renderer for Roboto answers. No libraries, works offline.
   Supports: headings, paragraphs, bold/italic/inline code, links, lists (nested), tables,
   fenced code (with Arduino highlighting), quotes, rules.
   Sections starting with an emoji heading (🔌 📝 ⚠️ 💡) become styled cards. */
(function () {
  "use strict";

  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function inline(raw) {
    var s = esc(raw);
    var codes = [];
    s = s.replace(/`([^`]+)`/g, function (m, c) { codes.push(c); return "\u0000" + (codes.length - 1) + "\u0000"; });
    s = s.replace(/\*\*([^*]+?)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/(^|[^*\w])\*([^*\s][^*\n]*?)\*(?![*\w])/g, "$1<em>$2</em>");
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    s = s.replace(/\u0000(\d+)\u0000/g, function (m, i) { return "<code>" + codes[+i] + "</code>"; });
    return s;
  }

  /* ---------- light Arduino/C++ highlighting ---------- */
  var KEYWORDS = /^(void|int|long|short|float|double|bool|boolean|const|if|else|for|while|do|return|char|byte|unsigned|static|volatile|String|true|false|switch|case|break|default|continue|struct|uint8_t|uint16_t|uint32_t|int8_t|int16_t|int32_t|HIGH|LOW|INPUT|OUTPUT|INPUT_PULLUP|LED_BUILTIN)$/;
  var TOKEN = /(\/\/[^\n]*|\/\*[\s\S]*?\*\/)|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)')|(^[ \t]*#[a-z]+)|(\b\d[\w.]*\b)|(\b[A-Za-z_]\w*\b)/gm;

  function highlight(code) {
    var out = "", last = 0, m;
    TOKEN.lastIndex = 0;
    while ((m = TOKEN.exec(code))) {
      out += esc(code.slice(last, m.index));
      var t = m[0];
      if (m[1]) out += '<span class="tok-c">' + esc(t) + "</span>";
      else if (m[2]) out += '<span class="tok-s">' + esc(t) + "</span>";
      else if (m[3]) out += '<span class="tok-p">' + esc(t) + "</span>";
      else if (m[4]) out += '<span class="tok-n">' + esc(t) + "</span>";
      else if (m[5] && KEYWORDS.test(t)) out += '<span class="tok-k">' + esc(t) + "</span>";
      else out += esc(t);
      last = m.index + t.length;
      if (t.length === 0) TOKEN.lastIndex++;
    }
    return out + esc(code.slice(last));
  }

  function codeBlock(lang, code) {
    var isCode = /^(c|cpp|c\+\+|arduino|ino|h)$/i.test(lang || "");
    var label = isCode ? "Arduino" : "Diagram";
    var body = isCode ? highlight(code) : esc(code);
    return '<div class="codeblock' + (isCode ? "" : " diagram") + '"><div class="code-head"><span class="lang">' + label +
      '</span><span class="grow"></span><button type="button" class="code-btn" data-copy-code>' +
      '<svg><use href="#i-copy"/></svg><span>Copy</span></button></div><pre><code>' + body + "</code></pre></div>";
  }

  /* ---------- block parsing ---------- */
  var RE_FENCE = /^\s*```(\w*)\s*$/;
  var RE_HEAD = /^(#{1,4})\s+(.*?)\s*#*\s*$/;
  var RE_LIST = /^(\s*)([-*]|\d+\.)\s+(.*)$/;
  var RE_TABLE_SEP = /^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$/;
  var RE_HR = /^\s*(-{3,}|\*{3,})\s*$/;
  var FOOT = /^(🎥|🔗|🔧|📖|🧠|🧰|💬|📝\s\*\*Next)/;

  function splitRow(line) {
    var s = line.trim();
    if (s.charAt(0) === "|") s = s.slice(1);
    if (s.charAt(s.length - 1) === "|") s = s.slice(0, -1);
    return s.split("|").map(function (c) { return c.trim(); });
  }

  /* pin names such as D5, A0 or GPIO 13 become small tags */
  var RE_PIN = /^(GPIO\s?\d+|D\d{1,2}|A\d)(\b.*)?$/;
  function cell(raw) {
    var m = RE_PIN.exec(raw.trim());
    if (m && raw.indexOf("`") < 0) return "<code>" + esc(m[1]) + "</code>" + inline(m[2] || "");
    return inline(raw);
  }

  function sectionClass(title) {
    if (title.indexOf("⚠") >= 0 || title.indexOf("🚨") >= 0) return "sec-warn";
    if (title.indexOf("💡") >= 0) return "sec-tip";
    if (title.indexOf("🔌") >= 0) return "sec-pins";
    if (title.indexOf("📝") >= 0) return "sec-steps";
    return "sec-plain";
  }

  function renderList(items) {
    var pos = 0;
    function level(indent) {
      var first = items[pos];
      var tag = first.ordered ? "ol" : "ul";
      var html = "<" + tag + (first.ordered && first.num !== 1 ? ' start="' + first.num + '"' : "") + ">";
      while (pos < items.length && items[pos].indent >= indent) {
        var it = items[pos++];
        var li = inline(it.text).replace(/\n/g, "<br>");
        if (pos < items.length && items[pos].indent > it.indent) li += level(items[pos].indent);
        html += "<li>" + li + "</li>";
        if (pos < items.length && items[pos].indent < indent) break;
      }
      return html + "</" + tag + ">";
    }
    return level(items[0].indent);
  }

  function render(markdown) {
    var lines = String(markdown || "").replace(/\r\n?/g, "\n").split("\n");
    var out = [];
    var inSection = false;
    var i = 0;

    function closeSection() { if (inSection) { out.push("</section>"); inSection = false; } }

    while (i < lines.length) {
      var line = lines[i], m;

      if (!line.trim()) { i++; continue; }

      // fenced code
      if ((m = RE_FENCE.exec(line))) {
        var indent = line.match(/^\s*/)[0].length, buf = [];
        i++;
        while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) {
          buf.push(lines[i].slice(Math.min(indent, lines[i].match(/^\s*/)[0].length)));
          i++;
        }
        i++;
        out.push(codeBlock(m[1], buf.join("\n").replace(/\n+$/, "")));
        continue;
      }

      // heading
      if ((m = RE_HEAD.exec(line))) {
        var lvl = m[1].length, text = m[2];
        if (lvl === 1) out.push('<h1 class="title">' + inline(text) + "</h1>");
        else if (lvl === 2) {
          closeSection();
          out.push('<section class="sec ' + sectionClass(text) + '"><h2>' + inline(text) + "</h2>");
          inSection = true;
        } else out.push("<h" + lvl + ">" + inline(text) + "</h" + lvl + ">");
        i++; continue;
      }

      // table
      if (line.indexOf("|") >= 0 && i + 1 < lines.length && RE_TABLE_SEP.test(lines[i + 1])) {
        var head = splitRow(line), rows = [];
        i += 2;
        while (i < lines.length && lines[i].indexOf("|") >= 0 && lines[i].trim()) { rows.push(splitRow(lines[i])); i++; }
        var t = '<div class="table-wrap"><table><thead><tr>' +
          head.map(function (c) { return "<th>" + inline(c) + "</th>"; }).join("") + "</tr></thead><tbody>";
        rows.forEach(function (r) {
          t += "<tr>" + head.map(function (_, k) { return "<td>" + cell(r[k] || "") + "</td>"; }).join("") + "</tr>";
        });
        out.push(t + "</tbody></table></div>");
        continue;
      }

      if (RE_HR.test(line)) { out.push("<hr>"); i++; continue; }

      // quote
      if (/^\s*>/.test(line)) {
        var q = [];
        while (i < lines.length && /^\s*>/.test(lines[i])) { q.push(lines[i].replace(/^\s*>\s?/, "")); i++; }
        out.push("<blockquote>" + inline(q.join("\n")).replace(/\n/g, "<br>") + "</blockquote>");
        continue;
      }

      // list
      if ((m = RE_LIST.exec(line))) {
        var items = [];
        while (i < lines.length) {
          var l = lines[i], lm = RE_LIST.exec(l);
          if (RE_FENCE.test(l)) break;
          if (lm) {
            items.push({ indent: lm[1].replace(/\t/g, "  ").length, ordered: /\d/.test(lm[2]), num: parseInt(lm[2], 10) || 1, text: lm[3] });
            i++;
          } else if (!l.trim()) {
            var j = i + 1;
            while (j < lines.length && !lines[j].trim()) j++;
            if (j < lines.length && RE_LIST.test(lines[j]) && !RE_FENCE.test(lines[j])) i = j; else break;
          } else if (/^\s{2,}\S/.test(l) && items.length && !RE_HEAD.test(l.trim())) {
            items[items.length - 1].text += "\n" + l.trim();
            i++;
          } else break;
        }
        out.push(renderList(items));
        continue;
      }

      // paragraph
      var p = [];
      while (i < lines.length && lines[i].trim() && !RE_FENCE.test(lines[i]) && !RE_HEAD.test(lines[i]) &&
             !RE_LIST.test(lines[i]) && !/^\s*>/.test(lines[i]) && !RE_HR.test(lines[i]) &&
             !(lines[i].indexOf("|") >= 0 && i + 1 < lines.length && RE_TABLE_SEP.test(lines[i + 1]))) {
        p.push(lines[i]); i++;
      }
      var first = p[0];
      if (FOOT.test(first)) {
        closeSection();
        p.forEach(function (ln) { out.push('<p class="foot">' + inline(ln) + "</p>"); });
      } else {
        out.push("<p>" + inline(p.join("\n")).replace(/\n/g, "<br>") + "</p>");
      }
    }
    closeSection();
    return out.join("\n");
  }

  window.RobotoMD = { render: render, inline: inline, escape: esc, highlight: highlight };
})();
