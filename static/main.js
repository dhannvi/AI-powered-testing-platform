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
    const r = await fetch("/api/issue", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({details})});
    const responseText = await r.text();

let data;

try {
  data = JSON.parse(responseText);
} catch {
  throw new Error("Backend response: " + responseText);
}

if (!r.ok) {
  throw new Error(data.detail || "Automation request failed");
}

$("result").textContent = JSON.stringify(data, null, 2);
  } catch(e) {$("result").textContent = "Automation failed: " + e.message;}
};
