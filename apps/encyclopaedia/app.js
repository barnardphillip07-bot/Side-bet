import { buildEncyclopaediaSearchParams, nextSearchOffset, searchHasMore } from "./search-contract.js";
import { getSupabase } from "../commonground/supabase-client.js";

const PAGE_SIZE = 20;
const form = document.getElementById("search-form");
const queryInput = document.getElementById("query");
const searchButton = document.getElementById("search-button");
const moreButton = document.getElementById("more-button");
const status = document.getElementById("status");
const results = document.getElementById("results");

let supabase = null;
let currentQuery = "";
let offset = 0;
let busy = false;
let exhausted = false;

function setStatus(message) {
  status.textContent = message;
}
function make(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}
function humanLabel(value) {
  return String(value ?? "").replaceAll("_", " ").replace(/\b\w/g, x => x.toUpperCase());
}
function showRecord(record) {
  const article = make("article", "result");
  const heading = make("h2", "", record.title);
  const meta = make("div", "meta");
  meta.append(
    make("span", "tag", humanLabel(record.classification)),
    make("span", "tag", humanLabel(record.origin)),
    make("span", "tag", "TAAP projection v" + record.version_num),
    make("span", "tag", "Snowflake v" + record.snowflake_object_version),
    make("span", "", new Date(record.created_at).toLocaleDateString())
  );
  const body = make("p", "body", record.body);
  const id = make("p", "hash", "TAAP projection: " + record.item_id);
  const snowflake = make("p", "hash", "Canonical Snowflake object: " + record.snowflake_object_id + " @ version " + record.snowflake_object_version);
  const digest = make("p", "hash", "Content SHA-256: " + record.content_sha256);
  article.append(heading, meta, body, id, snowflake, digest);
  return article;
}
async function search({ reset = false } = {}) {
  if (busy || exhausted && !reset) return;
  if (reset) {
    currentQuery = queryInput.value.trim();
    offset = 0;
    exhausted = false;
    results.replaceChildren();
  }
  busy = true;
  searchButton.disabled = true;
  moreButton.disabled = true;
  try {
    supabase ??= await getSupabase();
    const { data, error } = await supabase.rpc(
      "cg_encyclopaedia_search_snowflake",
      buildEncyclopaediaSearchParams(currentQuery, PAGE_SIZE, offset)
    );
    if (error) throw error;
    const rows = data ?? [];
    for (const row of rows) results.append(showRecord(row));
    offset = nextSearchOffset(offset, rows);
    exhausted = !searchHasMore(rows, PAGE_SIZE);
    setStatus(rows.length
      ? "Showing " + offset + " published result" + (offset === 1 ? "" : "s") + "."
      : offset === 0
        ? "No published entries match this search yet."
        : "You have reached the end of these results.");
    moreButton.classList.toggle("hidden", exhausted || offset === 0);
  } catch (error) {
    setStatus("Search unavailable: " + (error?.message ?? "database request failed"));
    moreButton.classList.add("hidden");
  } finally {
    busy = false;
    searchButton.disabled = false;
    moreButton.disabled = false;
  }
}
form.addEventListener("submit", event => {
  event.preventDefault();
  void search({ reset: true });
});
moreButton.addEventListener("click", () => void search());
void search({ reset: true });
