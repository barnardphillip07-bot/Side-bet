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
    let stagedClaimEvidence = [];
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
    const claimEvidenceList = document.getElementById("claim-evidence-list");
    const claimEvidenceStatus = document.getElementById("claim-evidence-status");

    const renderClaimEvidence = () => {
      claimEvidenceList.replaceChildren();
      if (!stagedClaimEvidence.length) {
        const empty = document.createElement("p");
        empty.className = "empty-evidence";
        empty.textContent = "No claim/evidence items added yet.";
        claimEvidenceList.append(empty);
        return;
      }
      stagedClaimEvidence.forEach((item, index) => {
        const article = document.createElement("article");
        article.className = "claim-evidence-item";
        const heading = document.createElement("strong");
        heading.textContent = "Claim " + (index + 1) + ": " + item.claim;
        const detail = document.createElement("p");
        detail.textContent = item.evidence_kind + " · " + item.source_locator + " · " + item.relationship;
        const excerpt = document.createElement("p");
        excerpt.textContent = "Evidence inspected: " + item.evidence_excerpt;
        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "remove-claim";
        remove.textContent = "Remove item";
        remove.setAttribute("aria-label", "Remove claim evidence item " + (index + 1));
        remove.addEventListener("click", () => {
          stagedClaimEvidence.splice(index, 1);
          renderClaimEvidence();
          claimEvidenceStatus.textContent = "Claim/evidence item removed from this unsaved review.";
        });
        article.append(heading, detail, excerpt, remove);
        claimEvidenceList.append(article);
      });
    };

    document.getElementById("add-claim-evidence").addEventListener("click", () => {
      const claim = get("claim-text");
      const locator = get("claim-location");
      const excerpt = get("claim-excerpt");
      if (!claim || !locator || !excerpt) {
        claimEvidenceStatus.textContent = "Complete the claim, source locator and evidence excerpt/description before adding.";
        return;
      }
      stagedClaimEvidence.push({
        claim,
        source_locator: locator,
        evidence_kind: get("claim-evidence-kind"),
        evidence_excerpt: excerpt,
        relationship: get("claim-relation")
      });
      document.getElementById("claim-text").value = "";
      document.getElementById("claim-location").value = "";
      document.getElementById("claim-excerpt").value = "";
      renderClaimEvidence();
      claimEvidenceStatus.textContent = "Claim/evidence item added to the pending review. It is not yet recorded.";
    });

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
        article.append(heading, meta, rationale);
        const claimSummary = document.createElement("p");
        claimSummary.textContent = entry.claim_assessments.length + " claim/evidence assessment item(s)";
        article.append(claimSummary);
        entry.claim_assessments.forEach((claim, index) => {
          const claimLine = document.createElement("p");
          claimLine.textContent = "Claim " + (index + 1) + ": " + claim.claim + " — " + claim.relationship + " · " + claim.evidence_kind + " · " + claim.source_locator;
          article.append(claimLine);
        });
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
      refreshReproSources();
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
      const rationale = get("review-rationale");
      if (!resourceId || !reviewer || !rationale || stagedClaimEvidence.length === 0) {
        reviewStatus.textContent = "Select a source, add at least one complete claim/evidence item, and complete the review rationale.";
        return;
      }
      const entry = {
        review_event_id: "DGO-REV-STUDIO-" + String(reviewEvents.length + 1).padStart(3, "0"),
        resource_id: resourceId,
        reviewer_identifier: reviewer,
        reviewer_role: get("reviewer-role"),
        identity_assurance: "SELF_ATTESTED_NOT_AUTHENTICATED",
        outcome: get("review-outcome"),
        claim_assessments: stagedClaimEvidence.map((item) => ({ ...item })),
        rationale,
        open_issues: splitLines(get("review-issues")),
        reviewed_at: new Date().toISOString(),
        event_scope: "LOCAL_PROTOTYPE_REVIEW_ONLY",
        independent_verification: "NOT_PERFORMED"
      };
      reviewEvents.push(entry);
      stagedClaimEvidence = [];
      renderClaimEvidence();
      renderReviews();
      refreshReproSources();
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
    const reproRuns = [];
    const verificationRequests = [];
    const reproForm = document.getElementById("repro-form");
    const reproResource = document.getElementById("repro-resource");
    const reproReview = document.getElementById("repro-review");
    const reproStatus = document.getElementById("repro-status");
    const reproList = document.getElementById("repro-list");
    const reproOutput = document.getElementById("repro-json");
    const exportRepro = document.getElementById("export-repro");
    const verificationForm = document.getElementById("verification-form");
    const verificationRun = document.getElementById("verification-run");
    const verificationStatus = document.getElementById("verification-status");
    const verificationList = document.getElementById("verification-list");
    const verificationOutput = document.getElementById("verification-json");
    const exportVerification = document.getElementById("export-verification");

    const refreshReproSources = () => {
      const selected = reproResource.value;
      reproResource.replaceChildren();
      if (!evidence.length) {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = "Capture a source first";
        reproResource.append(option);
      } else {
        evidence.forEach((record) => {
          const option = document.createElement("option");
          option.value = record.resource_id;
          option.textContent = record.resource_id + " · " + record.title;
          reproResource.append(option);
        });
      }
      reproResource.disabled = evidence.length === 0;
      if (evidence.some((record) => record.resource_id === selected)) reproResource.value = selected;
      reproReview.replaceChildren();
      const none = document.createElement("option");
      none.value = "";
      none.textContent = "No review event selected";
      reproReview.append(none);
      reviewEvents.forEach((entry) => {
        const option = document.createElement("option");
        option.value = entry.review_event_id;
        option.textContent = entry.review_event_id + " · " + entry.resource_id;
        reproReview.append(option);
      });
    };

    const renderRepro = () => {
      reproOutput.value = JSON.stringify(reproRuns, null, 2);
      exportRepro.disabled = reproRuns.length === 0;
      reproList.replaceChildren();
      if (!reproRuns.length) {
        const empty = document.createElement("p");
        empty.className = "empty-evidence";
        empty.textContent = "No run reports recorded.";
        reproList.append(empty);
      } else {
        reproRuns.forEach((run) => {
          const article = document.createElement("article");
          article.className = "review-event";
          const heading = document.createElement("h5");
          heading.textContent = run.run_record_id + " · " + run.reported_outcome;
          const detail = document.createElement("p");
          detail.textContent = run.resource_id + " · " + run.revision + " · " + run.recorded_at;
          const command = document.createElement("p");
          command.textContent = "Command: " + run.command;
          const expected = document.createElement("p");
          expected.textContent = "Expected: " + run.expected_result;
          const observed = document.createElement("p");
          observed.textContent = "Observed: " + run.observed_result;
          article.append(heading, detail, command, expected, observed);
          reproList.append(article);
        });
      }
      verificationRun.replaceChildren();
      if (!reproRuns.length) {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = "Record a run report first";
        verificationRun.append(option);
      } else {
        reproRuns.forEach((run) => {
          const option = document.createElement("option");
          option.value = run.run_record_id;
          option.textContent = run.run_record_id + " · " + run.reported_outcome;
          verificationRun.append(option);
        });
      }
      verificationRun.disabled = reproRuns.length === 0;
    };

    const renderVerification = () => {
      verificationOutput.value = JSON.stringify(verificationRequests, null, 2);
      exportVerification.disabled = verificationRequests.length === 0;
      verificationList.replaceChildren();
      if (!verificationRequests.length) {
        const empty = document.createElement("p");
        empty.className = "empty-evidence";
        empty.textContent = "No verification requests prepared.";
        verificationList.append(empty);
      } else {
        verificationRequests.forEach((request) => {
          const article = document.createElement("article");
          article.className = "review-event";
          const heading = document.createElement("h5");
          heading.textContent = request.request_id + " · " + request.status;
          const detail = document.createElement("p");
          detail.textContent = "Run: " + request.run_record_id + " · Requested reviewer: " + request.requested_reviewer;
          const scope = document.createElement("p");
          scope.textContent = "Scope: " + request.scope;
          article.append(heading, detail, scope);
          verificationList.append(article);
        });
      }
    };

    reproForm.addEventListener("submit", (event) => {
      event.preventDefault();
      let artifactUrl;
      try { artifactUrl = new URL(get("repro-artifact")); } catch { reproStatus.textContent = "Enter a valid absolute artifact/package URL."; return; }
      if (!["http:", "https:"].includes(artifactUrl.protocol)) {
        reproStatus.textContent = "Only HTTP or HTTPS artifact locations are accepted.";
        return;
      }
      const resourceId = reproResource.value;
      if (!resourceId) { reproStatus.textContent = "Capture and select a research resource first."; return; }
      const run = {
        run_record_id: "DGO-RUN-STUDIO-" + String(reproRuns.length + 1).padStart(3, "0"),
        resource_id: resourceId,
        related_review_event_id: reproReview.value || null,
        artifact_location: artifactUrl.href,
        revision: get("repro-revision"),
        environment: get("repro-environment"),
        command: get("repro-command"),
        input_hashes: get("repro-input-hash") || null,
        random_seed_or_nondeterminism: get("repro-seed") || null,
        expected_result: get("repro-expected"),
        observed_result: get("repro-actual"),
        output_hash_or_identifier: get("repro-output-hash") || null,
        log_or_output_location: get("repro-log") || null,
        limitations: get("repro-limitations") || null,
        reported_outcome: get("repro-outcome"),
        execution_attestation: "SELF_REPORTED_NOT_INDEPENDENTLY_CONFIRMED",
        recorded_at: new Date().toISOString(),
        record_scope: "LOCAL_PROTOTYPE_REPRODUCIBILITY_REPORT"
      };
      reproRuns.push(run);
      renderRepro();
      reproStatus.textContent = run.run_record_id + " recorded locally. Execution is self-reported and has not been independently reproduced.";
      reproForm.reset();
      reproResource.value = resourceId;
    });

    exportRepro.addEventListener("click", () => {
      reproOutput.focus();
      reproOutput.select();
      reproStatus.textContent = "Run-record JSON prepared for manual copying. No data has been transmitted.";
    });

    verificationForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const runId = verificationRun.value;
      if (!runId) { verificationStatus.textContent = "Record and select a reproducibility run first."; return; }
      const request = {
        request_id: "DGO-VERIFY-REQUEST-" + String(verificationRequests.length + 1).padStart(3, "0"),
        run_record_id: runId,
        requested_reviewer: get("verification-reviewer"),
        scope: get("verification-scope"),
        predefined_acceptance_criteria: get("verification-criteria"),
        package_and_environment_access: get("verification-access"),
        independence_and_conflict_requirements: get("verification-conflicts"),
        status: "REQUESTED_NOT_PERFORMED",
        identity_assurance: "REQUESTED_REVIEWER_NOT_AUTHENTICATED",
        c5po_status: "NOT_PERFORMED",
        release_authority: false,
        created_at: new Date().toISOString(),
        record_scope: "LOCAL_PROTOTYPE_VERIFICATION_REQUEST_ONLY"
      };
      verificationRequests.push(request);
      renderVerification();
      verificationStatus.textContent = request.request_id + " prepared. C5PO verification remains NOT PERFORMED.";
      verificationForm.reset();
      verificationRun.value = runId;
    });

    exportVerification.addEventListener("click", () => {
      verificationOutput.focus();
      verificationOutput.select();
      verificationStatus.textContent = "Verification request JSON prepared. This is a hand-off request, not a verification result.";
    });

    renderEvidence();
    renderClaimEvidence();
    renderReviews();
    refreshReproSources();
    renderRepro();
    renderVerification();
  }
})();
