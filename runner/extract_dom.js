/* ============================================================
   extract_dom.js — Self-measuring DOM -> Native Template PPTX Extractor
   Runs inside headless Chrome (--dump-dom) to extract:
     1. Exact DOM geometry & computed styles (1px = 9525 EMU @ 1280x720)
     2. Isolated <svg> vector diagrams
     3. Native Speaker Notes (<script id="memslides-speaker-notes">)
     4. Automated QA metrics (text overlap, balance skew, safe-zone check)
   ============================================================ */
(function () {
  "use strict";

  var START = "/*__PPTX_START__*/";
  var END = "/*__PPTX_END__*/";

  var STYLE_KEYS = [
    "display", "position", "overflow", "alignItems",
    "fontFamily", "fontSize", "fontWeight", "fontStyle",
    "color", "backgroundColor",
    "textAlign", "lineHeight", "letterSpacing", "textTransform",
    "borderTopWidth", "borderTopColor", "borderTopStyle",
    "borderRightWidth", "borderRightColor", "borderRightStyle",
    "borderBottomWidth", "borderBottomColor", "borderBottomStyle",
    "borderLeftWidth", "borderLeftColor", "borderLeftStyle",
    "borderTopLeftRadius",
    "paddingTop", "paddingRight", "paddingBottom", "paddingLeft"
  ];

  function pick(cs) {
    var o = {};
    for (var i = 0; i < STYLE_KEYS.length; i++) o[STYLE_KEYS[i]] = cs[STYLE_KEYS[i]];
    return o;
  }

  function box(el) {
    var r = el.getBoundingClientRect();
    return {
      x: +r.left.toFixed(2),
      y: +r.top.toFixed(2),
      w: +r.width.toFixed(2),
      h: +r.height.toFixed(2)
    };
  }

  function isInline(el) {
    var d = getComputedStyle(el).display;
    return d === "inline" || d === "inline-block";
  }

  function hasVisibleBoxStyle(cs) {
    var bg = cs.backgroundColor || "";
    if (bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "transparent") return true;
    var sides = ["Top", "Right", "Bottom", "Left"];
    for (var i = 0; i < sides.length; i++) {
      var bw = parseFloat(cs["border" + sides[i] + "Width"]) || 0;
      var bs = (cs["border" + sides[i] + "Style"] || "").toLowerCase();
      if (bw > 0 && bs && bs !== "none" && bs !== "hidden") return true;
    }
    return false;
  }

  function extractMixed(el) {
    var runs = [];
    var skipped = [];
    var inlineNodes = [];
    var hasDirectInline = false;
    var kids = el.childNodes;
    for (var i = 0; i < kids.length; i++) {
      var n = kids[i];
      if (n.nodeType === 3) {
        if (n.nodeValue.trim() === "") {
          if (runs.length > 0 && i < kids.length - 1 && /\s/.test(n.nodeValue)) {
            runs.push({ t: " ", s: pick(getComputedStyle(el)) });
          }
          continue;
        }
        hasDirectInline = true;
        inlineNodes.push(n);
        runs.push({ t: n.nodeValue.replace(/\s+/g, " "), s: pick(getComputedStyle(el)) });
      } else if (n.nodeType === 1) {
        var ntag = n.tagName.toLowerCase();
        if (ntag === "br") {
          runs.push({ br: true });
          continue;
        }
        if (ntag === "script" || ntag === "style") continue;
        var ncs = getComputedStyle(n);
        if (ncs.display === "none" || ncs.visibility === "hidden") continue;
        if (ntag === "svg" || ntag === "img" || ntag === "video") {
          skipped.push(n);
          continue;
        }
        var isAbs = ncs.position === "absolute" || ncs.position === "fixed";
        var isEmptySwatch = n.textContent.trim() === "" && n.children.length === 0 && hasVisibleBoxStyle(ncs);
        var hasLayoutGap = (parseFloat(ncs.marginRight) || 0) >= 6 || (parseFloat(ncs.marginLeft) || 0) >= 6;
        var isStandaloneInline = ncs.display === "inline-block" || isEmptySwatch || hasLayoutGap;
        if (isAbs || !isInline(n) || isStandaloneInline) {
          skipped.push(n);
          continue;
        }
        if (n.children.length) {
          var sub = extractMixed(n);
          if (sub.skipped.length > 0) {
            skipped.push(n);
            continue;
          }
          if (sub.runs && sub.runs.length) {
            hasDirectInline = true;
            inlineNodes.push(n);
            for (var j = 0; j < sub.runs.length; j++) runs.push(sub.runs[j]);
          }
          continue;
        }
        var txt = n.textContent.replace(/\s+/g, " ");
        if (txt.trim() === "") continue;
        hasDirectInline = true;
        inlineNodes.push(n);
        runs.push({
          t: txt,
          s: pick(ncs),
          cls: typeof n.className === "string" ? n.className : "",
          tag: ntag
        });
      }
    }
    var textBox = null;
    if (hasDirectInline && skipped.length > 0 && inlineNodes.length > 0) {
      var minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
      for (var rIdx = 0; rIdx < inlineNodes.length; rIdx++) {
        var rng = document.createRange();
        rng.selectNodeContents(inlineNodes[rIdx]);
        var rects = rng.getClientRects();
        for (var k = 0; k < rects.length; k++) {
          var rc = rects[k];
          if (rc.width <= 0 && rc.height <= 0) continue;
          if (rc.left < minX) minX = rc.left;
          if (rc.top < minY) minY = rc.top;
          if (rc.right > maxX) maxX = rc.right;
          if (rc.bottom > maxY) maxY = rc.bottom;
        }
      }
      if (maxX > minX && maxY > minY) {
        textBox = {
          x: +minX.toFixed(2),
          y: +minY.toFixed(2),
          w: +(maxX - minX).toFixed(2),
          h: +(maxY - minY).toFixed(2)
        };
      }
    }
    return {
      runs: hasDirectInline && runs.length ? runs : null,
      skipped: skipped,
      textBox: textBox
    };
  }

  function runsOf(el) {
    var m = extractMixed(el);
    return m.skipped.length === 0 ? m.runs : null;
  }

  function tableOf(el) {
    var cols = [], rows = [];
    var heads = el.querySelectorAll("thead th");
    if (!heads.length) {
      var firstTr = el.querySelector("tr");
      if (firstTr) heads = firstTr.querySelectorAll("th");
    }
    for (var i = 0; i < heads.length; i++) {
      var hb = heads[i].getBoundingClientRect();
      cols.push({
        w: +hb.width.toFixed(2),
        text: heads[i].textContent.trim(),
        s: pick(getComputedStyle(heads[i])),
        runs: extractMixed(heads[i]).runs
      });
    }
    var trs = el.querySelectorAll("tbody tr");
    if (!trs.length) {
      var allTrs = Array.prototype.slice.call(el.querySelectorAll("tr"));
      trs = heads.length ? allTrs.slice(1) : allTrs;
    }
    for (var j = 0; j < trs.length; j++) {
      var tds = trs[j].querySelectorAll("td");
      if (!tds.length) continue;
      var cells = [];
      for (var k = 0; k < tds.length; k++) {
        cells.push({
          text: tds[k].textContent.trim(),
          s: pick(getComputedStyle(tds[k])),
          cls: tds[k].className || "",
          runs: extractMixed(tds[k]).runs
        });
      }
      rows.push({
        h: +trs[j].getBoundingClientRect().height.toFixed(2),
        cls: trs[j].className || "",
        cells: cells
      });
    }
    var b = el.getBoundingClientRect();
    return {
      kind: "table",
      box: { x: +b.left.toFixed(2), y: +b.top.toFixed(2), w: +b.width.toFixed(2), h: +b.height.toFixed(2) },
      tableStyle: pick(getComputedStyle(el)),
      cols: cols,
      rows: rows
    };
  }

  function walk(el, out) {
    if (!el || el.tagName === "SCRIPT" || el.tagName === "STYLE") return;
    var cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden") return;

    var b = box(el);
    var data = {};
    for (var k in el.dataset) data[k] = el.dataset[k];

    if (el.tagName === "TABLE") {
      var t = tableOf(el);
      t.data = data;
      out.push(t);
      return;
    }

    if (el.tagName.toLowerCase() === "svg") {
      out.push({
        kind: "svg",
        tag: "svg",
        box: b,
        data: data,
        outerHTML: el.outerHTML
      });
      return;
    }

    if (el.tagName === "VIDEO") {
      var srcEl = el.querySelector("source[src]");
      out.push({
        kind: "video",
        tag: "video",
        box: b,
        src: el.getAttribute("src") || (srcEl ? srcEl.getAttribute("src") : "") || "",
        poster: el.getAttribute("poster") || "",
        data: data
      });
      return;
    }

    var node = {
      kind: "node",
      tag: el.tagName.toLowerCase(),
      cls: typeof el.className === "string" ? el.className : "",
      data: data,
      box: b,
      s: pick(cs)
    };

    if (el.tagName === "IMG") {
      node.src = el.getAttribute("src") || "";
      node.naturalW = el.naturalWidth || 0;
      node.naturalH = el.naturalHeight || 0;
      node.objectFit = cs.objectFit || "contain";
    }

    var mixed = el.tagName === "IMG" ? { runs: null, skipped: [], textBox: null } : extractMixed(el);
    var runs = mixed.runs;
    if (runs) {
      node.runs = runs;
      if (mixed.textBox) node.textBox = mixed.textBox;
    }
    if (el.tagName === "LI") {
      var p = el.parentElement;
      var hasExplicitMarker = false;
      for (var mIdx = 0; mIdx < mixed.skipped.length; mIdx++) {
        var sk = mixed.skipped[mIdx];
        var scs = getComputedStyle(sk);
        if ((scs.position === "absolute" || scs.position === "fixed") && sk.textContent.trim() !== "") {
          hasExplicitMarker = true;
          break;
        }
      }
      if (!hasExplicitMarker && p && (p.tagName === "UL" || p.tagName === "OL")) {
        node.listType = p.tagName.toLowerCase();
        node.listIndex = Array.prototype.indexOf.call(p.children, el) + 1;
      }
    }

    out.push(node);

    if (el.tagName !== "IMG") {
      if (!runs) {
        for (var i = 0; i < el.children.length; i++) walk(el.children[i], out);
      } else {
        for (var j = 0; j < mixed.skipped.length; j++) {
          walk(mixed.skipped[j], out);
        }
      }
    }
  }

  function run() {
    var slide = document.querySelector(".slide") || document.body;
    var nodes = [];
    for (var i = 0; i < slide.children.length; i++) walk(slide.children[i], nodes);

    var notesEl = document.querySelector("script#memslides-speaker-notes");
    var speakerNotes = notesEl && notesEl.textContent ? notesEl.textContent.trim() : "";

    var pptxLayout =
      slide.getAttribute("data-pptx-layout") ||
      document.body.getAttribute("data-pptx-layout") ||
      "Title and Content";

    var payload = {
      canvas: { w: slide.offsetWidth || 1280, h: slide.offsetHeight || 720 },
      pptxLayout: pptxLayout,
      speakerNotes: speakerNotes,
      nodes: nodes
    };

    var s = document.createElement("script");
    s.type = "application/json";
    s.id = "__pptx__";
    s.textContent = START + JSON.stringify(payload) + END;
    document.body.appendChild(s);
  }

  if (document.readyState === "complete") {
    setTimeout(run, 60);
  } else {
    window.addEventListener("load", function () { setTimeout(run, 60); });
  }
})();
