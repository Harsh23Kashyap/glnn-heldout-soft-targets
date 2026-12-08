import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Row {
  seed: number;
  n_targeted: number;
  n_held: number;
  teacher_targeted: number;
  teacher_held: number;
  student_targeted: number;
  student_held: number;
  gap_targeted: number;
  gap_held: number;
  d: number;
  agree_targeted: number;
  agree_held: number;
  copy_teacher_error_targeted: number;
  copy_teacher_error_held: number;
}

const PREFS_KEY = "glnn-held-out-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";
const f2 = (x: number) => x.toFixed(2);
// Gap axis in accuracy points; the student beats the teacher on a few targeted halves, so it starts below zero.
const AXIS_MIN = -2,
  AXIS_MAX = 12;

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  text?: string,
  cls?: string,
): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function svg(
  tag: string,
  attrs: Record<string, string | number>,
  text?: string,
): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

// One ruler per test half, using the same accuracy-gap axis.
function slip(
  title: string,
  n: number,
  gap: number,
  torn: boolean,
  min: number,
  max: number,
): SVGElement {
  const w = 320,
    h = 132,
    pad = 20;
  const s = svg("svg", {
    viewBox: `0 0 ${w} ${h}`,
    role: "img",
    "aria-label": `${title}, ${n} nodes: gap ${f2(gap)} points`,
    class: torn ? "slip torn" : "slip",
  });
  const top = torn
    ? `M4 18 L28 10 L52 20 L80 8 L108 18 L136 9 L164 19 L192 8 L220 18 L248 10 L276 19 L304 9 L316 16`
    : `M4 8 L316 8`;
  s.appendChild(
    svg("path", {
      d: `${top} L316 ${h - 4} L4 ${h - 4} Z`,
      class: "slip-paper",
    }),
  );
  if (!torn)
    s.appendChild(svg("circle", { cx: w / 2, cy: 8, r: 5, class: "pin" }));
  s.appendChild(svg("text", { x: pad, y: 42, class: "slip-title" }, title));
  s.appendChild(
    svg(
      "text",
      { x: pad, y: 62, class: "slip-sub" },
      torn ? `${n} nodes, no soft target` : `${n} nodes, soft target kept`,
    ),
  );
  const y = h - 30,
    x0 = pad,
    x1 = w - pad;
  s.appendChild(svg("line", { x1: x0, x2: x1, y1: y, y2: y, class: "ruler" }));
  const sx = (v: number) =>
    x0 + ((x1 - x0) * (Math.max(min, Math.min(v, max)) - min)) / (max - min);
  for (let t = min; t <= max; t += 2) {
    const x = sx(t);
    s.appendChild(
      svg("line", { x1: x, x2: x, y1: y, y2: y + 6, class: "ruler" }),
    );
    s.appendChild(
      svg(
        "text",
        { x, y: y + 20, class: "tick", "text-anchor": "middle" },
        String(t),
      ),
    );
  }
  const gx = sx(gap);
  s.appendChild(
    svg("line", {
      x1: gx,
      x2: gx,
      y1: y - 18,
      y2: y + 2,
      class: torn ? "mark held" : "mark",
    }),
  );
  s.appendChild(
    svg(
      "text",
      { x: Math.min(gx + 6, x1 - 60), y: y - 8, class: "mark-label" },
      `${f2(gap)} pts`,
    ),
  );
  return s;
}

function slips(target: HTMLElement, r: Row): void {
  target.replaceChildren(
    slip(
      "Targeted half",
      r.n_targeted,
      r.gap_targeted,
      false,
      AXIS_MIN,
      AXIS_MAX,
    ),
    slip("Held-out half", r.n_held, r.gap_held, true, AXIS_MIN, AXIS_MAX),
  );
}

function chart(rows: Row[]): SVGElement {
  const w = 640,
    rowH = 32,
    top = 28,
    left = 96,
    right = 24,
    min = AXIS_MIN,
    max = AXIS_MAX;
  const h = top + rows.length * rowH + 36;
  const x = (v: number) =>
    left + ((w - left - right) * (v - min)) / (max - min);
  const s = svg("svg", {
    viewBox: `0 0 ${w} ${h}`,
    role: "img",
    "aria-label":
      "Dot chart of the targeted and held-out gap for each of the splits",
    class: "chart",
    width: w,
  });
  for (let t = min; t <= max; t += 2) {
    s.appendChild(
      svg("line", {
        x1: x(t),
        x2: x(t),
        y1: top - 8,
        y2: h - 30,
        class: t === 0 ? "grid zero" : "grid",
      }),
    );
    s.appendChild(
      svg(
        "text",
        { x: x(t), y: h - 12, class: "tick", "text-anchor": "middle" },
        String(t),
      ),
    );
  }
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    s.appendChild(
      svg(
        "text",
        { x: left - 12, y: y + 4, class: "tick", "text-anchor": "end" },
        `seed ${r.seed}`,
      ),
    );
    s.appendChild(
      svg("line", {
        x1: x(r.gap_targeted),
        x2: x(r.gap_held),
        y1: y,
        y2: y,
        class: "join",
      }),
    );
    s.appendChild(
      svg("circle", {
        cx: x(r.gap_targeted),
        cy: y,
        r: 6,
        class: "dot targeted",
      }),
    );
    s.appendChild(
      svg("circle", { cx: x(r.gap_held), cy: y, r: 6, class: "dot held" }),
    );
  });
  s.appendChild(
    svg(
      "text",
      { x: left, y: 14, class: "tick" },
      "gap to teacher, accuracy points",
    ),
  );
  return s;
}

function pairList(items: [string, string][]): HTMLElement {
  const dl = el("dl", undefined, "pair-list");
  for (const [k, v] of items) {
    dl.append(el("dt", k), el("dd", v, "fig"));
  }
  return dl;
}

function render(data: StudyData): void {
  const claims = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((p) => {
    p.textContent = claims.get(p.dataset.claim!) ?? "";
  });
  const list = document.querySelector("#claim-list")!;
  list.replaceChildren(
    ...data.claims.map((c) => el("li", `${c.id}: ${c.text}`)),
  );

  const rows = data.rows as Row[];
  slips(document.querySelector("#example-slips")!, rows[0]);
  document.querySelector("#chart")!.replaceChildren(chart(rows));

  const prefs = readPrefs(PREFS_KEY, { seed: 0, compare: 1 });
  const valid = (s: unknown) => rows.some((r) => r.seed === s);
  let seed = valid(prefs.seed) ? prefs.seed : 0;
  let compare = valid(prefs.compare) ? prefs.compare : 1;

  const splitList = document.querySelector<HTMLElement>("#split-list")!;
  const buttons = rows.map((r) => {
    const b = el("button", `seed ${r.seed}`, "split");
    b.type = "button";
    b.dataset.seed = String(r.seed);
    b.addEventListener("click", () => {
      playback.pause();
      select(r.seed);
    });
    return b;
  });
  splitList.replaceChildren(...buttons);

  const select_ = document.querySelector<HTMLSelectElement>("#compare")!;
  select_.replaceChildren(
    ...rows.map((r) => {
      const o = el("option", `seed ${r.seed}`);
      o.value = String(r.seed);
      return o;
    }),
  );
  select_.addEventListener("change", () => {
    compare = Number(select_.value);
    update();
  });

  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  const compareOut = document.querySelector<HTMLElement>("#compare-out")!;
  const row = (s: number) => rows.find((r) => r.seed === s)!;

  function update(): void {
    const r = row(seed),
      c = row(compare);
    buttons.forEach((b) =>
      b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed)),
    );
    select_.value = String(compare);
    const card = el("div", undefined, "evidence-card");
    const sl = el("div", undefined, "evidence-slips");
    slips(sl, r);
    card.append(
      el(
        "p",
        `Split seed ${r.seed}, Cora test set divided into ${r.n_targeted} targeted and ${r.n_held} held-out nodes.`,
      ),
      sl,
      pairList([
        ["Teacher, targeted half", `${f2(r.teacher_targeted)}%`],
        ["Student, targeted half", `${f2(r.student_targeted)}%`],
        ["Teacher, held-out half", `${f2(r.teacher_held)}%`],
        ["Student, held-out half", `${f2(r.student_held)}%`],
        ["Endpoint d", `${f2(r.d)} points`],
        [
          "Agreement with teacher, targeted / held out",
          `${f2(r.agree_targeted)}% / ${f2(r.agree_held)}%`,
        ],
        [
          "Copied teacher errors, targeted / held out",
          `${f2(r.copy_teacher_error_targeted)}% / ${f2(r.copy_teacher_error_held)}%`,
        ],
      ]),
      el("p", `Source: ${String(data.rows_source)}`, "note"),
    );
    evidence.replaceChildren(card);
    compareOut.replaceChildren(
      el(
        "p",
        compare === seed
          ? "Same split selected twice; pick another to compare."
          : `Seed ${r.seed} against seed ${c.seed}:`,
      ),
      pairList([
        [`Endpoint d, seed ${r.seed}`, `${f2(r.d)} points`],
        [`Endpoint d, seed ${c.seed}`, `${f2(c.d)} points`],
        [
          `Held-out gap, seed ${r.seed} / ${c.seed}`,
          `${f2(r.gap_held)} / ${f2(c.gap_held)} points`,
        ],
        [
          `Targeted gap, seed ${r.seed} / ${c.seed}`,
          `${f2(r.gap_targeted)} / ${f2(c.gap_targeted)} points`,
        ],
      ]),
    );
    writePrefs(PREFS_KEY, { seed, compare });
  }
  function select(s: number): void {
    seed = s;
    update();
  }

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(
    rows.length,
    900,
    (i) => select(rows[i].seed),
    (st) => {
      playState.textContent = st;
    },
  );
  const syncMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    pauseBtn.hidden = reducedMotion.matches;
    playState.hidden = reducedMotion.matches;
  };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => {
    playback.jump(rows.findIndex((r) => r.seed === seed));
    playback.play();
  });
  pauseBtn.addEventListener("click", () => playback.pause());

  document.querySelector("#export")!.addEventListener("click", () => {
    const r = row(seed),
      c = row(compare);
    downloadJson(
      `glnn-held-out-split-${r.seed}.json`,
      { source: data.rows_source, split: r, compare_with: c },
      data,
      data.rows_claims as string[],
    );
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  app.hidden = false;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    app.hidden = true;
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

const study = document.querySelector<HTMLDetailsElement>("#study")!;
function openLinkedStudy(): void {
  if (location.hash === "#study") study.open = true;
}
document
  .querySelectorAll<HTMLAnchorElement>('a[href="#study"]')
  .forEach((link) => {
    link.addEventListener("click", () => {
      study.open = true;
    });
  });
window.addEventListener("hashchange", openLinkedStudy);
openLinkedStudy();
