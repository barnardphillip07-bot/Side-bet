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
    const reviewEvents = [];
    const get = (id) => document.getElementById(id).value.trim();
    const splitLines = (value) => value.split(/\r?\n/).map((item) => item.trim()).filter(Boolean);
    const splitList = (value) => [...new Set(value.split(",").map((item) => item.trim()).filter(Boolean))];
    const list = document.getElementById("evidence-list");
    const output = document.getElementById("evidence-json");
    const count = document.getElementById("evidence-count");
    const evidenceStatus = document.getElementById("evidence-status");
    const exportButton = document.getElementById("export-evidence");
    const reviewSelect = document.getElementById("review-resource");
    const reviewForm = document.getElementById("review-form");
    const reviewStatus = document.getElementById("review-status");
    const reviewList = document.getElementById("review-list");
    const reviewOutput = document.getElementById("review-json");
    const saveReview = document.getElementById("save-review");
    const exportReviews = document.getElementById("export-reviews");

    const renderReviews = () => {
      reviewOutput.value = JSON.stringify(reviewEvents, null, 2);
      exportReviews.disabled = reviewEvents.length === 0;
      reviewList.replaceChildren();
      if (!reviewEvents.length) {
        const empty = document.createElement("p");
        empty.className = "empty-evidence";
        empty.textContent = "No review events recorded.";
        reviewList.append(empty);
        return;
      }
      reviewEvents.forEach((entry) => {
        const article = document.createElement("article");
        article.className = "review-event";
        const heading = document.createElement("h5");
        heading.textContent = entry.resource_id + " · " + entry.outcome.replaceAll("_", " ");
        const meta = document.createElement("p");
        meta.textContent = entry.reviewer_identifier + " (" + entry.reviewer_role + ") · " + entry.reviewed_at;
        const rationale = document.createElement("p");
        rationale.textContent = entry.rationale;
        const relation = document.createElement("p");
        relation.textContent = "Claim/evidence: " + entry.claim_evidence_relation;
        article.append(heading, meta, rationale, relation);
        if (entry.open_issues.length) {
          const issues = document.createElement("p");
          issues.textContent = "Open issues: " + entry.open_issues.join("; ");
          article.append(issues);
        }
        reviewList.append(article);
      });
    };

    const refreshReviewSources = () => {
      const selected = reviewSelect.value;
      reviewSelect.replaceChildren();
      evidence.forEach((record) => {
        const option = document.createElement("option");
        option.value = record.resource_id;
        option.textContent = record.resource_id + " — " + record.title;
        reviewSelect.append(option);
      });
      reviewSelect.disabled = evidence.length === 0;
      saveReview.disabled = evidence.length === 0;
      if (evidence.some((record) => record.resource_id === selected)) reviewSelect.value = selected;
      else if (evidence.length) reviewSelect.value = evidence[evidence.length - 1].resource_id;
      else {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = "Capture a source first";
        reviewSelect.append(option);
      }
    };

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
      } else {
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
      }
      refreshReviewSources();
    };

    evidenceForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const sourceUrl = get("ev-url");
      let parsedUrl;
      try { parsedUrl = new URL(sourceUrl); } catch { evidenceStatus.textContent = "Enter a valid absolute source URL."; return; }
      if (!["http:", "https:"].includes(parsedUrl.protocol)) {
        evidenceStatus.textContent = "Only HTTP or HTTPS source URLs are accepted.";
        return;
      }
      const mapping = splitList(get("ev-mapping"));
      if (!mapping.length) { evidenceStatus.textContent = "Add at least one DingoOS mapping."; return; }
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
      evidenceStatus.textContent = record.resource_id + " captured locally as UNREVIEWED. It has not been checked, uploaded or saved.";
      evidenceForm.reset();
    });

    exportButton.addEventListener("click", () => {
      output.focus();
      output.select();
      evidenceStatus.textContent = "Resource JSON prepared. Copy manually; no data has been transmitted.";
    });

    reviewForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const resourceId = reviewSelect.value;
      const reviewer = get("reviewer-id");
      const relation = get("review-claim-link");
      const rationale = get("review-rationale");
      if (!resourceId || !reviewer || !relation || !rationale) {
        reviewStatus.textContent = "Select a source and complete all required review fields.";
        return;
      }
      const entry = {
        review_event_id: "DGO-REV-STUDIO-" + String(reviewEvents.length + 1).padStart(3, "0"),
        resource_id: resourceId,
        reviewer_identifier: reviewer,
        reviewer_role: get("reviewer-role"),
        identity_assurance: "SELF_ATTESTED_NOT_AUTHENTICATED",
        outcome: get("review-outcome"),
        claim_evidence_relation: relation,
        rationale,
        open_issues: splitLines(get("review-issues")),
        reviewed_at: new Date().toISOString(),
        event_scope: "LOCAL_PROTOTYPE_REVIEW_ONLY",
        independent_verification: "NOT_PERFORMED"
      };
      reviewEvents.push(entry);
      renderReviews();
      reviewStatus.textContent = entry.review_event_id + " recorded locally. The source resource remains UNREVIEWED; no schema status was promoted.";
      const keepSource = resourceId;
      reviewForm.reset();
      refreshReviewSources();
      reviewSelect.value = keepSource;
    });

    exportReviews.addEventListener("click", () => {
      reviewOutput.focus();
      reviewOutput.select();
      reviewStatus.textContent = "Review-event JSON prepared. This proposed event model is separate from PR #24; copy manually.";
    });
    renderEvidence();
    renderReviews();
  }
})();
