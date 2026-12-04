const form = document.querySelector("#profile");
const score = document.querySelector("#score");
const status = document.querySelector("#status");
const detail = document.querySelector("#detail");
const error = document.querySelector("#error");
const controls = [...form.querySelectorAll("button")];

async function predictOnServer(profile) {
  const response = await fetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Prediction failed. Try again.");
  return result;
}

function clearResult() {
  score.hidden = true;
  error.hidden = true;
  status.textContent = "Awaiting a profile";
  detail.textContent = "Complete the form or load a sample to run your first prediction.";
}

document.querySelector("#sample").addEventListener("click", () => {
  const sample = {
    Age: 40, Sex: "M", ChestPainType: "ATA", RestingBP: 140,
    Cholesterol: 289, FastingBS: 0, RestingECG: "Normal", MaxHR: 172,
    ExerciseAngina: "N", Oldpeak: 0, ST_Slope: "Up",
  };
  for (const [key, value] of Object.entries(sample)) {
    form.elements.namedItem(key).value = value;
  }
  clearResult();
});

form.addEventListener("reset", clearResult);
form.addEventListener("input", clearResult);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const profile = Object.fromEntries(new FormData(form));
  clearResult();
  status.textContent = "Calculating prediction";
  detail.textContent = "";
  const inputs = [...form.querySelectorAll("input, select"), ...controls];
  inputs.forEach((input) => { input.disabled = true; });
  try {
    const result = typeof predictInBrowser === "function" ? predictInBrowser(profile) : await predictOnServer(profile);
    score.textContent = new Intl.NumberFormat(undefined, {
      style: "percent", maximumFractionDigits: 1,
    }).format(result.score);
    score.hidden = false;
    status.textContent = "Estimated chance of heart disease";
    detail.textContent = result.label === 1
      ? "The model predicts heart disease is likely for this profile."
      : "The model predicts heart disease is unlikely for this profile.";
    if (window.matchMedia("(max-width: 760px)").matches) {
      document.querySelector(".result-card").scrollIntoView({ block: "nearest" });
    }
  } catch (failure) {
    clearResult();
    error.textContent = failure instanceof TypeError ? "Could not reach the model. Check that the app is running and try again." : failure.message;
    error.hidden = false;
  } finally {
    inputs.forEach((input) => { input.disabled = false; });
  }
});

const trace = document.querySelector("#trace");
const pen = trace.getContext("2d");
pen.strokeStyle = "#2d495a";
for (let x = 0; x < trace.width; x += 24) {
  pen.beginPath();
  pen.moveTo(x + 0.5, 0);
  pen.lineTo(x + 0.5, trace.height);
  pen.stroke();
}
for (let y = 0; y < trace.height; y += 24) {
  pen.beginPath();
  pen.moveTo(0, y + 0.5);
  pen.lineTo(trace.width, y + 0.5);
  pen.stroke();
}
pen.strokeStyle = "#ffc0ad";
pen.lineWidth = 3;
pen.lineJoin = "round";
pen.beginPath();
pen.moveTo(0, 106);
const pulse = [[0, 0], [16, 0], [25, -12], [36, -14], [48, 0], [61, 0],
  [69, 12], [80, -67], [94, 33], [105, 0], [125, 0], [144, -19], [158, -20],
  [180, 0], [220, 0]];
for (const offset of [50, 365]) {
  for (const [x, y] of pulse) pen.lineTo(x + offset, y + 106);
}
pen.lineTo(trace.width, 106);
pen.stroke();
