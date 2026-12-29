const $ = (id) => document.getElementById(id);
const PROFILE_FIELDS = ["skills", "education", "experience", "projects", "resume-text"];
const CUSTOM_FIELDS = ["custom-title", "custom-posting"];
const CUSTOM_ROLE = { id: "custom", name: "Your own role", blurb: "Type any job title or paste a job posting", group: "other" };
const VERDICTS = {
  strong_hire: "Strong hire", hire: "Hire", lean_hire: "Lean hire",
  lean_no_hire: "Lean no hire", no_hire: "No hire", not_assessed: "Not assessed",
};
const STATUSES = { confirmed: "Confirmed", partly: "Partly shown", not_shown: "Not shown", not_tested: "Not tested" };
// Every role has the colour of its field and its own icon. The setup page lists roles in this order.
const ROLE_LOOKS = {
  ml_engineer: ["data", "brain"], data_scientist: ["data", "chart"], data_analyst: ["data", "database"],
  backend_developer: ["dev", "server"], frontend_developer: ["dev", "layout"], devops_engineer: ["dev", "cloud"],
  qa_game_tester: ["product", "gamepad"], product_manager: ["product", "clipboard"],
  sales_manager: ["customers", "handshake"], marketing_specialist: ["customers", "megaphone"], customer_support: ["customers", "headset"],
  accountant: ["office", "calculator"], hr_recruiter: ["office", "people"], office_administrator: ["office", "calendar"],
  custom: ["data", "pen"],
};
const TAGS = { follow_up: "Follow-up", harder: "Difficulty raised", redirect: "Not an answer" };

let options = null;
let session = null; // { id, setup, transcript, last, startedAt, elapsed, report, draft, unsaved }
let busy = false;
let customRole = null; // { key, role }: what Claude prepared for the job title and posting

// Storage can be blocked, so the app must work without it.
function load(store, key) {
  try { return JSON.parse(store.getItem(key)); } catch { return null; }
}
function save(store, key, value) {
  try { value === null ? store.removeItem(key) : store.setItem(key, JSON.stringify(value)); return true; } catch { return false; }
}
const DEFAULTS = {
  length: "standard", language: "en", style: "neutral", textSize: "normal",
  saveChats: true, showNotes: true, showTimer: true, enterSends: false, readAloud: false,
};
const settings = { ...DEFAULTS, ...load(localStorage, "settings") };

/* Saved interviews */
function savedInterviews() {
  const list = load(localStorage, "interviews");
  return Array.isArray(list) ? list.filter(isUsable) : [];
}
function isUsable(item) {
  return Boolean(item?.last && Array.isArray(item.transcript) && item.setup && roleOf(item.setup)?.name
    && byId(options.levels, item.setup.level) && byId(options.formats, item.setup.format));
}
function roleOf(setup) {
  if (setup.role !== CUSTOM_ROLE.id) return byId(options.roles, setup.role);
  return setup.custom && { name: setup.custom.title, group: setup.custom.group };
}
const formatOf = (setup) => byId(options.formats, setup.format)[roleOf(setup).group];

// Alex avoids what this person was already asked for the same role.
function recentQuestions(setup) {
  return savedInterviews().filter((item) => roleOf(item.setup).name === roleOf(setup).name)
    .flatMap((item) => item.transcript.filter((turn) => turn.speaker === "interviewer" && ["question", "harder"].includes(turn.kind)))
    .map((turn) => turn.text.slice(0, 500)).slice(0, 20);
}
const answerCount = (item) => item.transcript.filter((turn) => turn.speaker === "candidate").length;

function saveSession() {
  if (session && !session.report) session.elapsed = Date.now() - session.startedAt;
  save(sessionStorage, "interview", session);
  if (!session || !settings.saveChats || session.unsaved || !answerCount(session)) return;
  // A finished interview no longer needs the resume or the earlier questions.
  const copy = session.report ? { ...session, setup: { ...session.setup, profile: {}, recent_questions: [],
    custom: session.setup.custom && { ...session.setup.custom, posting: "" } } } : session;
  const others = savedInterviews().filter((item) => item.id !== session.id);
  const ok = save(localStorage, "interviews", [{ ...copy, savedAt: Date.now() }, ...others]);
  $("saved-status").textContent = ok ? "" : "The last interview could not be saved. Delete old ones to free space.";
}
const isSaved = () => savedInterviews().some((item) => item.id === session.id && item.transcript.length === session.transcript.length);

// Text always goes in as text nodes, never as HTML.
function el(tag, className, ...children) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.append(...children.filter((child) => child !== null && child !== ""));
  return node;
}

async function api(path, body) {
  const init = body instanceof FormData ? { method: "POST", body }
    : body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {};
  let res;
  try { res = await fetch(path, init); } catch { throw new Error("Could not reach the server. Check that it is running."); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Something went wrong (${res.status}).`);
  return data;
}

const byId = (list, id) => list.find((item) => item.id === id);

/* Theme */
const systemDark = matchMedia("(prefers-color-scheme: dark)");
let theme = "system";
try { theme = localStorage.getItem("theme") || "system"; } catch { /* not saved */ }

function showTheme() {
  document.documentElement.dataset.theme = theme === "system" ? (systemDark.matches ? "dark" : "light") : theme;
}
systemDark.onchange = showTheme;
$("themes").onchange = (event) => setTheme(event.target.value);
function setTheme(value) {
  theme = value;
  try { theme === "system" ? localStorage.removeItem("theme") : localStorage.setItem("theme", theme); } catch { /* not saved */ }
  showTheme();
}

/* Setup */
function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  svg.setAttribute("class", "icon");
  use.setAttribute("href", `#i-${name}`);
  svg.append(use);
  return svg;
}
function renderChoices(container, name, items, selected, withBlurb) {
  container.replaceChildren(...items.map((item) => {
    const input = el("input");
    Object.assign(input, { type: "radio", name, value: item.id, checked: item.id === selected });
    return el("label", "option", input, withBlurb ? el("span", "", el("b", "", item.name), item.blurb) : el("span", "", item.icon ? icon(item.icon) : null, item.name));
  }));
}
const chosen = (name) => document.querySelector(`input[name="${name}"]:checked`)?.value;

function renderRoles(selected) {
  const order = Object.keys(ROLE_LOOKS);
  const roles = [...options.roles].sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id));
  const groups = [["it", "IT jobs", "Technical interviews and coding tasks"], ["other", "Other fields", "Sales, office and people work"]].map(([group, title, note]) => {
    const grid = el("div", "roles");
    renderChoices(grid, "role", roles.filter((role) => role.group === group), selected, true);
    for (const label of grid.children) {
      const id = label.firstChild.value;
      const [field, name] = ROLE_LOOKS[id];
      label.dataset.field = field;
      label.classList.toggle("own", id === CUSTOM_ROLE.id);
      label.lastChild.append(icon(name));
    }
    return el("div", "role-group", el("h2", "", title, el("small", "", note)), grid);
  });
  $("roles").replaceChildren(...groups);
}

// The page takes the colour of the open interview, or of the role chosen on the setup page.
function showField() {
  const id = session ? session.setup.role : chosen("role");
  document.documentElement.dataset.field = ROLE_LOOKS[id]?.[0] || "data";
}

function renderWave() {
  const count = 44;
  $("hero-wave").replaceChildren(...Array.from({ length: count }, (_, i) => {
    const bar = el("i");
    const envelope = Math.sin((Math.PI * (i + 0.5)) / count);
    bar.style.height = `${100 * envelope * (0.45 + 0.55 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6 + 0.4)))}%`;
    bar.style.animationDelay = `${-(i * 0.37) % 2.4}s`;
    return bar;
  }));
}
$("hero-start").onclick = () => {
  if (chosen("role")) { $("setup").requestSubmit(); return; }
  $("role-field").scrollIntoView({ block: "start" });
  document.querySelector("input[name=role]")?.focus({ preventScroll: true });
};

// Level and format names depend on whether the role is an IT one.
function renderGroupChoices(group, level, format) {
  for (const [name, list, selected] of [["level", options.levels, level], ["format", options.formats, format]]) {
    const items = list.map((item) => ({ id: item.id, name: item[group].name }));
    renderChoices($(`${name}s`), name, items, selected);
    $(`set-${name}`).replaceChildren(...items.map((item) => new Option(item.name, item.id)));
    $(`set-${name}`).value = selected;
  }
  $("setup").dataset.group = group;
}

function showChoiceNotes() {
  const role = byId(options.roles, chosen("role"));
  $("setup-details").hidden = !role;
  $("role-hint").hidden = Boolean(role);
  $("start-bar").hidden = !role;
  $("hero-start").textContent = role ? "Start interview" : "Choose your role";
  if (role) $("start-icon").replaceChildren(icon(ROLE_LOOKS[role.id][1]));
  showField();
  for (const name of ["level", "format"]) $(`set-${name}`).disabled = !role;
  const group = role?.group || "it";
  // Redrawing would drop keyboard focus, so it happens only when the names change.
  if ($("setup").dataset.group !== group) renderGroupChoices(group, chosen("level"), chosen("format"));
  if (role) $("start-role").textContent = `${role.name}, ${byId(options.levels, chosen("level"))[group].name}`;
  $("level-note").textContent = byId(options.levels, chosen("level")).blurb;
  $("format-note").textContent = byId(options.formats, chosen("format"))[group].stages.join(", ");
  $("custom-fields").hidden = chosen("role") !== CUSTOM_ROLE.id;
}

function saveDraft() {
  const profile = Object.fromEntries(PROFILE_FIELDS.map((id) => [id, $(id).value]));
  save(localStorage, "setup", { role: chosen("role"), level: chosen("level"), format: chosen("format"), profile,
    custom: Object.fromEntries(CUSTOM_FIELDS.map((id) => [id, $(id).value])) });
}

function readSetup() {
  const skills = $("skills").value.split(/[,;\n]/).map((s) => s.trim().slice(0, 80)).filter(Boolean).slice(0, 30);
  return {
    role: chosen("role"), level: chosen("level"), format: chosen("format"),
    length: settings.length, language: settings.language, style: settings.style,
    seed: Math.floor(Math.random() * 2 ** 31), recent_questions: [],
    profile: {
      skills, education: $("education").value.trim(), experience: $("experience").value.trim(),
      projects: $("projects").value.trim(), resume_text: $("resume-text").value.trim(),
    },
  };
}

async function prepareCustomRole(level) {
  const request = { title: $("custom-title").value.trim(), posting: $("custom-posting").value.trim(), level };
  if (!request.title && !request.posting) {
    $("custom-title").focus();
    throw new Error("Enter a job title or paste a job posting.");
  }
  const key = JSON.stringify(request);
  if (customRole?.key !== key) customRole = { key, role: await api("/api/role", request) };
  return customRole.role;
}

async function uploadResume(file) {
  if (!file) return;
  $("resume-error").textContent = "";
  $("resume-status").textContent = `Reading ${file.name}...`;
  const body = new FormData();
  body.append("file", file);
  try {
    const { text, truncated } = await api("/api/resume", body);
    $("resume-text").value = text;
    $("resume-field").hidden = false;
    $("resume-status").textContent = `${file.name} is loaded.` + (truncated ? " It was long, so the end was cut." : "");
    saveDraft();
  } catch (error) {
    $("resume-status").textContent = "PDF, DOCX, TXT or MD, up to 5 MB.";
    $("resume-error").textContent = error.message;
  }
  $("resume-file").value = "";
}

$("resume-file").onchange = (event) => uploadResume(event.target.files[0]);
$("drop").ondragover = (event) => { event.preventDefault(); $("drop").classList.add("over"); };
$("drop").ondragleave = () => $("drop").classList.remove("over");
$("drop").ondrop = (event) => {
  event.preventDefault();
  $("drop").classList.remove("over");
  uploadResume(event.dataTransfer.files[0]);
};
$("clear-profile").onclick = () => {
  PROFILE_FIELDS.forEach((id) => { $(id).value = ""; });
  $("resume-field").hidden = true;
  $("resume-status").textContent = "Your details were cleared from this form.";
  saveDraft();
};
$("setup").oninput = (event) => {
  if (event.target.type === "file") return;
  const firstChoice = $("setup-details").hidden;
  showChoiceNotes();
  if (firstChoice) $("level-field").scrollIntoView({ block: "nearest" });
  saveDraft();
};
$("setup").onsubmit = async (event) => {
  event.preventDefault();
  if (busy) return;
  busy = true;
  $("start").disabled = true;
  $("start").textContent = "Alex is getting ready...";
  $("setup-error").textContent = "";
  try {
    const setup = readSetup();
    if (setup.role === CUSTOM_ROLE.id) setup.custom = await prepareCustomRole(setup.level);
    setup.recent_questions = recentQuestions(setup);
    const turn = await api("/api/interview/turn", { setup, transcript: [] });
    session = { id: `${Date.now()}-${Math.random()}`, setup, transcript: [], startedAt: Date.now(), report: null };
    addTurn(turn);
  } catch (error) { $("setup-error").textContent = error.message; }
  busy = false;
  if (session) { render(); $("answer").focus(); }
  $("start").disabled = false;
  $("start").textContent = "Start interview with Alex";
};

/* Interview */
function addTurn(turn) {
  session.transcript.push({ speaker: "interviewer", text: turn.message, kind: turn.kind });
  session.last = turn;
  saveSession();
  speak(turn.message);
}

function voiceFor(language) {
  return window.speechSynthesis?.getVoices().find((voice) => voice.lang.toLowerCase().startsWith(language));
}
function speak(text) {
  window.speechSynthesis?.cancel();
  const voice = settings.readAloud && voiceFor(session.setup.language || "en");
  if (!voice) return;
  // Chrome can cut off long speech, so it goes sentence by sentence.
  for (const sentence of text.match(/[^.!?]+[.!?]*/g) || []) {
    const speech = new SpeechSynthesisUtterance(sentence.trim());
    speech.voice = voice;
    speech.lang = voice.lang;
    speechSynthesis.speak(speech);
  }
}

function scoreBar({ name, score, comment }) {
  const fill = el("div", score !== null && score < 6 ? "fill low" : "fill");
  fill.style.width = `${(score ?? 0) * 10}%`;
  return el("div", "bar",
    el("div", "bar-head", el("span", "", name), el("span", "", score === null ? "Not scored" : score.toFixed(1))),
    el("div", "track", fill), comment ? el("div", "muted", comment) : null);
}

function messageList(transcript) {
  return transcript.map((turn) => {
    const you = turn.speaker === "candidate";
    return el("div", `message ${you ? "you" : ""}`, el("small", "", you ? "You" : "Alex"),
      el("div", "bubble", turn.text), TAGS[turn.kind] ? el("div", "tag", TAGS[turn.kind]) : null);
  });
}

function renderInterview() {
  const { setup, transcript, last } = session;
  $("stages").replaceChildren(...formatOf(setup).stages.map((name, i, all) => {
    const done = i < last.stage || (last.finished && last.stage === all.length - 1);
    const node = el("span", `stage ${done ? "done" : i === last.stage ? "now" : ""}`, (done ? "Done: " : "") + name);
    if (!done && i === last.stage) node.setAttribute("aria-current", "step");
    return node;
  }));
  $("messages").replaceChildren(...messageList(transcript));
  $("live-scores").replaceChildren(...last.competencies.map(scoreBar));
  $("live-notes").replaceChildren(...(last.notes.length ? last.notes : ["Nothing noted yet."]).map((note) => el("li", "", note)));
  $("send").hidden = last.finished;
  $("answer").closest("label").hidden = last.finished;
  $("finish").textContent = last.finished ? "See my report" : "End interview and get report";
  $("finish").disabled = busy || transcript.length < 2;
  $("send").disabled = busy;
}

function setBusy(value, label) {
  busy = value;
  $("thinking").hidden = !value;
  $("thinking").textContent = label || "Alex is thinking...";
  $("restart").disabled = value;
  if (value) { $("turn-error").textContent = ""; $("retry").hidden = true; }
}

function showTurnError(error, retry) {
  $("turn-error").textContent = error.message;
  $("retry").hidden = false;
  $("retry").onclick = retry;
}

async function sendAnswer() {
  const text = $("answer").value.trim();
  if (busy) return;
  if (!text) { $("turn-error").textContent = "Write an answer first."; $("answer").focus(); return; }
  setBusy(true);
  session.transcript.push({ speaker: "candidate", text, kind: "answer" });
  $("answer").value = "";
  renderInterview();
  try {
    const turn = await api("/api/interview/turn", { setup: session.setup, transcript: session.transcript });
    session.draft = "";
    addTurn(turn);
    setBusy(false);
  } catch (error) {
    // Give the answer back so nothing is lost.
    session.transcript.pop();
    $("answer").value = text;
    setBusy(false);
    showTurnError(error, sendAnswer);
  }
  renderInterview();
  if (!session.last.finished) $("answer").focus();
}

async function getReport() {
  if (busy) return;
  setBusy(true, "Alex is writing your report...");
  renderInterview();
  try {
    session.report = await api("/api/interview/report", { setup: session.setup, transcript: session.transcript });
    session.endedAt = Date.now();
    saveSession();
    setBusy(false);
    render();
    scrollTo(0, 0);
  } catch (error) {
    setBusy(false);
    renderInterview();
    showTurnError(error, getReport);
  }
}

$("compose").onsubmit = (event) => { event.preventDefault(); sendAnswer(); };
$("answer").onkeydown = (event) => {
  if (event.key !== "Enter" || event.isComposing) return;
  if (event.ctrlKey || event.metaKey || (settings.enterSends && !event.shiftKey)) { event.preventDefault(); sendAnswer(); }
};
$("finish").onclick = getReport;
$("toggle-notes").onclick = () => changeSetting("showNotes", !settings.showNotes);
setInterval(() => {
  if (!session || session.report) return;
  const seconds = Math.floor((Date.now() - session.startedAt) / 1000);
  $("timer").textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}, 1000);

/* Report */
function renderReport() {
  const { report, setup, transcript } = session;
  const answers = answerCount(session);
  const role = interviewTitle(setup);
  const stat = (label, value) => el("div", "stat", label, el("div", "big", value));
  const list = (tag, items) => el(tag, "", ...items.map((item) => el("li", "", item)));

  const cards = [el("section", "card", el("h2", "", "Scorecard"), ...report.scorecard.map(scoreBar))];
  cards.push(el("section", "card", el("h2", "", "Practice plan"), list("ol", report.practice_plan)));
  const moments = [];
  if (report.key_moments.length) {
    moments.push(el("section", "card", el("h2", "", "Key moments"), ...report.key_moments.map((moment) =>
      el("div", `moment ${moment.kind}`, el("b", "", moment.kind === "strong" ? "Strong: " : "Concern: "), moment.summary,
        moment.quote ? el("blockquote", "", `“${moment.quote}”`) : null,
        moment.better_answer ? el("div", "", el("strong", "", "Stronger answer: "), moment.better_answer) : null))));
  }
  if (report.claimed_skills.length) {
    const untested = report.claimed_skills.filter((item) => item.status === "not_tested").map((item) => item.skill);
    cards.push(el("section", "card", el("h2", "", "Skills from your profile"),
      ...report.claimed_skills.filter((item) => item.status !== "not_tested").map((item) =>
        el("div", "skill", el("b", "", item.skill), el("span", `status ${item.status}`, STATUSES[item.status]), el("span", "muted", item.evidence))),
      untested.length ? el("p", "muted untested", `Not covered this time: ${untested.join(", ")}.`) : null));
  }

  const chat = el("details", "card conversation", el("summary", "", "Full conversation"), el("div", "messages", ...messageList(transcript)));

  const again = el("button", "primary", "Start another interview");
  again.onclick = restart;
  $("report").replaceChildren(
    el("div", "card verdict",
      el("div", "", el("div", "muted", `Alex's verdict for ${role}`), el("h1", "", VERDICTS[report.verdict]), el("p", "", report.summary)),
      report.overall_score === null ? null : stat("Overall", `${report.overall_score}/10`), stat("Answers", String(answers))),
    el("div", "report-columns", el("div", "", ...cards), moments.length ? el("div", "", ...moments) : null), chat, again);
}

/* Settings */
function changeSetting(name, value) {
  settings[name] = value;
  save(localStorage, "settings", settings);
  applySettings();
}

function applySettings() {
  for (const input of document.querySelectorAll("[data-setting]")) input.checked = settings[input.dataset.setting];
  document.documentElement.dataset.size = settings.textSize;
  $("timer").hidden = !settings.showTimer;
  if (!settings.readAloud) window.speechSynthesis?.cancel();
  $("notes-body").hidden = !settings.showNotes;
  $("toggle-notes").textContent = settings.showNotes ? "Hide" : "Show";
  $("toggle-notes").setAttribute("aria-expanded", String(settings.showNotes));
  $("answer").placeholder = `Answer as you would in a real interview. ${settings.enterSends ? "Enter" : "Ctrl+Enter"} sends.`;
  if (options) showInterviewSettings();
}

function showInterviewSettings() {
  const length = byId(options.lengths, settings.length);
  const language = byId(options.languages, settings.language).name;
  const style = byId(options.styles, settings.style);
  $("length-note").textContent = `${length.answers} answers`;
  $("style-note").textContent = style.blurb;
  $("setup-summary").textContent = `${length.answers} answers, in ${language}, ${style.name.toLowerCase()} interviewer.`;
  $("voice-note").textContent = voiceFor(settings.language)
    ? "Uses a voice from your browser, which may be an online service."
    : `Your browser has no ${language} voice, so nothing will be read.`;
}
if (window.speechSynthesis) speechSynthesis.onvoiceschanged = () => { if (options) showInterviewSettings(); };

function renderSettings() {
  renderChoices($("themes"), "theme", [
    { id: "system", name: "System", icon: "system" }, { id: "light", name: "Light", icon: "light" }, { id: "dark", name: "Dark", icon: "dark" },
  ], theme);
  renderChoices($("sizes"), "textSize", [{ id: "normal", name: "Normal" }, { id: "large", name: "Large" }], settings.textSize);
  renderChoices($("lengths"), "length", options.lengths, settings.length);
  renderChoices($("styles"), "style", options.styles, settings.style);
  $("set-language").value = settings.language;
  applySettings();
}

function showTab(name) {
  for (const button of $("tabs").children) {
    const active = button.dataset.tab === name;
    active ? button.setAttribute("aria-current", "true") : button.removeAttribute("aria-current");
    $(`tab-${button.dataset.tab}`).hidden = !active;
  }
}

const levelOf = (setup) => byId(options.levels, setup.level)[roleOf(setup).group].name;
const interviewTitle = (setup) => roleOf(setup).group === "it" ? `${levelOf(setup)} ${roleOf(setup).name}` : `${roleOf(setup).name}, ${levelOf(setup)}`;

function interviewResult({ report }) {
  if (!report) return "In progress";
  return VERDICTS[report.verdict] + (report.overall_score === null ? "" : `, ${report.overall_score}/10`);
}

function renderSaved() {
  const list = savedInterviews();
  $("delete-all").hidden = !list.length;
  $("saved-list").replaceChildren(...(list.length ? list.map((item) => {
    const title = interviewTitle(item.setup);
    const when = new Date(item.savedAt).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    const count = answerCount(item);
    const button = (label, action) => {
      const node = el("button", "link", label);
      node.type = "button";
      node.setAttribute("aria-label", `${label}: ${title}, ${when}`);
      node.onclick = () => action(item);
      return node;
    };
    return el("div", "saved",
      el("div", "saved-info", el("b", "", title), el("div", "muted", `${when}, ${formatOf(item.setup).name}, ${count} ${count === 1 ? "answer" : "answers"}`),
        el("div", "status", interviewResult(item))),
      el("div", "saved-actions", button(item.report ? "Open" : "Continue", openSaved), button("Download", downloadSaved), button("Delete", deleteSaved)));
  }) : [el("p", "muted", "Nothing saved yet. An interview appears here after your first answer.")]));
}

function openSaved(item) {
  if (item.id !== session?.id) {
    if (!leaveInterview()) return;
    const { savedAt, ...rest } = item;
    session = { ...rest, startedAt: Date.now() - (item.elapsed || 0) };
    save(sessionStorage, "interview", session);
    $("answer").value = session.draft || "";
    render();
    scrollTo(0, 0);
  }
  $("settings").close();
  location.hash = ""; // saved interviews can be opened from the coding page too
}

function downloadSaved(item) {
  const { report, transcript, setup } = item;
  const lines = [`${interviewTitle(setup)} interview`, `${new Date(item.savedAt).toLocaleString("en-GB")}, ${interviewResult(item)}`, ""];
  for (const turn of transcript) lines.push(`${turn.speaker === "candidate" ? "You" : "Alex"}: ${turn.text}`, "");
  if (report) {
    lines.push("REPORT", report.summary, "");
    for (const { name, score, comment } of report.scorecard) lines.push(`${name}: ${score === null ? "not scored" : `${score}/10`}. ${comment}`);
    lines.push("", "Practice plan", ...report.practice_plan.map((step, i) => `${i + 1}. ${step}`));
  }
  const link = el("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\r\n")], { type: "text/plain;charset=utf-8" }));
  link.download = `interview-${setup.role}-${new Date(item.savedAt).toISOString().slice(0, 10)}.txt`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function removeSaved(question, keep) {
  if (!confirm(question)) return;
  const kept = savedInterviews().filter(keep);
  save(localStorage, "interviews", kept.length ? kept : null);
  // The open interview stays on screen, but a deleted one must not come back.
  if (session && !kept.some((item) => item.id === session.id)) {
    session.unsaved = true;
    save(sessionStorage, "interview", session);
  }
  $("saved-status").textContent = "";
  renderSaved();
}
const deleteSaved = ({ id }) => removeSaved("Delete this interview? This cannot be undone.", (item) => item.id !== id);
$("delete-all").onclick = () => removeSaved("Delete all saved interviews? This cannot be undone.", () => false);

function openSettings() {
  for (const name of ["role", "level", "format"]) $(`set-${name}`).value = chosen(name) || "";
  renderSaved();
  $("settings").showModal();
}
$("open-settings").onclick = openSettings;
$("change-settings").onclick = () => { showTab("interview"); openSettings(); };
$("tabs").onclick = (event) => { if (event.target.dataset.tab) showTab(event.target.dataset.tab); };
$("close-settings").onclick = () => $("settings").close();
$("settings").onclick = (event) => { if (event.target === $("settings")) $("settings").close(); };
for (const input of document.querySelectorAll("[data-setting]")) {
  input.onchange = () => {
    changeSetting(input.dataset.setting, input.checked);
    if (input.dataset.setting !== "saveChats") return;
    if (settings.saveChats && !busy) saveSession();
    renderSaved();
  };
}
$("lengths").onchange = (event) => changeSetting("length", event.target.value);
$("styles").onchange = (event) => changeSetting("style", event.target.value);
$("sizes").onchange = (event) => changeSetting("textSize", event.target.value);
$("set-language").onchange = (event) => changeSetting("language", event.target.value);
$("reset-settings").onclick = () => {
  Object.assign(settings, DEFAULTS);
  save(localStorage, "settings", null);
  setTheme("system");
  renderSettings();
};
for (const name of ["role", "level", "format"]) {
  $(`set-${name}`).onchange = (event) => {
    document.querySelector(`input[name="${name}"][value="${event.target.value}"]`).checked = true;
    showChoiceNotes();
    saveDraft();
  };
}

/* App */
function leaveInterview() {
  if (busy) { $("saved-status").textContent = "Wait for Alex to reply first."; return false; }
  if (session && !session.report) {
    session.draft = $("answer").value;
    saveSession();
    if (!isSaved() && !confirm("Leave this interview? It is not saved, so your answers will be lost.")) return false;
  }
  window.speechSynthesis?.cancel();
  $("turn-error").textContent = "";
  $("retry").hidden = true;
  $("answer").value = "";
  return true;
}
function restart() {
  if (!leaveInterview()) return;
  session = null;
  saveSession();
  render();
  scrollTo(0, 0);
}
$("restart").onclick = restart;

function render() {
  const screen = !session ? "setup" : session.report ? "report" : "interview";
  for (const id of ["setup", "interview", "report"]) $(id).hidden = id !== screen;
  $("restart").hidden = screen === "setup";
  $("subtitle").textContent = session
    ? `${roleOf(session.setup).name}, ${levelOf(session.setup)}, with Alex`
    : "Practice with Alex, your AI interviewer";
  showField();
  if (screen === "interview") renderInterview();
  if (screen === "report") renderReport();
}

async function init() {
  showTheme();
  renderWave();
  showTab("interview");
  $("start").disabled = true;
  const [loaded, health] = await Promise.all([api("/api/options"), api("/api/health")]);
  options = loaded;
  if (health.mode !== "demo") options.roles.push(CUSTOM_ROLE);
  if (health.mode === "demo") options.languages = options.languages.filter((item) => item.id === "en");
  const draft = load(localStorage, "setup") || {};
  const pick = (list, id, fallback) => (byId(list, id) ? id : fallback);
  renderRoles(pick(options.roles, draft.role, null));
  renderGroupChoices(byId(options.roles, chosen("role"))?.group || "it", pick(options.levels, draft.level, "junior"), pick(options.formats, draft.format, "mixed"));
  for (const id of PROFILE_FIELDS) $(id).value = draft.profile?.[id] || "";
  for (const id of CUSTOM_FIELDS) $(id).value = draft.custom?.[id] || "";
  $("resume-field").hidden = !$("resume-text").value;
  showChoiceNotes();
  for (const [name, list] of [["role", options.roles], ["language", options.languages]]) {
    $(`set-${name}`).replaceChildren(...list.map((item) => new Option(item.name, item.id)));
  }
  const placeholder = new Option("Choose a role", "");
  placeholder.disabled = true;
  $("set-role").prepend(placeholder);
  // Stored values may come from another version of the app.
  for (const [name, list] of [["length", options.lengths], ["language", options.languages], ["style", options.styles]]) {
    if (!byId(list, settings[name])) settings[name] = DEFAULTS[name];
  }
  renderSettings();
  $("ai-mode").textContent = health.mode === "demo" ? "AI mode: demo, without an API key." : "AI mode: Claude.";
  if (health.mode === "demo") {
    $("demo-banner").hidden = false;
    $("language-note").hidden = false;
    $("privacy").textContent = "Saved only in this browser. In demo mode nothing is sent to Claude. Emails, links and phone numbers are removed from uploaded files.";
  }
  const stored = load(sessionStorage, "interview");
  if (isUsable(stored)) {
    session = { ...stored, id: stored.id || `${stored.startedAt}` };
    $("answer").value = session.draft || "";
  }
  $("open-settings").disabled = false;
  $("start").disabled = false;
  render();
}
init().catch((error) => { $("setup-error").textContent = error.message; });
