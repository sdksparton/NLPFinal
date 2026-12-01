/* The Agents page. Draws site/data/team.json, which pipeline/build.py writes
   from the real files in .claude/agents, .claude/skills and knowledge/. */
(() => {
  "use strict";
  const REPO = "https://github.com/sdksparton/NLPFinal";
  const $ = (sel) => document.querySelector(sel);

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

  // Columns of the workflow. Agents in one column can work at the same time.
  const FLOW = [
    ["Lead", ["orchestrator", "meta-agent"]],
    ["Data", ["dataset-curator"]],
    ["NLP", ["nltk-expert", "spacy-expert"]],
    ["Build", ["build-pipeline-engineer"]],
    ["Site", ["frontend-engineer", "data-viz-designer", "pyodide-engineer"]],
    ["Deploy", ["netlify-engineer"]],
    ["Review", ["qa-engineer", "nlp-evaluator"]],
    ["Docs", ["technical-writer"]],
  ];
  // Dashboard panel -> library -> owning agents.
  const OWNERS = [
    ["How do the reviews feel?", "nltk", ["nltk-expert"]],
    ["Top words and key phrases", "nltk", ["nltk-expert"]],
    ["Who and what gets mentioned", "spacy", ["spacy-expert"]],
    ["Most talked-about things, describing words", "spacy", ["spacy-expert"]],
    ["What players think about each part", "both", ["spacy-expert", "nltk-expert"]],
    ["Analyze your own review (live)", "nltk", ["pyodide-engineer", "nltk-expert"]],
    ["How accurate is it?", "both", ["nlp-evaluator"]],
    ["The 300-review sample", null, ["dataset-curator"]],
    ["The Netlify build that runs both libraries", null, ["build-pipeline-engineer", "netlify-engineer"]],
    ["Page layout, charts and colours", null, ["frontend-engineer", "data-viz-designer"]],
    ["Tests", null, ["qa-engineer"]],
    ["README and Resources page", null, ["technical-writer"]],
  ];
  const LIB = { nltk: "NLTK", spacy: "spaCy", both: "NLTK + spaCy" };

  function draw(team) {
    const byId = Object.fromEntries(team.agents.map((a) => [a.id, a]));
    const chip = (id) => el("a", { class: `agent-chip m-${byId[id].model}`, href: `#agent-${id}`, title: byId[id].job },
      el("b", {}, byId[id].persona), el("span", {}, byId[id].role));

    const t = team.totals;
    const models = (m) => team.agents.filter((a) => a.model === m).length;
    $("#team-stats").replaceChildren(...[
      [t.agents, "agents", "var(--both)"],
      [t.skills, "shared skills", "var(--nltk)"],
      [t.notes, `knowledge notes, ${t.notes_with_sources} with sources`, "var(--spacy)"],
      [`${models("opus")} · ${models("sonnet")} · ${models("haiku")}`, "on Opus · Sonnet · Haiku", "var(--muted)"],
    ].map(([n, text, c]) => el("div", { class: "stat", style: `--c:${c}` }, el("b", {}, n), el("span", {}, text))));

    $("#flow").replaceChildren(...FLOW.map(([title, ids], i) =>
      el("div", { class: "flow-col" }, el("h3", {}, `${i === 0 ? "" : i + ". "}${title}`), ids.filter((id) => byId[id]).map(chip))));

    $("#owners").replaceChildren(el("table", { class: "owners" },
      el("thead", {}, el("tr", {}, el("th", { class: "left" }, "Part of the app"), el("th", {}, "Library"), el("th", { class: "left" }, "Owner"))),
      el("tbody", {}, OWNERS.map(([part, lib, ids]) => el("tr", {},
        el("td", { class: "left" }, part),
        el("td", {}, lib ? el("span", { class: `tag ${lib} sm` }, LIB[lib]) : "–"),
        el("td", { class: "left" }, el("div", { class: "chips" }, ids.filter((id) => byId[id]).map(chip))))))));

    if (team.review) {
      const r = team.review;
      const lead = byId[r.coordinator];
      $("#review").hidden = false;
      $("#review-how").textContent =
        `On ${r.date} ${lead ? `${lead.persona}, the ${lead.role},` : "the orchestrator"} ran a review round: ` +
        `${r.reviews.length} experts worked in parallel, each read its knowledge folder first, and each reported what it checked, found and fixed.`;
      $("#review-summary").textContent = r.summary;
      const rank = { high: 0, medium: 1, low: 2, none: 3 };
      $("#review-cards").replaceChildren(...r.reviews.map((rev) => {
        const a = byId[rev.agent] || { persona: rev.agent, role: "", model: "sonnet" };
        const findings = [...rev.findings].sort((x, y) => rank[x.severity] - rank[y.severity]);
        return el("article", { class: `card agent m-${a.model}` },
          el("div", { class: "agent-head" },
            el("div", { class: "avatar", "aria-hidden": "true" }, a.persona[0]),
            el("div", {}, el("h3", {}, a.persona), el("p", { class: "role" }, a.role)),
            el("span", { class: `model m-${a.model}` }, a.model)),
          el("p", { class: "role" }, `Read first: ${rev.knowledge_used.join(", ")}`),
          el("h4", {}, `Checked (${rev.checked.length})`),
          el("ul", { class: "rv" }, rev.checked.map((c) => el("li", {}, c))),
          el("h4", {}, `Found (${findings.filter((f) => f.severity !== "none").length})`),
          el("ul", { class: "rv" }, findings.map((f) => el("li", {},
            el("span", { class: `sev sev-${f.severity}` }, f.severity === "none" ? "ok" : f.severity), " ", f.text,
            f.file && el("code", {}, f.file)))),
          el("h4", {}, `Fixed (${rev.fixed.length})`),
          el("ul", { class: "rv" }, rev.fixed.length ? rev.fixed.map((c) => el("li", {}, c)) : el("li", {}, "Nothing needed fixing.")));
      }));
    }

    const cards = team.agents.map((a) => el("article", { class: `card agent m-${a.model}`, id: `agent-${a.id}`, "data-model": a.model },
      el("div", { class: "agent-head" },
        el("div", { class: "avatar", "aria-hidden": "true" }, a.persona[0]),
        el("div", {}, el("h3", {}, a.persona), el("p", { class: "role" }, a.role)),
        el("span", { class: `model m-${a.model}`, title: "The model this agent runs on" }, a.model)),
      el("p", { class: "persona" }, `"${a.personality}"`),
      el("p", {}, a.job),
      el("dl", {},
        el("dt", {}, "Owns"), el("dd", {}, a.owns),
        el("dt", {}, "Skills"), el("dd", {}, `${a.skills.length}: ${a.skills.slice(1, 5).join(", ")}${a.skills.length > 5 ? "…" : ""}`),
        el("dt", {}, "Knowledge"), el("dd", {}, `${a.knowledge.length} notes: ${a.knowledge.join(", ")}`)),
      el("p", { class: "links" },
        el("a", { href: `${REPO}/blob/main/.claude/agents/${a.id}.md`, rel: "noopener" }, "Agent file"), " · ",
        el("a", { href: `${REPO}/tree/main/knowledge/${a.id}`, rel: "noopener" }, "Knowledge folder"))));
    $("#agents").replaceChildren(...cards);
    document.querySelectorAll("#model-filter button").forEach((btn) => btn.addEventListener("click", () => {
      document.querySelectorAll("#model-filter button").forEach((b) => b.classList.toggle("on", b === btn));
      cards.forEach((c) => { c.hidden = !!btn.dataset.model && c.dataset.model !== btn.dataset.model; });
    }));

    const select = $("#skill-agent");
    for (const a of team.agents) select.append(el("option", { value: a.id }, `${a.persona}, the ${a.role}`));
    const drawSkills = () => {
      const who = select.value;
      const list = team.skills.filter((s) => !who || s.agents.includes(who));
      $("#skills").replaceChildren(...list.map((s) => el("div", { class: "skill" },
        el("div", {}, el("code", {}, s.name), el("p", {}, s.description)),
        el("div", { class: "shared", title: s.agents.join(", ") },
          s.agents.length === team.agents.length ? "all agents"
            : s.agents.map((id) => el("span", { class: `dot-agent m-${byId[id].model}`, title: `${byId[id].persona}, the ${byId[id].role}` }, byId[id].persona[0]))))));
    };
    select.addEventListener("input", drawSkills);
    drawSkills();
    if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
    document.documentElement.dataset.ready = "1";
  }

  fetch("data/team.json")
    .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
    .then(draw)
    .catch((err) => {
      console.error(err);
      $("#team-stats").replaceChildren(el("p", { class: "note" }, "The team data could not be loaded."));
    });
})();
