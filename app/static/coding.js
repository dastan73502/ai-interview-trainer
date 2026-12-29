/* Coding practice. Uses the helpers from app.js. */
const TIME_LIMIT = 5000;
const LOAD_LIMIT = 90000;
const DIFFICULTIES = ["All", "Easy", "Medium", "Hard"];

let problems = null;
let problem = null; // the open one
let running = false;
let coaching = false;
let lastReply = Promise.resolve(); // settles when Alex has finished the current reply
let worker = null; // a Promise of a ready worker
const work = load(localStorage, "coding") || {}; // id -> { code, solved, messages, results }

const workFor = (id) => (work[id] ||= { code: problems.find((item) => item.id === id).starter, solved: false, messages: [], results: null });
const isStarted = ({ id, starter }) => Boolean(work[id] && (work[id].code !== starter || work[id].messages.length));
const saveWork = () => save(localStorage, "coding", work);

const loadProblems = async () => { problems ||= await api("/api/coding/problems"); };

/* Navigation */
async function route() {
  const [section, id] = location.hash.slice(1).split("/");
  const coding = section === "coding";
  $("view-interview").hidden = coding;
  $("view-coding").hidden = !coding;
  document.body.classList.toggle("coding", coding);
  for (const [link, active] of [["nav-interview", !coding], ["nav-coding", coding]]) {
    active ? $(link).setAttribute("aria-current", "page") : $(link).removeAttribute("aria-current");
  }
  if (!coding) return;
  window.speechSynthesis?.cancel();
  try {
    await loadProblems();
  } catch (error) { $("problems-error").textContent = error.message; return; }
  problem = problems.find((item) => item.id === id) || null;
  $("problem-list").hidden = Boolean(problem);
  $("workspace").hidden = !problem;
  problem ? renderWorkspace() : renderList();
  scrollTo(0, 0);
}
addEventListener("hashchange", route);

/* List */
function renderList() {
  const selected = document.querySelector("input[name=difficulty]:checked")?.value || "All";
  if (!$("difficulties").children.length) renderChoices($("difficulties"), "difficulty", DIFFICULTIES.map((name) => ({ id: name, name })), selected);
  $("problems").replaceChildren(...problems.filter((item) => selected === "All" || item.difficulty === selected).map((item) => {
    const state = work[item.id]?.solved ? "Solved" : isStarted(item) ? "Started" : "";
    const link = el("a", "problem", el("b", "", item.title), el("span", "muted", item.topic),
      el("span", `difficulty ${item.difficulty.toLowerCase()}`, item.difficulty), el("span", `state ${state.toLowerCase()}`, state));
    link.href = `#coding/${item.id}`;
    return el("li", "", link);
  }));
}
$("difficulties").onchange = renderList;

/* Problem */
// Examples are shown the way Python writes them.
function show(value) {
  if (Array.isArray(value)) return `[${value.map(show).join(", ")}]`;
  if (typeof value === "boolean") return value ? "True" : "False";
  return JSON.stringify(value);
}

const exampleNodes = (target) => target.tests.slice(0, target.examples).map(({ args, expected }) =>
  el("pre", "example", `${target.function}(${args.map(show).join(", ")})\n→ ${show(expected)}`));

function renderWorkspace() {
  $("statement").replaceChildren(
    el("h1", "", problem.title),
    el("p", "muted", `${problem.difficulty}, ${problem.topic}`),
    ...problem.statement.split("\n\n").map((text) => el("p", "", text)),
    el("h2", "", "Examples"), ...exampleNodes(problem));
  $("code").value = workFor(problem.id).code;
  $("coach-error").textContent = "";
  $("coach-text").value = "";
  $("run-status").textContent = "";
  renderResults();
  renderCoach();
}

function renderResults() {
  $("results").replaceChildren(...resultNodes(workFor(problem.id).results));
}

function resultNodes(results) {
  if (!results) return [];
  const comment = results.comment || (results.waiting ? "Alex is looking at the result..." : "");
  const note = comment ? [el("div", "run-comment", el("b", "", "Alex"), el("p", results.comment ? "" : "muted", comment))] : [];
  if (results.error) return [el("pre", "result failed", results.error), ...note];
  const passed = results.tests.filter((test) => test.passed).length;
  const all = passed === results.tests.length;
  return [
    el("p", all ? "summary passed" : "summary failed", all ? `All ${passed} tests passed. Solved!` : `${passed} of ${results.tests.length} tests passed`),
    ...note,
    ...results.tests.map((test, i) => {
      const lines = [test.call, `expected: ${test.expected}`, `got:      ${test.got}`];
      if (test.printed) lines.push(`printed:\n${test.printed}`);
      const node = el("details", `result ${test.passed ? "passed" : "failed"}`, el("summary", "", `${test.passed ? "Passed" : "Failed"}: test ${i + 1}`), el("pre", "", lines.join("\n")));
      node.open = !test.passed && i === results.tests.findIndex((other) => !other.passed);
      return node;
    })];
}

/* Running */
function stopWorker() {
  worker?.then((ready) => ready.terminate(), () => {});
  worker = null;
}

function startWorker() {
  worker ||= new Promise((resolve, reject) => {
    const created = new Worker("/static/runner.js", { type: "module" });
    const fail = () => {
      clearTimeout(timer);
      created.terminate();
      worker = null;
      reject(new Error("Python could not be loaded. Check your internet connection and try again."));
    };
    const timer = setTimeout(fail, LOAD_LIMIT);
    created.onerror = fail;
    created.onmessage = ({ data }) => {
      if (data.type !== "ready") return fail();
      clearTimeout(timer);
      resolve(created);
    };
  });
  return worker;
}

function execute(ready, task) {
  return new Promise((resolve) => {
    let current = -1;
    const stop = (output) => { clearTimeout(timer); resolve(output); };
    const timer = setTimeout(() => {
      stopWorker();
      const where = current < 0 ? "Your code" : `Test ${current + 1}`;
      stop({ error: `${where} ran for more than ${TIME_LIMIT / 1000} seconds and was stopped. Look for a loop that never ends or a slow approach.` });
    }, TIME_LIMIT);
    ready.onerror = () => { stopWorker(); stop({ error: "Python stopped unexpectedly. Run the tests again." }); };
    ready.onmessage = ({ data }) => {
      if (data.type === "test") current = data.index;
      if (data.type === "done") stop(data.output);
    };
    ready.postMessage(task);
  });
}

// Runs a solution and returns { tests } or { error }. Throws if Python cannot be loaded.
async function runCode(target, code, showStatus) {
  showStatus("Loading Python. The first time takes a few seconds...");
  const ready = await startWorker();
  showStatus("Running...");
  const output = await execute(ready, { code, function: target.function, tests: target.tests });
  return output.error ? { error: output.error } : { tests: output.results };
}
const isSolved = (results) => Boolean(results?.tests?.every((test) => test.passed));

async function runTests() {
  if (running) return;
  running = true;
  $("run").disabled = true;
  const target = problem;
  const code = $("code").value;
  let failure = "";
  let finished = null;
  try {
    const results = await runCode(target, code, (text) => { $("run-status").textContent = text; });
    const item = workFor(target.id);
    // The code may have been edited while the tests were running.
    if (item.code === code) {
      const before = item.results;
      item.results = finished = results;
      // The same code with the same outcome does not need a second comment.
      if (before?.comment && JSON.stringify(resultsForCoach(before, target)) === JSON.stringify(resultsForCoach(results, target))) finished.comment = before.comment;
      if (isSolved(results)) item.solved = true;
      saveWork();
    } else failure = "You changed the code during the run. Run the tests again.";
  } catch (error) { failure = error.message; }
  running = false;
  $("run").disabled = false;
  $("run-status").textContent = failure;
  if (problem !== target) return;
  renderResults();
  if (finished && !finished.comment) commentOnRun(target, finished);
}
$("run").onclick = runTests;

/* Editor */
function setCode(code) {
  const item = workFor(problem.id);
  if (item.code === code) return;
  item.code = code;
  item.results = null; // they belong to the old version
  saveWork();
  renderResults();
}
// Tab, Enter and Ctrl+Enter work as in a code editor.
function wireEditor(area, onCode, onRun) {
  let tabLeaves = false;
  area.oninput = () => onCode(area.value);
  area.onblur = () => { tabLeaves = false; };
  area.onkeydown = (event) => {
    const insert = (text) => {
      event.preventDefault();
      area.setRangeText(text, area.selectionStart, area.selectionEnd, "end");
      onCode(area.value);
    };
    if (event.key === "Escape") { tabLeaves = true; return; }
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) { event.preventDefault(); onRun(); return; }
    if (event.key === "Tab" && !tabLeaves && !event.shiftKey) insert("    ");
    if (event.key === "Enter" && !event.isComposing) {
      const line = area.value.slice(0, area.selectionStart).split("\n").pop();
      insert("\n" + line.match(/^ */)[0] + (line.trimEnd().endsWith(":") ? "    " : ""));
    }
    if (!["Shift", "Tab"].includes(event.key)) tabLeaves = false;
  };
}
wireEditor($("code"), setCode, runTests);
$("reset-code").onclick = () => {
  if (!confirm("Start over? Your code and the conversation for this problem will be deleted.")) return;
  const { solved } = workFor(problem.id);
  delete work[problem.id];
  workFor(problem.id).solved = solved;
  saveWork();
  renderWorkspace();
};

/* Alex */
function renderCoach() {
  const { messages } = workFor(problem.id);
  const intro = { speaker: "interviewer", text: "Read the problem first. How would you solve it, before you write any code?" };
  $("coach-messages").replaceChildren(...messageList([intro, ...messages]), ...(coaching ? [el("p", "muted", "Alex is thinking...")] : []));
  for (const id of ["coach-send", "coach-hint", "reset-code"]) $(id).disabled = coaching;
}

function resultsForCoach(results, { tests }) {
  if (!results) return null;
  if (results.error) return { passed: 0, total: tests.length, first_failure: results.error.slice(0, 2000) };
  const failed = results.tests.find((test) => !test.passed);
  return {
    passed: results.tests.filter((test) => test.passed).length, total: results.tests.length,
    first_failure: failed ? `${failed.call} expected ${failed.expected}, got ${failed.got}`.slice(0, 2000) : "",
  };
}

// After every run Alex says what went wrong. The comment is shown next to the results and in the conversation.
async function commentOnRun(target, results) {
  const item = workFor(target.id);
  const isCurrent = () => problem === target && item.results === results;
  if (coaching) await lastReply;
  if (!isCurrent() || coaching) return;
  const { passed, total } = resultsForCoach(results, target);
  // Not saved: after a reload nothing is on its way any more.
  Object.defineProperty(results, "waiting", { value: true, configurable: true, enumerable: false });
  renderResults();
  const text = results.error ? "I ran the tests and my code stopped with an error." : `I ran the tests: ${passed} of ${total} passed.`;
  const reply = await askAlex(text, false, true);
  delete results.waiting;
  if (reply) { results.comment = reply; saveWork(); }
  if (isCurrent()) renderResults();
}

function askAlex(...args) {
  if (coaching) return Promise.resolve();
  lastReply = sendToAlex(...args);
  return lastReply;
}

async function sendToAlex(text, fromBox, afterRun = false) {
  if (!text) { $("coach-error").textContent = "Write a message first."; $("coach-text").focus(); return; }
  const target = problem;
  const item = workFor(target.id);
  const message = { speaker: "candidate", text, kind: "answer" };
  item.messages.push(message);
  coaching = true;
  $("coach-error").textContent = "";
  if (fromBox) $("coach-text").value = "";
  renderCoach();
  let failure = "";
  let answer = "";
  try {
    const reply = await api("/api/coding/coach", {
      problem_id: target.id, code: item.code, results: resultsForCoach(item.results, target),
      messages: item.messages.slice(-30), language: settings.language, after_run: afterRun,
    });
    item.messages.push({ speaker: "interviewer", text: reply.message, kind: "question" });
    answer = reply.message;
    saveWork();
  } catch (error) {
    item.messages.splice(item.messages.indexOf(message), 1);
    failure = error.message;
  }
  coaching = false;
  if (!problem) return answer;
  renderCoach();
  if (problem !== target || !failure) return answer;
  $("coach-error").textContent = failure;
  if (afterRun) $("run-status").textContent = "Alex could not comment on this run. Run the tests again to retry.";
  if (fromBox && !$("coach-text").value) $("coach-text").value = text;
}
$("coach-form").onsubmit = (event) => { event.preventDefault(); askAlex($("coach-text").value.trim(), true); };
$("coach-text").onkeydown = (event) => {
  if (event.key !== "Enter" || event.isComposing || event.shiftKey) return;
  if (event.ctrlKey || event.metaKey || settings.enterSends) { event.preventDefault(); askAlex($("coach-text").value.trim(), true); }
};
$("coach-hint").onclick = () => askAlex("Give me a hint, please.");

route();
