/* PixelPulse dashboard. Reads the JSON that pipeline/build.py wrote at build
   time and draws every panel. Review text always goes through textContent,
   never innerHTML, so nothing in the dataset can inject markup. */
(() => {
  "use strict";

  const ENT_COLORS = {
    PLATFORM: "#7df9ff", BRAND: "#ffd166", GAME: "#ff8fd8", PERSON: "#b9a7ff",
    ORG: "#9be7c4", GPE: "#ffb38a", PRODUCT: "#a8d1ff", WORK_OF_ART: "#e6c9ff",
    NORP: "#d3f2a0", LOC: "#ffc9c9", FAC: "#cfd8dc",
  };
  const $ = (sel) => document.querySelector(sel);
  const fmt = (n) => n.toLocaleString("en-US");
  const pct = (n, total) => (total ? Math.round((n / total) * 100) : 0);
  const signed = (n) => (n > 0 ? "+" : "") + n.toFixed(2);

  function el(tag, props = {}, ...kids) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) {
      if (k === "class") node.className = v;
      else if (k === "style") node.style.cssText = v;
      else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
      else if (v !== false && v != null) node.setAttribute(k, v);
    }
    for (const kid of kids.flat()) {
      if (kid == null || kid === false) continue;
      node.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
    return node;
  }
  const stars = (n) => el("span", { class: "stars", "aria-label": `${n} out of 5 stars` }, "★".repeat(n) + "☆".repeat(5 - n));
  const tag = (kind, text) => el("span", { class: `tag ${kind}` }, text);

  function bars(target, rows, color) {
    const max = Math.max(...rows.map((r) => r.count), 1);
    target.replaceChildren(
      ...rows.map((r) =>
        el("div", { class: "bar" },
          r.node || el("span", { class: "name", title: r.name }, r.name),
          el("span", { class: "track" }, el("span", { class: "fill", style: `width:${(r.count / max) * 100}%;--c:${color}` })),
          el("span", { class: "num" }, r.count)))
    );
  }

  function stack(counts, total, showNumbers = true) {
    const order = ["positive", "neutral", "negative"];
    const label = order.map((k) => `${counts[k]} ${k}`).join(", ");
    return el("div", { class: "stack", role: "img", "aria-label": label },
      order.filter((k) => counts[k] > 0).map((k) => {
        const share = pct(counts[k], total);
        return el("span", { class: k, style: `width:${(counts[k] / total) * 100}%`, title: `${counts[k]} ${k} (${share}%)` },
          showNumbers && share >= 9 ? `${share}%` : "");
      }));
  }

  // ------------------------------------------------------------------ hero
  function drawHero(s) {
    $("#h-count").textContent = fmt(s.meta.review_count);
    const tiles = [
      [fmt(s.meta.review_count), "reviews read", null, "var(--muted)"],
      [fmt(s.nltk.token_total), "tokens split and counted", ["nltk", "NLTK"], "var(--nltk)"],
      [fmt(s.spacy.entity_total), "entities found", ["spacy", "spaCy"], "var(--spacy)"],
      [fmt(s.aspects.scored_pairs), "opinions tied to an aspect", ["both", "NLTK + spaCy"], "var(--both)"],
    ];
    $("#stats").replaceChildren(...tiles.map(([n, text, t, c]) =>
      el("div", { class: "stat", style: `--c:${c}` }, el("b", {}, n), el("span", {}, text), t && el("div", {}, tag(t[0], t[1])))));
    $("#build-meta").textContent =
      `Built ${s.meta.built_at} with NLTK ${s.meta.nltk_version}, spaCy ${s.meta.spacy_version} ` +
      `(${s.meta.spacy_model} ${s.meta.spacy_model_version}) on Python ${s.meta.python_version}.`;
  }

  // ------------------------------------------------------------- sentiment
  function drawSentiment(s) {
    const total = s.meta.review_count, c = s.nltk.labels;
    $("#sent-overall").replaceChildren(
      stack(c, total),
      el("div", { class: "stack-key" }, ["positive", "neutral", "negative"].map((k) =>
        el("span", {}, el("span", { class: `dot ${k}` }), `${k[0].toUpperCase() + k.slice(1)}: ${c[k]} (${pct(c[k], total)}%)`))),
      el("p", { class: "note" }, `VADER called ${pct(c.positive, total)}% of the reviews positive, even though the sample has the same number of reviews at every star level. It leans positive.`));
    $("#sent-stars").replaceChildren(...[...s.nltk.by_star].reverse().map((row) =>
      el("div", { class: "star-row" }, stars(row.star), stack(row, row.count, false),
        el("span", { class: "avg", title: "Mean VADER compound score" }, `avg ${signed(row.mean_compound)}`))));
  }

  // ----------------------------------------------------------------- words
  function drawWords(s) {
    const draw = (key) => {
      const color = key === "negative" ? "var(--neg)" : key === "positive" ? "var(--pos)" : "var(--nltk)";
      bars($("#top-words"), s.nltk.top_words[key].slice(0, 16).map((w) => ({ name: w.word, count: w.count })), color);
    };
    draw("all");
    document.querySelectorAll("[data-words]").forEach((btn) =>
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-words]").forEach((b) => b.classList.toggle("on", b === btn));
        draw(btn.dataset.words);
      }));
    $("#phrases").replaceChildren(...s.nltk.key_phrases.map((p) =>
      el("span", { class: "chip nl", title: `likelihood ratio ${p.score}` }, p.phrase, el("i", {}, `×${p.count}`))));
    $("#token-note").textContent =
      `${fmt(s.nltk.token_total)} tokens, ${fmt(s.nltk.word_total)} words, ${fmt(s.nltk.vocabulary)} different words. ` +
      `After stopword removal ${fmt(s.nltk.content_word_total)} words are left to count.`;
  }

  // -------------------------------------------------------------- entities
  function drawEntities(s) {
    $("#ent-tables").replaceChildren(...s.spacy.entities.filter((t) => t.total >= 3).map((t) => {
      const card = el("div", { class: "card ent-card" },
        el("h3", {}, el("span", { class: "swatch", style: `background:${ENT_COLORS[t.label]}` }), t.title,
          el("span", { class: `src ${t.source}` }, t.source === "ruler" ? "EntityRuler" : "en_core_web_sm")),
        el("p", { class: "explain" }, `${t.label}: ${t.explain}. ${t.total} mentions, ${t.unique} different.`));
      const holder = el("div", { class: "bars" });
      bars(holder, t.items.slice(0, 8).map((i) => ({
        count: i.count,
        node: el("button", { class: "name", type: "button", title: `Show reviews that mention ${i.name}`,
          onclick: () => filterByEntity(`${t.label}|${i.name}`) }, i.name),
      })), ENT_COLORS[t.label]);
      card.append(holder);
      return card;
    }));

    // displaCy markup is produced by spaCy at build time (it escapes the text).
    $("#displacy-ents").replaceChildren(...s.displacy.entities.map((d) => {
      const box = el("div", { class: "sample" });
      box.innerHTML = d.html;
      return box;
    }));

    bars($("#chunks"), s.spacy.noun_chunks.slice(0, 14).map((c) => ({ name: c.phrase, count: c.count })), "var(--spacy)");
    $("#adjs").replaceChildren(...s.spacy.adjectives.map((a) => el("span", { class: "chip sp" }, a.lemma, el("i", {}, a.count))));
    $("#verbs").replaceChildren(...s.spacy.verbs.map((a) => el("span", { class: "chip sp" }, a.lemma, el("i", {}, a.count))));
  }

  // --------------------------------------------------------------- aspects
  function drawAspects(s) {
    const p = s.displacy.parse;
    $("#parse-svg").innerHTML = p.svg; // SVG generated by displaCy at build time
    const pair = p.pairs[0];
    $("#parse-steps").replaceChildren(
      el("li", {}, tag("spacy sm", "spaCy"), `parses "${p.sentence}" and labels every word's job in the sentence.`),
      pair && el("li", {}, tag("spacy sm", "spaCy"), `follows the arrows: the subject is "${pair.aspect}" and the adjective that describes it is "${pair.opinion}".`),
      pair && el("li", {}, tag("nltk sm", "NLTK"), `VADER scores "${pair.opinion}" at `, el("b", { class: pair.score >= 0 ? "verdict-ok" : "verdict-bad" }, signed(pair.score)), "."),
      el("li", {}, tag("both sm", "Both"), "Repeat for every review and average the scores for each aspect."));

    $("#aspect-note").textContent = `${s.aspects.scored_pairs} opinions matched to an aspect · bar = average VADER score`;
    $("#aspect-rows").replaceChildren(...s.aspects.rows.map((a) => {
      const width = Math.min(Math.abs(a.mean), 1) * 50;
      const ex = a.examples[0];
      return el("div", { class: "aspect" },
        el("div", { class: "aspect-top" },
          el("div", { class: "nm" }, a.aspect, el("small", {}, `${a.mentions} opinions · ${a.positive} good, ${a.negative} bad`)),
          el("div", { class: "diverge", role: "img", "aria-label": `Average score ${signed(a.mean)}` },
            el("span", { class: a.mean >= 0 ? "p" : "n", style: `width:${width}%` })),
          el("div", { class: `sc ${a.mean >= 0 ? "verdict-ok" : "verdict-bad"}` }, signed(a.mean))),
        el("div", { class: "chips" }, a.opinions.map((o) => el("span", { class: "chip" }, o.text, o.count > 1 && el("i", {}, `×${o.count}`)))),
        ex && el("blockquote", {}, `"${ex.sentence}"`));
    }));
  }

  // -------------------------------------------------------------- explorer
  let reviews = [];
  let shown = 12;

  function highlight(text, ents, query) {
    const frag = document.createDocumentFragment();
    const plain = (chunk) => {
      if (!query) return frag.append(chunk);
      const low = chunk.toLowerCase();
      let i = 0, at;
      while ((at = low.indexOf(query, i)) !== -1) {
        frag.append(chunk.slice(i, at), el("mark", { class: "hit" }, chunk.slice(at, at + query.length)));
        i = at + query.length;
      }
      frag.append(chunk.slice(i));
    };
    let pos = 0;
    for (const [start, end, label, name, src] of [...ents].sort((a, b) => a[0] - b[0])) {
      if (start < pos) continue;
      plain(text.slice(pos, start));
      frag.append(el("mark", { class: "ent", style: `--c:${ENT_COLORS[label] || "#ccc"}`,
        title: `${label} · ${name} · found by ${src === "ruler" ? "the EntityRuler" : "en_core_web_sm"}` },
        text.slice(start, end), el("sub", {}, label)));
      pos = end;
    }
    plain(text.slice(pos));
    return frag;
  }

  function drawReviews() {
    const q = $("#f-q").value.trim().toLowerCase();
    const star = $("#f-star").value, lab = $("#f-label").value, ent = $("#f-ent").value;
    const hits = reviews.filter((r) =>
      (!star || r.rating === +star) && (!lab || r.label === lab) &&
      (!ent || r.ents.some((e) => (ent.includes("|") ? `${e[2]}|${e[3]}` === ent : e[2] === ent))) &&
      (!q || (r.title + " " + r.text).toLowerCase().includes(q)));
    $("#f-count").textContent = `${hits.length} of ${reviews.length} reviews`;
    $("#review-list").replaceChildren(...hits.slice(0, shown).map((r) =>
      el("article", { class: "review" },
        el("div", { class: "meta" }, stars(r.rating),
          el("span", { class: `score ${r.label}`, title: "NLTK VADER compound score" }, `VADER ${signed(r.compound)}`),
          el("span", {}, r.year), r.verified && el("span", {}, "verified purchase")),
        el("h4", {}, r.title),
        el("p", {}, highlight(r.text, r.ents, q)),
        r.pairs.length > 0 && el("div", { class: "chips" }, r.pairs.slice(0, 5).map(([aspect, opinion, score]) =>
          el("span", { class: `chip ${score > 0 ? "p" : "n"}`, title: "spaCy linked them, VADER scored it" }, `${aspect}: ${opinion}`, el("i", {}, signed(score))))))));
    $("#more").hidden = hits.length <= shown;
  }

  function filterByEntity(value) {
    const sel = $("#f-ent");
    if (![...sel.options].some((o) => o.value === value)) sel.append(el("option", { value }, value.split("|")[1]));
    sel.value = value;
    shown = 12;
    drawReviews();
    $("#explorer").scrollIntoView();
  }

  function setupExplorer(s, list) {
    reviews = list;
    const sel = $("#f-ent");
    for (const t of s.spacy.entities.filter((t) => t.total >= 3)) {
      const group = el("optgroup", { label: t.title });
      group.append(el("option", { value: t.label }, `Any ${t.title.toLowerCase()}`));
      for (const i of t.items.slice(0, 6)) group.append(el("option", { value: `${t.label}|${i.name}` }, i.name));
      sel.append(group);
    }
    for (const id of ["#f-q", "#f-star", "#f-label", "#f-ent"])
      $(id).addEventListener("input", () => { shown = 12; drawReviews(); });
    $("#f-clear").addEventListener("click", () => {
      for (const id of ["#f-q", "#f-star", "#f-label", "#f-ent"]) $(id).value = "";
      shown = 12; drawReviews();
    });
    $("#more").addEventListener("click", () => { shown += 12; drawReviews(); });
    drawReviews();
  }

  // -------------------------------------------------------------- accuracy
  function drawHonesty(s) {
    const ev = s.evaluation;
    const kpi = (n, text) => el("div", { class: "kpi" }, el("b", {}, n), el("span", {}, text));
    $("#eval-numbers").replaceChildren(
      kpi(`${Math.round(ev.three_class_accuracy * 100)}%`, `agree with the stars (${ev.three_class_correct}/${ev.total})`),
      kpi(`${Math.round(ev.polar_accuracy * 100)}%`, `on 1-2 and 4-5 star reviews (${ev.polar_correct}/${ev.polar_total})`),
      kpi(ev.macro_f1.toFixed(2), "macro F1 over 3 classes"));
    const order = ["positive", "neutral", "negative"];
    $("#eval-matrix").replaceChildren(el("table", {},
      el("caption", { class: "sr" }, "Confusion matrix: star rating against VADER label"),
      el("thead", {}, el("tr", {}, el("th", { class: "left" }, "Stars say ↓ / VADER says →"), order.map((o) => el("th", {}, o)))),
      el("tbody", {}, order.map((exp) => el("tr", {}, el("th", { class: "left" }, exp),
        order.map((pred) => el("td", { class: exp === pred ? "diag" : "" }, ev.matrix[exp][pred])))))));

    const ner = ev.ner;
    if (ner) {
      $("#ner-check").replaceChildren(
        el("div", { class: "kpis" },
          kpi(`${ner.model.right} of ${ner.model.checked}`, "en_core_web_sm entities were right"),
          kpi(`${ner.ruler.right} of ${ner.ruler.checked}`, "EntityRuler entities were right")),
        el("table", {},
          el("thead", {}, el("tr", {}, el("th", { class: "left" }, "spaCy said"), el("th", {}, "Label"), el("th", { class: "left" }, "Really"))),
          el("tbody", {}, ner.examples.map((x) => el("tr", {},
            el("td", { class: "left" }, x.text), el("td", {}, x.label),
            el("td", { class: `left ${x.correct ? "verdict-ok" : "verdict-bad"}` }, (x.correct ? "✓ " : "✗ ") + x.note))))),
        el("p", { class: "note" }, ner.method));
    }

    const missCard = (m, why) => el("div", { class: "miss" },
      el("div", { class: "meta" }, stars(m.rating), " ", el("span", { class: `score ${m.compound >= 0 ? "positive" : "negative"}` }, `VADER ${signed(m.compound)}`)),
      el("p", {}, m.text.length > 300 ? m.text.slice(0, 300) + "…" : m.text),
      el("p", { class: "note" }, why));
    $("#misses").replaceChildren(
      ...ev.misses.low_star_scored_positive.slice(0, 2).map((m) => missCard(m, "Low stars, but VADER heard happy words. It adds up word scores and cannot tell what the complaint is about.")),
      ...ev.misses.high_star_scored_negative.slice(0, 2).map((m) => missCard(m, "High stars, but VADER heard negative words. Game talk like \"kill\", \"enemy\" or \"hard\" counts against a happy review.")));
  }

  // ------------------------------------------------------------------ boot
  async function boot() {
    try {
      const [summary, list] = await Promise.all(
        ["data/summary.json", "data/reviews.json"].map(async (url) => {
          const res = await fetch(url);
          if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
          return res.json();
        }));
      drawHero(summary); drawSentiment(summary); drawWords(summary); drawEntities(summary);
      drawAspects(summary); setupExplorer(summary, list); drawHonesty(summary);
      document.documentElement.dataset.ready = "1";
    } catch (err) {
      console.error(err);
      $("#stats").replaceChildren(el("p", { class: "note" }, "The analysis data could not be loaded. Run python pipeline/build.py and serve the site folder."));
    }
  }
  boot();
})();
