"use strict";
(() => {
  const form = document.getElementById("request-form");
  if (!form) return;
  const fields = {
    productName: document.getElementById("product-name"),
    problem: document.getElementById("problem"),
    audience: document.getElementById("audience"),
    productType: document.getElementById("product-type"),
    constraints: document.getElementById("constraints")
  };
  const preview = {
    title: document.getElementById("brief-title"),
    problem: document.getElementById("brief-problem"),
    audience: document.getElementById("brief-audience"),
    type: document.getElementById("brief-type"),
    constraints: document.getElementById("brief-constraints")
  };
  const status = document.getElementById("form-status");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const values = Object.fromEntries(Object.entries(fields).map(([key, element]) => [key, element.value.trim()]));
    if (!values.productName || !values.problem) {
      status.textContent = "Please provide a product name and problem statement.";
      return;
    }
    preview.title.textContent = values.productName;
    preview.problem.textContent = values.problem;
    preview.audience.textContent = values.audience || "Not specified";
    preview.type.textContent = values.productType;
    preview.constraints.textContent = values.constraints || "No constraints supplied";
    status.textContent = "Brief preview updated in this browser session only. Nothing has been saved or transmitted.";
  });

  const evidenceForm = document.getElementById("evidence-form");
  if (evidenceForm) {
    const evidence = [];
    const get = (id) => document.getElementById(id).value.trim();
    const splitLines = (value) => value.split(/\r?\n/).map((item) => item.trim()).filter(Boolean);
    const splitList = (value) => [...new Set(value.split(",").map((item) => item.trim()).filter(Boolean))];
    const list = document.getElementById("evidence-list");
    const output = document.getElementById("evidence-json");
    const count = document.getElementById("evidence-count");
    const status = document.getElementById("evidence-status");
    const exportButton = document.getElementById("export-evidence");
    const renderEvidence = () => {
      count.textContent = evidence.length + (evidence.length === 1 ? " SESSION RECORD" : " SESSION RECORDS");
      exportButton.disabled = evidence.length === 0;
      output.value = JSON.stringify(evidence, null, 2);
      list.replaceChildren();
      if (!evidence.length) {
        const empty = document.createElement("p");
        empty.className = "empty-evidence";
        empty.textContent = "No evidence captured yet.";
        list.append(empty);
        return;
      }
      evidence.forEach((record) => {
        const article = document.createElement("article");
        article.className = "captured-evidence";
        const heading = document.createElement("h4");
        heading.textContent = record.title;
        const meta = document.createElement("p");
        meta.textContent = record.organisation + " · " + record.resource_type + " · " + record.source_class;
        const link = document.createElement("a");
        link.href = record.source_url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = record.source_url;
        const state = document.createElement("span");
        state.className = "review-state";
        state.textContent = record.review_status;
        article.append(heading, meta, link, state);
        list.append(article);
      });
    };
    evidenceForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const sourceUrl = get("ev-url");
      let parsedUrl;
      try { parsedUrl = new URL(sourceUrl); } catch { status.textContent = "Enter a valid absolute source URL."; return; }
      if (!["http:", "https:"].includes(parsedUrl.protocol)) {
        status.textContent = "Only HTTP or HTTPS source URLs are accepted.";
        return;
      }
      const mapping = splitList(get("ev-mapping"));
      if (!mapping.length) { status.textContent = "Add at least one DingoOS mapping."; return; }
      const nextId = "DGO-RES-STUDIO-" + String(evidence.length + 1).padStart(3, "0");
      const record = {
        resource_id: nextId,
        title: get("ev-title"),
        organisation: get("ev-organisation"),
        resource_type: get("ev-type"),
        source_url: sourceUrl,
        publication_date: get("ev-publication") || null,
        captured_at: new Date().toISOString(),
        revision_or_hash: get("ev-revision") || null,
        source_class: get("ev-class"),
        licence_or_rights: get("ev-rights") || null,
        claim_summary: get("ev-claim") || null,
        method_summary: get("ev-method") || null,
        limitations: splitLines(get("ev-limitations")),
        data_code_availability: get("ev-data-code"),
        reproduction_status: get("ev-reproduction"),
        review_status: "UNREVIEWED",
        dingoos_mapping: mapping,
        related_work_ids: splitList(get("ev-related")),
        notes: splitLines(get("ev-notes"))
      };
      evidence.push(record);
      renderEvidence();
      status.textContent = record.resource_id + " captured locally as UNREVIEWED. It has not been checked, uploaded or saved.";
      evidenceForm.reset();
    });
    exportButton.addEventListener("click", () => {
      output.focus();
      output.select();
      status.textContent = "JSON export prepared in the read-only field. Copy it manually; no data has been transmitted.";
    });
    renderEvidence();
  }
})();