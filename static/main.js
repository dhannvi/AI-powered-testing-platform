const $ = id => document.getElementById(id);
let parsed = {};
$("parse").onclick = async () => {
  const prompt = $("prompt").value.trim();
  if (!prompt) return $("status").textContent = "Enter a request first.";
  $("status").textContent = "Parsing…";
  try {
    const r = await fetch("/api/parse", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prompt})});
    parsed = await r.json();
    for (const k of ["registration_number","business_partner_number","vehicle_type","coverage","place_of_use"]) $(k).value = parsed[k] || "";
    $("extensions").value = (parsed.extensions || []).join(", ");
    $("status").textContent = "Fields extracted. Review and edit before running.";
  } catch(e) {$("status").textContent = "Could not parse request: " + e.message;}
};
$("issue").onclick = async () => {
  const details = {
    registration_number: $("registration_number").value.trim(),
    business_partner_number: $("business_partner_number").value.trim(),
    vehicle_type: $("vehicle_type").value,
    coverage: $("coverage").value,
    place_of_use: $("place_of_use").value,
    extensions: $("extensions").value.split(",").map(x=>x.trim()).filter(Boolean)
  };
  $("result").textContent = "Running Playwright…";
  try {
    const r = await fetch("/api/issue", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({prompt: $("prompt").value.trim(), details})});
    const responseText = await r.text();

let data;

try {
  data = JSON.parse(responseText);
} catch {
  throw new Error("Backend response: " + responseText);
}

if (!r.ok) {
  console.log("HTTP STATUS:", r.status);
  console.log("BACKEND RESPONSE:", data);
  console.log("VALIDATION DETAILS:", data.detail);

  const errorMessage = Array.isArray(data.detail)
    ? data.detail.map(err => {
        return `${JSON.stringify(err.loc)}: ${err.msg}`;
      }).join("\n")
    : typeof data.detail === "object"
      ? JSON.stringify(data.detail, null, 2)
      : data.detail || "Automation request failed";

  throw new Error(errorMessage);
}

$("result").textContent = JSON.stringify(data, null, 2);
await loadDashboard();
  } catch(e) {$("result").textContent = "Automation failed: " + e.message;}
};


let allExecutions = [];
// ===================================
// Execution Dashboard
// ===================================

const escapeHTML = (value) => {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[char]);
};

async function loadDashboard() {
  const refreshButton = $("refresh-dashboard");
  refreshButton.disabled = true;

  try {
    const [summaryResponse, historyResponse] = await Promise.all([
      fetch("/api/dashboard/summary"),
      fetch("/api/executions")
    ]);

    if (!summaryResponse.ok || !historyResponse.ok) {
      throw new Error("Could not load dashboard data.");
    }

    const summary = await summaryResponse.json();
    const executions = await historyResponse.json();

    $("total-count").textContent = summary.total;
    $("success-count").textContent = summary.successful;
    $("failed-count").textContent = summary.failed;
    $("running-count").textContent = summary.running;

    allExecutions = executions;
    applyExecutionFilters();

  } catch (error) {
    $("execution-list").innerHTML =
      `<tr><td colspan="6">${escapeHTML(error.message)}</td></tr>`;
  } finally {
    refreshButton.disabled = false;
  }
}

function renderExecutions(executions) {
  const tableBody = $("execution-list");

  if (!executions.length) {
    tableBody.innerHTML =
      '<tr><td colspan="6">No executions recorded yet.</td></tr>';
    return;
  }

  tableBody.innerHTML = executions.map(item => {
    let details = {};

    try {
      details = JSON.parse(item.details_json || "{}");
    } catch {
      details = {};
    }

    const date = item.created_at
      ? new Date(item.created_at).toLocaleString()
      : "Unknown";

    const statusClass = `status-${item.status}`;

    return `
      <tr>
        <td>${escapeHTML(details.registration_number || "-")}</td>
        <td>${escapeHTML(details.coverage || "-")}</td>
        <td>${escapeHTML(item.policy_number || "-")}</td>
        <td>
          <span class="status-label ${escapeHTML(statusClass)}">
            ${escapeHTML(item.status)}
          </span>
        </td>
        <td>${escapeHTML(date)}</td>
        <td>
          <button class="view-details"
            data-execution-id="${escapeHTML(item.id)}">
            View
          </button>
        </td>
      </tr>
    `;
  }).join("");
}

function applyExecutionFilters() {
  const searchTerm = $("execution-search").value
    .trim()
    .toLowerCase();

  const selectedStatus = $("status-filter").value;

  const filteredExecutions = allExecutions.filter(item => {
    let details = {};

    try {
      details = JSON.parse(item.details_json || "{}");
    } catch {
      details = {};
    }

    const registration = String(details.registration_number || "");
    const policyNumber = String(item.policy_number || "");

    const matchesSearch =
      registration.toLowerCase().includes(searchTerm) ||
      policyNumber.toLowerCase().includes(searchTerm);

    const matchesStatus =
      selectedStatus === "all" ||
      item.status === selectedStatus;

    return matchesSearch && matchesStatus;
  });

  renderExecutions(filteredExecutions);
}

async function loadExecutionDetails(executionId) {
  const output = $("execution-detail");
  output.textContent = "Loading execution details...";

  try {
    const response = await fetch(
      `/api/executions/${encodeURIComponent(executionId)}`
    );

    if (!response.ok) {
      throw new Error("Could not load execution details.");
    }

    const data = await response.json();

    if (data.details_json) {
      try {
        data.details_json = JSON.parse(data.details_json);
      } catch {
        // Keep original value if parsing fails.
      }
    }

    output.textContent = JSON.stringify(data, null, 2);

  } catch (error) {
    output.textContent = error.message;
  }
}

$("execution-list").addEventListener("click", event => {
  const button = event.target.closest("[data-execution-id]");

  if (button) {
    loadExecutionDetails(button.dataset.executionId);
  }
});

$("refresh-dashboard").addEventListener("click", loadDashboard);

// Load dashboard when the page opens.
loadDashboard();
$("execution-search").addEventListener(
  "input",
  applyExecutionFilters
);

$("status-filter").addEventListener(
  "change",
  applyExecutionFilters
);
