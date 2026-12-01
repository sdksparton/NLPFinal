/* "Analyze your own review": NLTK running in the browser through Pyodide.

   Owner: pyodide-engineer agent.

   Pyodide is loaded only when the visitor presses the button, from the
   official jsDelivr distribution at a pinned version. The Python file and
   the NLTK data are this site's own files, written by pipeline/build.py. */
(() => {
  "use strict";

  const PYODIDE_VERSION = "314.0.8";
  const PYODIDE_BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

  const $ = (sel) => document.querySelector(sel);
  const button = $("#live-run"), status = $("#live-status"), out = $("#live-out"), box = $("#live-text");
  let ready = null;

  function el(tag, props = {}, ...kids) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) {
      if (k === "class") node.className = v;
      else if (k === "style") node.style.cssText = v;
      else if (v !== false && v != null) node.setAttribute(k, v);
    }
    for (const kid of kids.flat()) {
      if (kid == null || kid === false) continue;
      node.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
    return node;
  }
  const signed = (n) => (n > 0 ? "+" : "") + n.toFixed(2);
  const say = (text) => { status.textContent = text; };

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.onload = resolve;
      s.onerror = () => reject(new Error("Could not download Pyodide. Check your connection and try again."));
      document.head.append(s);
    });
  }

  async function start() {
    say("Downloading Python (Pyodide)...");
    await loadScript(PYODIDE_BASE + "pyodide.js");
    const pyodide = await globalThis.loadPyodide({ indexURL: PYODIDE_BASE });
    say("Installing NLTK in your browser...");
    await pyodide.loadPackage("nltk");
    say("Loading the VADER lexicon, stopwords and tokenizer data...");
    const [zip, code] = await Promise.all([
      fetch("py/nltk_data.zip").then((r) => { if (!r.ok) throw new Error("nltk_data.zip missing"); return r.arrayBuffer(); }),
      fetch("py/nltk_core.py").then((r) => { if (!r.ok) throw new Error("nltk_core.py missing"); return r.text(); }),
    ]);
    pyodide.unpackArchive(zip, "zip", { extractDir: "/nltk_data" });
    pyodide.FS.writeFile("/home/pyodide/nltk_core.py", code);
    pyodide.runPython(`
import json, nltk
import nltk_core
nltk_core.add_data_path("/nltk_data")

def pixelpulse_analyze(text):
    return json.dumps(nltk_core.analyze_one(text))

pixelpulse_versions = json.dumps({"nltk": nltk.__version__})
`);
    const versions = JSON.parse(pyodide.globals.get("pixelpulse_versions"));
    return { analyze: pyodide.globals.get("pixelpulse_analyze"), versions, python: pyodide.version };
  }

  function render(result, runtime, ms) {
    const o = result.overall;
    const verdict = el("div", {},
      el("h4", {}, "VADER verdict"),
      el("div", { class: `verdict ${o.label}` }, `${o.label[0].toUpperCase() + o.label.slice(1)} (${signed(o.compound)})`),
      el("div", { class: "gauge", role: "img", "aria-label": `Compound score ${signed(o.compound)} on a scale from -1 to +1` },
        el("i", { style: `left:${((o.compound + 1) / 2) * 100}%` })),
      el("div", { class: "gauge-scale" }, el("span", {}, "-1 negative"), el("span", {}, "0"), el("span", {}, "+1 positive")),
      el("p", { class: "note" }, `Share of the text that is positive ${Math.round(o.pos * 100)}%, neutral ${Math.round(o.neu * 100)}%, negative ${Math.round(o.neg * 100)}%.`));

    const sentences = el("div", {},
      el("h4", {}, `Sentence by sentence (sent_tokenize found ${result.sentence_count})`),
      result.sentences.map((s) => el("div", { class: "sent-row" }, el("span", {}, s.text),
        el("span", { class: `score ${s.label}` }, signed(s.compound)))));

    const tokens = el("div", {},
      el("h4", {}, `Tokens (word_tokenize found ${result.token_count})`),
      el("div", { class: "toks" }, result.tokens.map((t) => {
        const kind = !t.alpha ? "punct" : t.v > 0 ? "pos" : t.v < 0 ? "neg" : t.stop ? "stop" : "";
        const title = t.v != null ? `VADER lexicon value ${t.v}` : t.stop && t.alpha ? "stopword, removed before counting" : "";
        return el("span", { class: `tok ${kind}`, title }, t.t, t.v != null && t.alpha && el("sup", {}, signed(t.v)));
      })),
      el("p", { class: "note" }, "Green and red words are in the VADER lexicon with that score. Crossed-out words are stopwords."));

    const words = el("div", {},
      el("h4", {}, "Words left after stopword removal (FreqDist)"),
      el("div", { class: "chips" }, result.top_words.length
        ? result.top_words.map(([w, c]) => el("span", { class: "chip nl" }, w, el("i", {}, `×${c}`)))
        : el("span", { class: "note" }, "Nothing left. Try a longer review.")),
      el("p", { class: "note" }, `Ran in ${ms} ms with NLTK ${runtime.versions.nltk} on Pyodide ${runtime.python}, entirely in this browser tab.`));

    out.replaceChildren(el("div", { class: "live-grid" }, verdict, sentences, tokens, words));
    out.hidden = false;
  }

  async function run() {
    const text = box.value.trim();
    if (!text) { say("Type a review first."); box.focus(); return; }
    button.disabled = true;
    try {
      if (!ready) ready = start();
      const runtime = await ready;
      const t0 = performance.now();
      const result = JSON.parse(runtime.analyze(text));
      render(result, runtime, Math.round(performance.now() - t0));
      say("Done. Edit the text and run it again.");
    } catch (err) {
      console.error(err);
      ready = null;
      say(`Something went wrong: ${err.message}`);
    } finally {
      button.disabled = false;
    }
  }

  button.addEventListener("click", run);
  document.querySelectorAll("[data-sample]").forEach((b) =>
    b.addEventListener("click", () => { box.value = b.dataset.sample; run(); }));
})();
