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
    let reproductionRuns = [];
    let verificationEvents = [];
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
    const reproductionForm = document.getElementById("reproduction-form");
    const reproductionStatus = document.getElementById("reproduction-status");
    const reproductionResource = document.getElementById("reproduction-resource");
    const reproductionReview = document.getElementById("reproduction-review");
    const reproductionList = document.getElementById("reproduction-list");
    const reproductionOutput = document.getElementById("reproduction-json");
    const exportReproductions = document.getElementById("export-reproductions");
    const verificationForm = document.getElementById("verification-form");
    const verificationStatus = document.getElementById("verification-status");
    const verificationReview = document.getElementById("verification-review");
    const verificationRun = document.getElementById("verification-run");
    const verificationList = document.getElementById("verification-list");
    const verificationOutput = document.getElementById("verification-json");
    const exportVerifications = document.getElementById("export-verifications");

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

    const fillSelect = (select, records, idKey, labelFor, emptyLabel) => {
      const previous = select.value; select.replaceChildren();
      records.forEach((record) => { const option=document.createElement("option"); option.value=record[idKey]; option.textContent=labelFor(record); select.append(option); });
      select.disabled = records.length === 0;
      if (records.some((record)=>record[idKey]===previous)) select.value=previous;
      else if(records.length) select.value=records[records.length-1][idKey];
      else { const option=document.createElement("option"); option.value=""; option.textContent=emptyLabel; select.append(option); }
    };
    const refreshQualificationSources = () => {
      fillSelect(reproductionResource,evidence,"resource_id",(r)=>r.resource_id+" — "+r.title,"Capture a source first");
      fillSelect(reproductionReview,reviewEvents,"review_event_id",(r)=>r.review_event_id+" — "+r.resource_id,"Record a source review first");
      fillSelect(verificationReview,reviewEvents,"review_event_id",(r)=>r.review_event_id+" — "+r.resource_id,"Record a source review first");
      fillSelect(verificationRun,reproductionRuns,"reproduction_event_id",(r)=>r.reproduction_event_id+" — "+r.reproduction_status,"Record a reproduction attempt first");
      document.getElementById("save-reproduction").disabled=!evidence.length||!reviewEvents.length;
      document.getElementById("save-verification").disabled=!reviewEvents.length||!reproductionRuns.length;
    };
    const renderReproductions = () => {
      reproductionOutput.value=JSON.stringify(reproductionRuns,null,2); exportReproductions.disabled=!reproductionRuns.length; reproductionList.replaceChildren();
      if(!reproductionRuns.length){const e=document.createElement("p");e.className="empty-evidence";e.textContent="No reproduction attempts recorded.";reproductionList.append(e);return;}
      reproductionRuns.forEach((run)=>{const a=document.createElement("article");a.className="review-event";const h=document.createElement("h5");h.textContent=run.reproduction_event_id+" · "+run.reproduction_status;const m=document.createElement("p");m.textContent=run.resource_id+" · "+run.review_event_id+" · experimenter "+run.experimenter_identifier;const d=document.createElement("p");d.textContent="Protocol "+run.protocol_version+" · "+run.recorded_at+" · artifacts: "+run.raw_artifact_references;const hashes=document.createElement("p");hashes.textContent="Inputs: "+run.input_hashes.join("; ")+" · Outputs: "+run.output_hashes.join("; ");a.append(h,m,d,hashes);reproductionList.append(a);});
    };
    const renderVerifications = () => {
      verificationOutput.value=JSON.stringify(verificationEvents,null,2); exportVerifications.disabled=!verificationEvents.length; verificationList.replaceChildren();
      if(!verificationEvents.length){const e=document.createElement("p");e.className="empty-evidence";e.textContent="No independent assessment events recorded.";verificationList.append(e);return;}
      verificationEvents.forEach((entry)=>{const a=document.createElement("article");a.className="review-event";const h=document.createElement("h5");h.textContent=entry.verification_event_id+" · "+entry.verifier_assessment;const m=document.createElement("p");m.textContent=entry.review_event_id+" · "+entry.reproduction_event_id+" · verifier "+entry.verifier_identifier;const r=document.createElement("p");r.textContent=entry.rationale;const b=document.createElement("p");b.textContent="Identity assurance: "+entry.identity_assurance+" · C5PO execution: "+entry.c5po_execution;a.append(h,m,r,b);verificationList.append(a);});
    };
    reproductionForm.addEventListener("submit",(event)=>{
      event.preventDefault();const resourceId=reproductionResource.value,reviewId=reproductionReview.value,review=reviewEvents.find((x)=>x.review_event_id===reviewId);
      if(!resourceId||!review||review.resource_id!==resourceId){reproductionStatus.textContent="Select a source and review event for that same source.";return;}
      const required=["experimenter-id","protocol-version","run-environment","run-command","input-hashes","output-hashes","expected-result","observed-result","run-artifacts","run-limitations"];
      if(required.some((id)=>!get(id))){reproductionStatus.textContent="Complete all required run, hash, result, artifact and limitation fields.";return;}
      const run={reproduction_event_id:"DGO-REP-STUDIO-"+String(reproductionRuns.length+1).padStart(3,"0"),resource_id:resourceId,review_event_id:reviewId,experimenter_identifier:get("experimenter-id"),protocol_version:get("protocol-version"),execution_environment:get("run-environment"),executed_procedure:get("run-command"),input_hashes:splitLines(get("input-hashes")),output_hashes:splitLines(get("output-hashes")),expected_result_and_criterion:get("expected-result"),observed_result_and_comparison:get("observed-result"),reproduction_status:get("run-status"),raw_artifact_references:get("run-artifacts"),uncertainty_deviations_limitations:get("run-limitations"),recorded_at:new Date().toISOString(),execution_assurance:"MANUALLY_REPORTED_NOT_EXECUTED_OR_VERIFIED",event_scope:"LOCAL_PROTOTYPE_ONLY"};
      reproductionRuns.push(run);renderReproductions();refreshQualificationSources();reproductionStatus.textContent=run.reproduction_event_id+" recorded locally. No experiment was executed and no hash or artifact was verified.";reproductionForm.reset();refreshQualificationSources();
    });
    verificationForm.addEventListener("submit",(event)=>{
      event.preventDefault();const review=reviewEvents.find((x)=>x.review_event_id===verificationReview.value),run=reproductionRuns.find((x)=>x.reproduction_event_id===verificationRun.value),verifier=get("verifier-id").toLocaleLowerCase();
      if(!review||!run||review.resource_id!==run.resource_id||review.review_event_id!==run.review_event_id){verificationStatus.textContent="Choose a review and reproduction record for the same resource and review.";return;}
      if(!verifier||verifier===review.reviewer_identifier.toLocaleLowerCase()||verifier===run.experimenter_identifier.toLocaleLowerCase()){verificationStatus.textContent="Verifier identifier must differ from the self-attested reviewer and experimenter.";return;}
      if(!get("verification-method")||!get("verification-rationale")){verificationStatus.textContent="Complete the independent challenge method and rationale.";return;}
      const entry={verification_event_id:"DGO-VER-STUDIO-"+String(verificationEvents.length+1).padStart(3,"0"),resource_id:run.resource_id,review_event_id:review.review_event_id,reproduction_event_id:run.reproduction_event_id,verifier_identifier:get("verifier-id"),verifier_role:get("verifier-role"),identity_assurance:"SELF_ATTESTED_NOT_AUTHENTICATED",independence_check:"IDENTIFIER_DIFFERS_FROM_REVIEWER_AND_EXPERIMENTER_ONLY",verification_method:get("verification-method"),verifier_assessment:get("verification-outcome"),rationale:get("verification-rationale"),unresolved_issues:splitLines(get("verification-issues")),assessed_at:new Date().toISOString(),c5po_execution:"NOT_PERFORMED",scientific_certification:"NOT_CLAIMED",release_authority:"NOT_GRANTED",event_scope:"LOCAL_PROTOTYPE_VERIFIER_ASSESSMENT_ONLY"};
      verificationEvents.push(entry);renderVerifications();verificationStatus.textContent=entry.verification_event_id+" recorded. This is not authenticated independence, C5PO execution or scientific certification.";verificationForm.reset();refreshQualificationSources();
    });
    exportReproductions.addEventListener("click",()=>{reproductionOutput.focus();reproductionOutput.select();reproductionStatus.textContent="Run-event JSON prepared for manual copying; no data transmitted.";});
    exportVerifications.addEventListener("click",()=>{verificationOutput.focus();verificationOutput.select();verificationStatus.textContent="Verifier-event JSON prepared for manual copying; no data transmitted.";});
    refreshQualificationSources();renderReproductions();renderVerifications();
    refreshReproSources();
    renderRepro();
    renderVerification();
  }
})();
