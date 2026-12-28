/* The video call. Uses helpers from app.js and coding.js.

One exchange goes through three phases: Alex is "speaking", then "listening" until the candidate pauses,
then "thinking" while the server answers. Talking again while Alex thinks continues the same answer. */
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const canListen = Boolean(Recognition);
const SPEECH_CODES = { en: "en-US", ru: "ru-RU", pl: "pl-PL", kk: "kk-KZ" };
const PAUSES = { short: 1500, normal: 2500, long: 4000 };
const NOISE_LIMIT = 4000; // a noisy room must not keep Alex waiting forever
const LOUD = 0.045;

let live = false; // true between "Join call" and the end
let phase = "idle";
let turnToken = 0; // grows whenever the current speech or request is no longer wanted
let request = null; // AbortController of the running request
let stream = null;
let streamToken = 0;
let analyser = null;
let audioContext = null;
let muted = false;
let micProblem = "";
let lastLoud = 0;
let lastTyped = 0;
let saying = ""; // what Alex is saying now, to tell an echo from an interruption
let pulse = 0;
let sent = null; // { text, undo } of the answer Alex is thinking about
let reporting = false;
let runningCode = false;
let drawing = false;

const words = (text) => text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const inTask = () => Boolean(session.coding);
const task = () => problems.find((item) => item.id === session.coding.problem_id);

/* Layout */
function setView(view) {
  const call = $("call");
  if (call.dataset.view === view) return;
  const apply = () => { call.dataset.view = view; };
  // Tiles glide to their new places where the browser can do it.
  if (!document.startViewTransition || calm.matches || document.hidden) return apply();
  const transition = document.startViewTransition(apply);
  transition.ready.catch(() => {});
  transition.finished.catch(() => {});
}

function setPhase(next) {
  phase = next;
  const listening = muted ? "You are muted" : micProblem || "Listening";
  $("call-phase").textContent = { speaking: "Alex is speaking", thinking: "Alex is thinking...", listening, stopped: "" }[phase] ?? "";
  $("call-next").textContent = phase === "speaking" ? "Interrupt" : "I'm done";
  $("call-next").disabled = !["speaking", "listening"].includes(phase);
  $("call-alex").classList.toggle("active", phase === "speaking");
}

function caption(speaker, text) {
  // A long answer is shown from its last words.
  const short = text.length > 170 ? `...${text.slice(text.indexOf(" ", text.length - 165))}` : text;
  $("call-caption").replaceChildren(...(text ? [el("b", speaker === "You" ? "you" : "", speaker), ` ${short}`] : []));
}

/* Camera and microphone level */
async function openDevices() {
  const token = ++streamToken;
  $("call-device-error").textContent = "";
  const wanted = settings.callCamera ? [{ video: true, audio: true }, { audio: true }, { video: true }] : [{ audio: true }];
  let opened = null;
  let problem = "Your browser cannot use a camera or microphone here. You can type your answers.";
  for (const kind of navigator.mediaDevices?.getUserMedia ? wanted : []) {
    try { opened = await navigator.mediaDevices.getUserMedia(kind); break; } catch (error) {
      problem = error.name === "NotAllowedError"
        ? "Camera and microphone are blocked. Allow them next to the address bar and reload, or join and type your answers."
        : "No camera or microphone was found. You can join and type your answers.";
    }
    if (token !== streamToken) return;
  }
  if (token !== streamToken) { opened?.getTracks().forEach((track) => track.stop()); return; }
  closeDevices();
  stream = opened;
  if (!opened) $("call-device-error").textContent = problem;
  showCamera();
  if (opened?.getAudioTracks().length) {
    audioContext = new AudioContext();
    analyser = audioContext.createAnalyser();
    analyser.fftSize = 512;
    audioContext.createMediaStreamSource(new MediaStream(opened.getAudioTracks())).connect(analyser);
  }
}

function closeDevices() {
  streamToken += 1;
  stream?.getTracks().forEach((track) => track.stop());
  audioContext?.close();
  stream = analyser = audioContext = null;
}

function showCamera() {
  const track = stream?.getVideoTracks()[0];
  $("call-video").srcObject = track ? stream : null;
  $("call-video").hidden = !track;
  $("call-no-video").toggleAttribute("hidden", Boolean(track));
  $("call-camera").setAttribute("aria-pressed", String(Boolean(track)));
  $("call-camera").querySelector("span").textContent = track ? "Camera on" : "Camera off";
  $("call-camera-on").checked = settings.callCamera;
}

async function toggleCamera(on) {
  settings.callCamera = on;
  save(localStorage, "settings", settings);
  if (!on) {
    stream?.getVideoTracks().forEach((track) => { track.stop(); stream.removeTrack(track); });
    return showCamera();
  }
  if (!stream) return openDevices();
  const current = stream;
  try {
    const video = await navigator.mediaDevices.getUserMedia({ video: true });
    if (stream !== current || !settings.callCamera) return video.getTracks().forEach((track) => track.stop());
    stream.addTrack(video.getVideoTracks()[0]);
  } catch {
    settings.callCamera = false;
    $(live ? "call-error" : "call-device-error").textContent = "The camera could not be opened. Check that no other app uses it.";
  }
  showCamera();
}

function micLevel() {
  if (!analyser || muted) return 0;
  const samples = new Float32Array(analyser.fftSize);
  analyser.getFloatTimeDomainData(samples);
  return Math.sqrt(samples.reduce((sum, value) => sum + value * value, 0) / samples.length);
}

/* Drawing: Alex's wave and the frame around the person who talks */
function draw(now) {
  drawing = !$("call").hidden;
  if (!drawing) return;
  requestAnimationFrame(draw);
  const level = micLevel();
  if (level > LOUD) lastLoud = Date.now();
  $("call-me").classList.toggle("active", live && phase !== "speaking" && Date.now() - lastLoud < 350);
  if (live) {
    const seconds = Math.floor((Date.now() - session.startedAt) / 1000);
    $("call-timer").textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  }
  const canvas = $("call-wave");
  const context = canvas.getContext("2d");
  const t = now / 1000;
  const bars = 35;
  pulse *= 0.95;
  context.clearRect(0, 0, canvas.width, canvas.height);
  context.fillStyle = phase === "speaking" ? "#fff" : "rgb(255 255 255 / .6)";
  for (let i = 0; i < bars; i++) {
    const distance = Math.abs(i - (bars - 1) / 2) / ((bars - 1) / 2);
    let size = 0.015;
    if (phase === "speaking") {
      // Browsers do not share the sound of their voices, so the wave follows words where they are reported.
      const beat = calm.matches ? 0.4 : 0.25 + 0.3 * Math.abs(Math.sin(t * 4.3) * Math.sin(t * 1.9 + 1)) + 0.45 * pulse;
      const shape = calm.matches ? 0.7 : 0.35 + 0.65 * Math.abs(Math.sin(i * 1.7 + t * 5) * Math.cos(i * 0.63 - t * 3.7));
      size = beat * ((1 - distance) ** 0.8 * 0.9 + 0.1) * shape;
    } else if (phase === "thinking" && !calm.matches) {
      size = 0.11 * Math.max(0, Math.cos((i / bars - (((t * 0.8) % 1.4) - 0.2)) * 8)) ** 3;
    }
    const height = 12 + size * 380;
    context.beginPath();
    context.roundRect(i * 24 + 6, (canvas.height - height) / 2, 12, height, 6);
    context.fill();
  }
}

/* Alex's voice */
function callVoices() {
  const quality = ({ name }) => (/natural|neural|premium|enhanced/i.test(name) ? 0 : /google|siri/i.test(name) ? 1 : 2);
  return (window.speechSynthesis?.getVoices() || [])
    .filter((voice) => voice.lang.toLowerCase().startsWith(session?.setup.language || "en"))
    .sort((a, b) => quality(a) - quality(b) || Number(/US|GB/.test(b.lang)) - Number(/US|GB/.test(a.lang)));
}
const callVoice = () => callVoices().find((voice) => voice.voiceURI === settings.callVoice) || callVoices()[0];

function sentences(text) {
  if (!window.Intl?.Segmenter) return text.match(/[^.!?]+[.!?]*/g) || [text];
  return [...new Intl.Segmenter(session.setup.language, { granularity: "sentence" }).segment(text)].map((part) => part.segment.trim()).filter(Boolean);
}

// Says the text sentence by sentence. Resolves to false if it was stopped.
async function sayAloud(text, token) {
  const voice = callVoice();
  for (const sentence of sentences(text)) {
    if (token !== turnToken) return false;
    caption("Alex", sentence);
    await new Promise((resolve) => {
      // Without a voice the caption stays long enough to read. With one, this ends a voice that got stuck.
      const timer = setTimeout(resolve, voice ? 6000 + sentence.length * 150 : 900 + sentence.length * 55);
      const done = () => { clearTimeout(timer); resolve(); };
      stopSaying = done;
      if (!voice) return;
      const speech = new SpeechSynthesisUtterance(sentence);
      speech.voice = voice;
      speech.lang = voice.lang;
      speech.onboundary = () => { pulse = 1; };
      speech.onend = speech.onerror = done;
      currentSpeech = speech; // Chrome forgets the events of an utterance that nothing refers to
      speechSynthesis.speak(speech);
    });
  }
  return token === turnToken;
}
let stopSaying = () => {};
let currentSpeech = null;

function silence() {
  window.speechSynthesis?.cancel();
  currentSpeech = null;
  stopSaying();
}

async function speakThen(text, next) {
  const token = ++turnToken;
  silence();
  resetEar();
  saying = text;
  setPhase("speaking");
  if (!(await sayAloud(text, token))) return;
  saying = "";
  // The microphone may have picked up Alex's own voice.
  resetEar();
  next();
}

/* Listening */
let ear = null;
let earFailures = 0;
let earlier = ""; // recognized before the browser restarted recognition
let current = "";
let quietTimer = 0;
let echoed = 0; // words at the start that were Alex's own voice
const heard = () => `${earlier} ${current}`.trim().split(/\s+/).slice(echoed).join(" ");

function openEar() {
  if (!live || muted || ear || micProblem || !canListen) return;
  const mine = ear = new Recognition();
  mine.lang = SPEECH_CODES[session.setup.language] || "en-US";
  mine.continuous = true;
  mine.interimResults = true;
  mine.onresult = (event) => {
    if (mine !== ear) return;
    earFailures = 0;
    current = [...event.results].map((result) => result[0].transcript.trim()).join(" ");
    onHeard();
  };
  mine.onerror = ({ error }) => {
    if (mine !== ear) return;
    if (["not-allowed", "service-not-allowed", "audio-capture", "language-not-supported"].includes(error)) {
      noMicrophone(error === "language-not-supported" ? "Your browser cannot recognize this language" : "The microphone is not available");
    } else if (error === "network") earFailures += 1;
  };
  mine.onend = () => {
    if (mine !== ear) return;
    ear = null;
    earlier = `${earlier} ${current}`.trim();
    current = "";
    if (earFailures > 3) return noMicrophone("Speech recognition cannot be reached");
    setTimeout(openEar, 150 + earFailures * 700);
  };
  try { mine.start(); } catch { ear = null; setTimeout(openEar, 500); }
}

function closeEar() {
  clearTimeout(quietTimer);
  const old = ear;
  ear = null;
  old?.abort();
}

function resetEar() {
  closeEar();
  earlier = current = "";
  echoed = 0;
  openEar();
}

function noMicrophone(reason) {
  micProblem = `${reason}. Type your answers.`;
  closeEar();
  showTyping(true);
  if (phase === "listening") setPhase("listening");
}

function onHeard() {
  let text = heard();
  if (!text) return;
  if (phase === "speaking") {
    // Speakers can feed Alex's voice back. Only words that Alex is not saying count as an interruption.
    const own = new Set(words(saying));
    const fresh = words(text).filter((word) => !own.has(word));
    if (fresh.length < 3 || fresh.length < words(text).length / 2) return;
    turnToken += 1;
    silence();
    saying = "";
    echoed = Math.max(0, text.split(/\s+/).findIndex((word) => words(word).some((part) => !own.has(part))));
    setPhase("listening");
  }
  if (phase === "thinking") {
    if (!sent || words(text).length < words(sent.text).length + 2) return;
    // The candidate was not finished, so the answer goes on.
    turnToken += 1;
    request?.abort();
    sent.undo();
    sent = null;
    setPhase("listening");
  }
  if (phase !== "listening") return;
  text = heard();
  caption("You", text);
  waitForPause();
}

function waitForPause() {
  clearTimeout(quietTimer);
  const pause = PAUSES[settings.callPause] || PAUSES.normal;
  const started = Date.now();
  const check = () => {
    if (phase !== "listening" || !heard()) return;
    const typing = inTask() && Date.now() - lastTyped < 2000;
    const talking = Date.now() - lastLoud < 600 && Date.now() - started < pause + NOISE_LIMIT;
    if (typing || talking || $("call-text").value.trim()) { quietTimer = setTimeout(check, 400); return; }
    answer(heard());
  };
  quietTimer = setTimeout(check, pause);
}

function listen() {
  setPhase("listening");
  // Something may have been said in the moment before.
  if (heard()) onHeard();
}

/* The conversation */
function answer(text) {
  clearTimeout(quietTimer);
  text = text.trim().slice(0, 7500);
  if (!text || !live) return;
  $("call-error").textContent = "";
  if (text !== heard()) resetEar(); // typed
  caption("You", text);
  inTask() ? tellCoach(text) : answerQuestion(text);
}

// Runs a request that new speech can cancel. Returns undefined when it was cancelled or failed.
async function ask(path, body, text, undo, retry) {
  const token = ++turnToken;
  request = new AbortController();
  sent = text && { text, undo }; // a comment on a test run cannot be talked over
  setPhase("thinking");
  try {
    const reply = await api(path, body, request.signal);
    if (token !== turnToken) return undefined;
    sent = null;
    return reply;
  } catch (error) {
    if (token !== turnToken) return undefined;
    sent = null;
    undo();
    if (!live) return undefined;
    fail(error, retry);
    return undefined;
  }
}

function fail(error, retry) {
  setPhase("stopped");
  const button = el("button", "link inline", "Try again");
  button.type = "button";
  button.onclick = () => { $("call-error").textContent = ""; retry(); };
  $("call-error").replaceChildren(error.message, " ", button);
}

async function answerQuestion(text, coding) {
  const turn = { speaker: "candidate", text, kind: "answer", ...(coding && { coding }) };
  const { transcript } = session;
  transcript.push(turn);
  const undo = () => { if (transcript.at(-1) === turn) transcript.pop(); };
  const reply = await ask("/api/interview/turn", { setup: session.setup, transcript }, text, undo, () => answerQuestion(text, coding));
  if (!reply) return false;
  if (coding) session.coding = null;
  addTurn(reply);
  continueCall();
  return true;
}

// Alex says the last message, and the call goes on from there.
async function continueCall() {
  const { last, transcript } = session;
  if (transcript.at(-1).speaker === "candidate") {
    // The call ended before Alex reacted to this answer.
    const { text, coding } = transcript.pop();
    return answerQuestion(text, coding);
  }
  showProgress();
  if (last.problem_id) {
    const target = session;
    try { await loadProblems(); } catch (error) { return fail(error, continueCall); }
    if (!live || session !== target) return;
    session.coding ||= { problem_id: last.problem_id, code: null, results: null, runs: 0, talk: [] };
    session.coding.code ??= task().starter;
    saveSession();
  }
  if (inTask()) openTask(); else setView("talk");
  const again = inTask() && session.coding.talk.findLast((line) => line.speaker === "interviewer");
  speakThen(again ? again.text : transcript.at(-1).text, last.finished ? writeReport : listen);
}

function showProgress() {
  const total = byId(options.lengths, session.setup.length).answers;
  const redirects = session.transcript.filter((turn) => turn.kind === "redirect").length;
  const number = Math.min(total, answerCount(session) - redirects + 1);
  $("call-question").textContent = session.last.finished ? "Wrapping up" : session.last.problem_id ? "Coding task" : `Question ${number} of ${total}`;
}

/* The coding task */
function openTask() {
  const item = task();
  $("call-task").textContent = item.title;
  $("call-statement").replaceChildren(...item.statement.split("\n\n").map((text) => el("p", "", text)), ...exampleNodes(item).slice(0, 1));
  $("call-code").value = session.coding.code;
  showTaskResults();
  startWorker().catch(() => {}); // so that the first run does not wait for the download
  setView("code");
}

function showTaskResults(status) {
  const { results } = session.coding;
  const failed = results?.tests?.find((test) => !test.passed);
  const passed = results?.tests?.filter((test) => test.passed).length;
  $("call-results").replaceChildren(...(status ? [el("p", "muted", status)]
    : !results ? []
      : results.error ? [el("p", "summary failed", "Your code stopped"), el("pre", "", results.error)]
        : failed ? [el("p", "summary failed", `${passed} of ${results.tests.length} tests passed`), el("pre", "", `${failed.call}  expected ${failed.expected}, got ${failed.got}${failed.printed ? `\nprinted: ${failed.printed}` : ""}`)]
          : [el("p", "summary passed", `All ${passed} tests passed`)]));
}

async function tellCoach(text, afterRun = false) {
  const { coding } = session;
  const line = { speaker: "candidate", text };
  coding.talk.push(line);
  const undo = () => { const at = coding.talk.indexOf(line); if (at >= 0) coding.talk.splice(at, 1); };
  const reply = await ask("/api/coding/coach", {
    problem_id: coding.problem_id, code: coding.code, results: resultsForCoach(coding.results, task()),
    messages: coding.talk.slice(-30).map((item) => ({ ...item, kind: "answer" })),
    language: session.setup.language, after_run: afterRun, call: true,
  }, afterRun ? "" : text, afterRun ? () => {} : undo, () => tellCoach(text, afterRun));
  if (!reply || session.coding !== coding) return;
  if (!reply.message) {
    saveSession();
    resetEar();
    return listen();
  }
  coding.talk.push({ speaker: "interviewer", text: reply.message });
  saveSession();
  speakThen(reply.message, listen);
}

async function runTask() {
  if (!live || !inTask() || runningCode) return;
  runningCode = true;
  $("call-run").disabled = true;
  const { coding } = session;
  const { code } = coding;
  let failure = "";
  try {
    const results = await runCode(task(), code, showTaskResults);
    if (coding.code === code) coding.results = results;
    else failure = "You changed the code during the run. Run the tests again.";
    coding.runs += 1;
  } catch (error) { failure = error.message; }
  runningCode = false;
  $("call-run").disabled = false;
  if (session?.coding !== coding) return;
  showTaskResults(failure);
  if (failure || !live) return;
  // Alex comments on the run now. What was said just before still counts.
  if (phase === "listening" && heard()) coding.talk.push({ speaker: "candidate", text: heard() });
  stopTurn();
  resetEar();
  const { passed, total } = resultsForCoach(coding.results, task());
  tellCoach(coding.results.error ? "I ran the tests and my code stopped with an error." : `I ran the tests: ${passed} of ${total} passed.`, true);
}

function taskAnswer() {
  const { coding } = session;
  const { title } = task();
  const { passed, total } = coding.results ? resultsForCoach(coding.results, task()) : { passed: 0, total: 0 };
  const result = total ? `${passed} of ${total} tests passed.` : "I did not run the final version.";
  const talk = coding.talk.slice(-60);
  if (phase === "listening" && heard()) talk.push({ speaker: "candidate", text: heard() });
  return [`I am done with the task "${title}". ${result}`, { problem_id: coding.problem_id, code: coding.code, passed, total, runs: coding.runs, talk: talk.slice(-60) }];
}

function finishTask() {
  if (!live || !inTask() || runningCode) return;
  const prepared = taskAnswer();
  stopTurn();
  resetEar();
  answerQuestion(...prepared);
}

/* Controls */
// Stops what Alex says or prepares. An answer that Alex was still thinking about stays in the conversation.
function stopTurn() {
  turnToken += 1;
  request?.abort();
  request = sent = null;
  saying = "";
  clearTimeout(quietTimer);
  silence();
}

function showTyping(on) {
  $("call-type-form").hidden = !on;
  $("call-type").setAttribute("aria-expanded", String(on));
}

function nextStep() {
  if (phase === "speaking") {
    const finished = session.last.finished;
    stopTurn();
    resetEar();
    caption("You", "");
    return finished ? writeReport() : listen();
  }
  if (phase !== "listening") return;
  const text = $("call-text").value.trim() || heard();
  $("call-text").value = "";
  if (text) answer(text); else $("call-phase").textContent = "Say or type something first.";
}

$("call-next").onclick = nextStep;
$("call-type-form").onsubmit = (event) => {
  event.preventDefault();
  if (phase === "speaking" && !session.last.finished) nextStep();
  if (phase === "listening") nextStep();
};
$("call-type").onclick = () => { showTyping($("call-type-form").hidden); if (!$("call-type-form").hidden) $("call-text").focus(); };
$("call-mute").onclick = () => {
  muted = !muted;
  $("call-mute").setAttribute("aria-pressed", String(muted));
  $("call-mute").querySelector("span").textContent = muted ? "Unmute" : "Mute";
  if (muted) { earlier = `${earlier} ${current}`.trim(); current = ""; closeEar(); if (earlier && phase === "listening") waitForPause(); } else openEar();
  setPhase(phase);
};
$("call-camera").onclick = () => toggleCamera(!stream?.getVideoTracks().length);
$("call-camera-on").onchange = (event) => toggleCamera(event.target.checked);
$("call-end").onclick = endCall;
$("call-run").onclick = runTask;
$("call-finish-task").onclick = finishTask;
wireEditor($("call-code"), (code) => {
  lastTyped = Date.now();
  if (!inTask() || session.coding.code === code) return;
  session.coding.code = code;
  session.coding.results = null; // they belong to the old version
  saveSession();
  showTaskResults();
}, runTask);

/* Start and end */
function openLobby() {
  if (live) return;
  hangUp();
  const { setup } = session;
  const started = answerCount(session) > 0 || Boolean(session.coding);
  $("call-title").textContent = started ? "Your call is waiting" : "Ready to join?";
  $("call-join").textContent = started ? "Join again" : "Join call";
  const count = byId(options.lengths, setup.length).answers;
  $("call-about").textContent = `${interviewTitle(setup)}. ${count} questions${setup.coding ? ", one of them a coding task" : ""}, in ${byId(options.languages, setup.language).name}.`;
  $("call-pause").value = settings.callPause;
  showVoices();
  showCamera();
  if (!canListen) $("call-privacy").textContent = "This browser cannot turn speech into text, so you will type your answers. Use Chrome or Edge to talk. Your video stays on this computer.";
  $("call-wait-error").textContent = "";
  $("call-retry-report").hidden = true;
  $("call").dataset.view = "lobby";
  if (!drawing) { drawing = true; requestAnimationFrame(draw); }
  if (location.hash.startsWith("#coding")) return;
  if (session.last.finished) return writeReport();
  openDevices();
}

function showVoices() {
  if (!session || $("call").hidden) return;
  const voices = callVoices();
  $("call-voice").replaceChildren(...(voices.length ? voices.map((voice) => new Option(voice.name.replace(/ - .*/, ""), voice.voiceURI)) : [new Option("No voice for this language, captions only", "")]));
  $("call-voice").value = callVoice()?.voiceURI || "";
  $("call-test").disabled = !voices.length;
}
window.speechSynthesis?.addEventListener?.("voiceschanged", showVoices);
$("call-voice").onchange = (event) => { settings.callVoice = event.target.value; save(localStorage, "settings", settings); };
$("call-pause").onchange = (event) => { settings.callPause = event.target.value; save(localStorage, "settings", settings); };
$("call-test").onclick = () => {
  const hello = { en: "Hi, this is Alex. Can you hear me well?", ru: "Привет, это Алекс. Хорошо меня слышно?", pl: "Cześć, tu Alex. Dobrze mnie słychać?", kk: "Сәлем, бұл Алекс. Мені жақсы естіп тұрсыз ба?" };
  const speech = new SpeechSynthesisUtterance(hello[session.setup.language]);
  speech.voice = callVoice();
  speech.lang = speech.voice.lang;
  speechSynthesis.cancel();
  speechSynthesis.speak(speech);
};

$("call-join").onclick = () => {
  if (live || !session) return;
  live = true;
  micProblem = "";
  earFailures = 0;
  muted = true;
  $("call-mute").click(); // back to not muted
  audioContext?.resume();
  session.startedAt = Date.now() - (answerCount(session) || session.coding ? session.elapsed || 0 : 0);
  $("call-status").hidden = false;
  $("call-error").textContent = "";
  document.body.classList.add("on-call");
  showTyping(!canListen);
  if (!canListen) micProblem = "Type your answers";
  else if (stream && !stream.getAudioTracks().length) noMicrophone("No microphone was found");
  caption("Alex", "");
  scrollTo(0, 0);
  continueCall();
};

function hangUp() {
  if (live && session && !session.report) saveSession();
  live = false;
  stopTurn();
  closeEar();
  earlier = current = "";
  closeDevices();
  if (runningCode) stopWorker();
  phase = "idle";
  $("call-status").hidden = true;
  document.body.classList.remove("on-call");
}

function endCall() {
  if (!live) return;
  const said = ["listening", "stopped"].includes(phase) ? heard() : "";
  const started = inTask() && (session.coding.runs || session.coding.talk.length || session.coding.code !== task().starter);
  if (!answerCount(session) && !said && !started) {
    if (!confirm("Leave the call? You have not answered anything yet.")) return;
    hangUp();
    return openLobby();
  }
  if (!confirm("End the call and get your report?")) return;
  const work = started ? taskAnswer() : null;
  stopTurn();
  if (work) {
    session.transcript.push({ speaker: "candidate", text: work[0], kind: "answer", coding: work[1] });
  } else if (said && !inTask()) {
    session.transcript.push({ speaker: "candidate", text: said, kind: "answer" });
  }
  session.coding = null;
  writeReport();
}

async function writeReport() {
  if (reporting) return;
  reporting = true;
  const target = session;
  hangUp();
  $("call-wait-note").textContent = "Alex is writing your report. It takes up to a minute.";
  $("call-wait-error").textContent = "";
  $("call-retry-report").hidden = true;
  setView("wait");
  try {
    const report = await api("/api/interview/report", { setup: target.setup, transcript: target.transcript });
    if (session === target) {
      session.report = report;
      session.endedAt = Date.now();
      saveSession();
      render();
      scrollTo(0, 0);
    }
  } catch (error) {
    if (session === target) {
      $("call-wait-note").textContent = "";
      $("call-wait-error").textContent = error.message;
      $("call-retry-report").hidden = false;
    }
  }
  reporting = false;
}
$("call-retry-report").onclick = writeReport;

// Another section or a closed tab must not leave the camera on.
addEventListener("hashchange", () => {
  if (!session || !isCall(session) || session.report || reporting) return;
  if (location.hash.startsWith("#coding")) hangUp(); else openLobby();
});
addEventListener("pagehide", () => { if (live) hangUp(); });
