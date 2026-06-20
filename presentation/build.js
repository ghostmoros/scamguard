// ScamGuard — презентация. Тёмная кибербез-тема. pptxgenjs.
const pptxgen = require("pptxgenjs");
const p = new pptxgen();
p.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
p.author = "Maxat Zhaksylyk";
p.title = "ScamGuard — антискам-детектор мирового уровня";

const W = 13.333, H = 7.5, M = 0.6, TOTAL = 11;
const C = {
  bg: "0E1A2B", bg2: "0A1422", card: "16293F", card2: "1B3650",
  teal: "2DD4BF", emerald: "34D399", rose: "FB5577", gold: "FBBF24",
  text: "EAF1F8", muted: "93A4B8", line: "294866", codebg: "0B1726",
};
const HEAD = "Trebuchet MS", BODY = "Calibri", MONO = "Consolas";
const sh = () => ({ type: "outer", color: "000000", blur: 9, offset: 3, angle: 90, opacity: 0.35 });

function bg(s) { s.background = { color: C.bg }; }
function footer(s, n) {
  s.addShape(p.shapes.RECTANGLE, { x: 0, y: 7.18, w: W, h: 0.012, fill: { color: C.line }, line: { width: 0 } });
  s.addText([{ text: "🛡 ", options: { color: C.teal } }, { text: "ScamGuard — антискам-детектор мирового уровня", options: { color: C.muted } }],
    { x: M, y: 7.18, w: 8, h: 0.3, fontSize: 9, fontFace: BODY, valign: "middle" });
  s.addText(`${n} / ${TOTAL}`, { x: W - 1.6, y: 7.18, w: 1.0, h: 0.3, fontSize: 9, color: C.muted, fontFace: MONO, align: "right", valign: "middle" });
}
function head(s, kicker, title) {
  s.addText(kicker.toUpperCase(), { x: M, y: 0.46, w: 12, h: 0.3, fontSize: 12, color: C.teal, bold: true, charSpacing: 3, fontFace: HEAD });
  s.addText(title, { x: M, y: 0.78, w: W - 2 * M, h: 0.85, fontSize: 29, color: C.text, bold: true, fontFace: HEAD, valign: "top" });
}
function card(s, x, y, w, h, fill) {
  s.addShape(p.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill || C.card }, line: { color: C.line, width: 1 }, shadow: sh() });
}
function chev(s, x, y, color) {
  s.addText("❯", { x, y, w: 0.3, h: 0.5, fontSize: 20, color: color || C.teal, bold: true, align: "center", valign: "middle" });
}

/* ─────────────────────────── SLIDE 1 — TITLE ─────────────────────────── */
let s = p.addSlide(); bg(s);
// декоративные «слои щита» справа
s.addShape(p.shapes.OVAL, { x: 9.2, y: -1.6, w: 6.2, h: 6.2, fill: { color: C.card, transparency: 35 }, line: { width: 0 } });
s.addShape(p.shapes.OVAL, { x: 10.1, y: -0.7, w: 4.4, h: 4.4, fill: { color: C.teal, transparency: 80 }, line: { width: 0 } });
s.addText("🛡", { x: 10.55, y: 0.55, w: 2.4, h: 2.4, fontSize: 96, align: "center", valign: "middle" });
s.addText("OPEN SOURCE · MIT · 2026", { x: M, y: 1.5, w: 8, h: 0.3, fontSize: 13, color: C.teal, bold: true, charSpacing: 3, fontFace: HEAD });
s.addText([{ text: "Scam", options: { color: C.text } }, { text: "Guard", options: { color: C.teal } }],
  { x: M - 0.05, y: 1.9, w: 9, h: 1.5, fontSize: 80, bold: true, fontFace: HEAD });
s.addText("Антискам-детектор сообщений и ссылок мирового уровня", { x: M, y: 3.35, w: 8.6, h: 0.5, fontSize: 21, color: C.text, fontFace: BODY });
s.addText("«Холодная трезвая голова в тот момент, когда мошенник давит на эмоции»",
  { x: M, y: 3.95, w: 8.4, h: 0.5, fontSize: 15, color: C.muted, italic: true, fontFace: BODY });
// бейджи
const badges = [["98.7%", "точность"], ["0%", "обход red-team"], ["11", "слоёв защиты"], ["EN/RU +4", "языка"]];
badges.forEach((b, i) => {
  const bx = M + i * 2.25;
  card(s, bx, 4.85, 2.05, 1.15, C.card);
  s.addText(b[0], { x: bx, y: 5.0, w: 2.05, h: 0.55, fontSize: 26, bold: true, color: C.teal, align: "center", fontFace: MONO });
  s.addText(b[1], { x: bx, y: 5.55, w: 2.05, h: 0.35, fontSize: 11, color: C.muted, align: "center", fontFace: BODY });
});
s.addText("Maxat Zhaksylyk · maxzhaksylyk@gmail.com", { x: M, y: 6.45, w: 8, h: 0.3, fontSize: 12, color: C.muted, fontFace: BODY });
footer(s, 1);

/* ─────────────────────────── SLIDE 2 — ПРОБЛЕМА ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Проблема 2026", "Современный развод больше не выглядит разводом");
s.addText([
  { text: "Раньше мошенника выдавали палевная ссылка, ошибки и «ВЫ ВЫИГРАЛИ ПРИЗ». ", options: { breakLine: true } },
  { text: "Сегодня — чистый текст без единого стоп-слова. Только грамотная ", options: {} },
  { text: "психологическая манипуляция", options: { color: C.rose, bold: true } },
  { text: ", дипфейк-голос «директора» и ИИ-сгенерированные письма.", options: {} },
], { x: M, y: 1.85, w: 6.2, h: 2.2, fontSize: 17, color: C.text, fontFace: BODY, lineSpacingMultiple: 1.25, valign: "top" });
s.addText("И теряют на этом не дураки — берут на эмоции: страх, жадность, любовь, спешку.",
  { x: M, y: 4.2, w: 6.2, h: 1.0, fontSize: 16, color: C.gold, italic: true, fontFace: BODY, valign: "top" });
const probs = [
  ["💸", "$12.5 млрд+", "убытков от фрода за год — и сумма растёт"],
  ["🎭", "Дипфейки", "поддельные голос и видео уже в ходу"],
  ["🧠", "Манипуляция", "давление на эмоции, а не технический взлом"],
];
probs.forEach((b, i) => {
  const y = 1.75 + i * 1.72;
  card(s, 7.2, y, 5.5, 1.5, C.card);
  s.addShape(p.shapes.RECTANGLE, { x: 7.2, y, w: 0.1, h: 1.5, fill: { color: C.rose }, line: { width: 0 } });
  s.addText(b[0], { x: 7.45, y: y + 0.12, w: 1.0, h: 1.25, fontSize: 34, align: "center", valign: "middle" });
  s.addText(b[1], { x: 8.5, y: y + 0.22, w: 4.0, h: 0.5, fontSize: 21, bold: true, color: C.text, fontFace: HEAD });
  s.addText(b[2], { x: 8.5, y: y + 0.78, w: 4.05, h: 0.6, fontSize: 12.5, color: C.muted, fontFace: BODY, valign: "top" });
});
footer(s, 2);

/* ─────────────────────────── SLIDE 3 — ЧТО ЭТО ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Решение", "Что такое ScamGuard");
s.addText("Перешли подозрительное сообщение или ссылку — получи трезвый вердикт «развод или нет», объяснение и совет, что делать. Бесплатно и приватно.",
  { x: M, y: 1.8, w: 12.1, h: 0.8, fontSize: 17, color: C.text, fontFace: BODY, valign: "top" });
const vals = [
  ["🆓", "Бесплатно навсегда", "Открытый код под лицензией MIT. Никаких подписок.", C.teal],
  ["🔒", "Приватно", "Правила, ML и мультиязык работают локально — текст никуда не утекает.", C.emerald],
  ["🔍", "Прозрачно", "Код открыт и проверяем построчно. Для инструмента про доверие это обязательно.", C.teal],
  ["🌍", "Мультиязык", "EN, RU + ES/DE/FR/PT правилами, а ИИ-мозг понимает смысл на любом языке.", C.emerald],
];
vals.forEach((v, i) => {
  const x = M + (i % 2) * 6.15, y = 2.75 + Math.floor(i / 2) * 2.05;
  card(s, x, y, 5.85, 1.85, C.card);
  s.addShape(p.shapes.OVAL, { x: x + 0.3, y: y + 0.32, w: 0.95, h: 0.95, fill: { color: v[3] }, line: { width: 0 } });
  s.addText(v[0], { x: x + 0.3, y: y + 0.32, w: 0.95, h: 0.95, fontSize: 30, align: "center", valign: "middle" });
  s.addText(v[1], { x: x + 1.45, y: y + 0.3, w: 4.2, h: 0.5, fontSize: 18, bold: true, color: C.text, fontFace: HEAD });
  s.addText(v[2], { x: x + 1.45, y: y + 0.82, w: 4.25, h: 0.9, fontSize: 12.5, color: C.muted, fontFace: BODY, valign: "top", lineSpacingMultiple: 1.05 });
});
footer(s, 3);

/* ─────────────────────────── SLIDE 4 — АРХИТЕКТУРА ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Архитектура", "Многослойная защита: от правил до ИИ-мозга");
// вход
s.addText([
  { text: "ВХОД:   ", options: { color: C.teal, bold: true } },
  { text: "✍ текст      🖼 картинка (OCR)      🎤 голос (ASR)", options: { color: C.text } },
], { x: M, y: 1.72, w: 12.1, h: 0.5, fontSize: 14, fontFace: BODY, align: "center", valign: "middle", fill: { color: C.card }, line: { color: C.line, width: 1 } });
// пайплайн
const stages = [
  ["📋", "Правила и язык", ["словарь EN/RU", "мультиязык ES/DE/FR/PT", "нормализатор масок", "спам-приманки"], C.teal],
  ["🔗", "Ссылки и домены", ["двойники (paypa1)", "базы OpenPhish/URLhaus", "VirusTotal · возраст", "распутывание редиректов"], C.teal],
  ["🗂", "Данные и крипто", ["база жалоб сообщества", "репутация телефонов", "seed-фразы, дрейнеры", "крипто-раздачи"], C.teal],
  ["🤖", "ML-модель", ["TF-IDF + LogReg", "обучена на 5574 SMS", "ловит смысл, где", "правила слепы"], C.emerald],
  ["🧠", "ИИ-мозг", ["многоагентный", "Лингвист+Психолог", "+Контекст → Судья", "читает намерение"], C.gold],
];
const cw = 2.18, gap = 0.18, cy = 2.55, ch = 2.85;
const startX = (W - (stages.length * cw + (stages.length - 1) * gap)) / 2;
stages.forEach((st, i) => {
  const x = startX + i * (cw + gap);
  card(s, x, cy, cw, ch, C.card);
  s.addShape(p.shapes.RECTANGLE, { x, y: cy, w: cw, h: 0.09, fill: { color: st[3] }, line: { width: 0 } });
  s.addText(st[0], { x, y: cy + 0.2, w: cw, h: 0.6, fontSize: 26, align: "center" });
  s.addText(st[1], { x: x + 0.06, y: cy + 0.82, w: cw - 0.12, h: 0.4, fontSize: 12.5, bold: true, color: st[3] === C.gold ? C.gold : C.text, align: "center", fontFace: HEAD });
  s.addText(st[2].map(t => ({ text: t, options: { breakLine: true, fontSize: 9.5, color: C.muted } })),
    { x: x + 0.12, y: cy + 1.28, w: cw - 0.2, h: ch - 1.4, fontFace: BODY, align: "center", valign: "top", paraSpaceAfter: 3 });
  if (i < stages.length - 1) chev(s, x + cw + (gap - 0.3) / 2, cy + ch / 2 - 0.25, C.teal);
});
// вердикт
card(s, startX, 5.75, stages.length * cw + (stages.length - 1) * gap, 0.95, C.bg2);
s.addText([
  { text: "ВЕРДИКТ:        ", options: { color: C.teal, bold: true } },
  { text: "чисто 0–29", options: { color: C.emerald, bold: true } },
  { text: "            осторожно 30–59", options: { color: C.gold, bold: true } },
  { text: "            развод 60–100", options: { color: C.rose, bold: true } },
], { x: startX, y: 5.75, w: stages.length * cw + (stages.length - 1) * gap, h: 0.95, fontSize: 15, fontFace: BODY, align: "center", valign: "middle" });
footer(s, 4);

/* ─────────────────────────── SLIDE 5 — ИИ-МОЗГ ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Слой 5 · этап готов", "Многоагентный ИИ-мозг: совет специалистов");
// сообщение
card(s, M, 2.55, 2.3, 2.0, C.card2);
s.addText("✉", { x: M, y: 2.7, w: 2.3, h: 0.7, fontSize: 30, align: "center" });
s.addText("Сообщение", { x: M, y: 3.45, w: 2.3, h: 0.4, fontSize: 14, bold: true, color: C.text, align: "center", fontFace: HEAD });
s.addText("недоверенные данные", { x: M, y: 3.85, w: 2.3, h: 0.5, fontSize: 11, color: C.muted, align: "center", fontFace: BODY });
// специалисты
const specs = [
  ["🗣", "Лингвист", "манипуляции языком: срочность, давление, тон"],
  ["🧠", "Психолог", "рычаги психики: страх, жадность, авторитет, груминг"],
  ["🔍", "Контекст / личность", "кем себя выдаёт ↔ что просит; самозванство, нестыковка"],
];
specs.forEach((sp, i) => {
  const y = 1.75 + i * 1.32;
  card(s, 3.55, y, 4.5, 1.15, C.card);
  s.addShape(p.shapes.RECTANGLE, { x: 3.55, y, w: 0.1, h: 1.15, fill: { color: C.teal }, line: { width: 0 } });
  s.addText(sp[0], { x: 3.7, y, w: 0.85, h: 1.15, fontSize: 26, align: "center", valign: "middle" });
  s.addText(sp[1], { x: 4.6, y: y + 0.18, w: 3.35, h: 0.4, fontSize: 15, bold: true, color: C.text, fontFace: HEAD });
  s.addText(sp[2], { x: 4.6, y: y + 0.58, w: 3.4, h: 0.5, fontSize: 11, color: C.muted, fontFace: BODY, valign: "top" });
  chev(s, 8.15, y + 0.33, C.teal);
});
s.addText("3 специалиста · параллельно · Haiku", { x: 3.55, y: 5.62, w: 4.5, h: 0.3, fontSize: 11, color: C.teal, align: "center", italic: true, fontFace: BODY });
// судья
card(s, 8.7, 2.35, 4.05, 2.4, C.card2);
s.addShape(p.shapes.RECTANGLE, { x: 8.7, y: 2.35, w: 4.05, h: 0.1, fill: { color: C.gold }, line: { width: 0 } });
s.addText("⚖", { x: 8.7, y: 2.55, w: 4.05, h: 0.8, fontSize: 40, align: "center" });
s.addText("Судья-агрегатор", { x: 8.7, y: 3.4, w: 4.05, h: 0.4, fontSize: 18, bold: true, color: C.gold, align: "center", fontFace: HEAD });
s.addText("взвешивает 3 отчёта + читает сам · Opus 4.8", { x: 8.85, y: 3.85, w: 3.75, h: 0.7, fontSize: 12, color: C.muted, align: "center", fontFace: BODY, valign: "top" });
// итог-полоса
card(s, M, 5.95, 12.13, 0.95, C.bg2);
s.addText([
  { text: "Зачем ансамбль:  ", options: { color: C.teal, bold: true } },
  { text: "ловит смысловой развод без ключевых слов (pig-butchering, просьба в длинном письме) и ", options: { color: C.text } },
  { text: "сам распознаёт промпт-инъекцию", options: { color: C.gold, bold: true } },
  { text: " как признак атаки.", options: { color: C.text } },
], { x: M + 0.2, y: 5.95, w: 11.7, h: 0.95, fontSize: 13.5, fontFace: BODY, valign: "middle" });
footer(s, 5);

/* ─────────────────────────── SLIDE 6 — ТОЧНОСТЬ ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Доказательство", "Точность: честный тест на реальном датасете");
s.addChart(p.charts.BAR, [{ name: "Метрики", labels: ["Accuracy", "Precision", "Recall", "F1"], values: [98.7, 95.9, 94.0, 94.9] }], {
  x: M, y: 1.9, w: 7.2, h: 4.7, barDir: "col",
  chartColors: [C.teal, C.emerald, C.teal, C.emerald],
  chartArea: { fill: { color: C.bg } }, plotArea: { fill: { color: C.bg } },
  valAxisMinVal: 80, valAxisMaxVal: 100, valAxisHidden: true,
  catAxisLabelColor: C.text, catAxisLabelFontSize: 13, catAxisLabelFontFace: BODY,
  valGridLine: { style: "none" }, catGridLine: { style: "none" },
  showValue: true, dataLabelPosition: "outEnd", dataLabelColor: C.text, dataLabelFontSize: 15, dataLabelFontBold: true, dataLabelFormatCode: '0.0"%"',
  showLegend: false, showTitle: false, barGapWidthPct: 60,
});
const stats = [
  ["5 574", "размеченных сообщения (SMS Spam Collection, UCI)"],
  ["0.4%", "ложных тревог на легитимных сообщениях"],
  ["+ ИИ-мозг", "закрывает смысловой развод, что не видит ML"],
];
stats.forEach((st, i) => {
  const y = 1.95 + i * 1.52;
  card(s, 8.15, y, 4.55, 1.32, C.card);
  s.addText(st[0], { x: 8.35, y: y + 0.12, w: 4.2, h: 0.6, fontSize: 30, bold: true, color: C.teal, fontFace: MONO });
  s.addText(st[1], { x: 8.37, y: y + 0.74, w: 4.15, h: 0.5, fontSize: 12.5, color: C.muted, fontFace: BODY, valign: "top" });
});
footer(s, 6);

/* ─────────────────────────── SLIDE 7 — RED TEAM ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Red-team отчёт", "Атакующий бот против защиты: 0% обхода");
// большой стат
card(s, M, 1.9, 4.0, 4.6, C.card);
s.addText("0%", { x: M, y: 2.4, w: 4.0, h: 1.5, fontSize: 96, bold: true, color: C.teal, align: "center", fontFace: MONO });
s.addText("обход по всем\nвекторам атак", { x: M, y: 3.95, w: 4.0, h: 0.9, fontSize: 17, color: C.text, align: "center", fontFace: BODY });
s.addText("после Этапа 5 — все дыры закрыты", { x: M, y: 5.55, w: 4.0, h: 0.7, fontSize: 12, color: C.muted, align: "center", italic: true, fontFace: BODY, valign: "top" });
// вектора-пилюли
const vecs = ["Обфускация букв", "Домены-двойники", "Редиректы", "Жалобы + телефоны", "Крипто-скам", "Мультиязык", "Эмодзи / юникод", "Смысловой развод"];
vecs.forEach((v, i) => {
  const x = 4.95 + (i % 2) * 4.0, y = 1.9 + Math.floor(i / 2) * 0.74;
  card(s, x, y, 3.8, 0.6, C.bg2);
  s.addShape(p.shapes.OVAL, { x: x + 0.22, y: y + 0.22, w: 0.16, h: 0.16, fill: { color: C.emerald }, line: { width: 0 } });
  s.addText(v, { x: x + 0.6, y, w: 2.5, h: 0.6, fontSize: 12.5, color: C.text, valign: "middle", fontFace: BODY });
  s.addText("0%", { x: x + 3.0, y, w: 0.7, h: 0.6, fontSize: 13, bold: true, color: C.teal, align: "right", valign: "middle", fontFace: MONO });
});
// до/после
card(s, 4.95, 4.95, 7.78, 1.55, C.card);
s.addText("Прорыв Этапа 5 — смысловой развод без ключевых слов:", { x: 5.15, y: 5.05, w: 7.4, h: 0.4, fontSize: 13, bold: true, color: C.text, fontFace: HEAD });
s.addText([{ text: "ДО:  ", options: { color: C.muted, bold: true } }, { text: "25% обхода", options: { color: C.rose, bold: true } }],
  { x: 5.15, y: 5.55, w: 3.5, h: 0.5, fontSize: 18, fontFace: MONO, valign: "middle" });
chev(s, 8.5, 5.55, C.teal);
s.addText([{ text: "ПОСЛЕ:  ", options: { color: C.muted, bold: true } }, { text: "0% — поймано", options: { color: C.teal, bold: true } }],
  { x: 9.0, y: 5.55, w: 3.6, h: 0.5, fontSize: 18, fontFace: MONO, valign: "middle" });
s.addText("Промпт-инъекция тоже поймана (риск 98) · 0 ложных тревог на легите", { x: 5.15, y: 6.08, w: 7.4, h: 0.35, fontSize: 11.5, color: C.gold, italic: true, fontFace: BODY });
footer(s, 7);

/* ─────────────────────────── SLIDE 8 — КАК ИСПОЛЬЗОВАТЬ ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Применение", "Как это использовать");
// код-карта
card(s, M, 1.9, 7.0, 4.6, C.codebg);
s.addShape(p.shapes.RECTANGLE, { x: M, y: 1.9, w: 7.0, h: 0.45, fill: { color: C.card }, line: { width: 0 } });
["FB5577", "FBBF24", "34D399"].forEach((c, i) => s.addShape(p.shapes.OVAL, { x: M + 0.2 + i * 0.28, y: 2.05, w: 0.15, h: 0.15, fill: { color: c }, line: { width: 0 } }));
s.addText("python — встроить за 5 минут", { x: M + 1.3, y: 1.9, w: 5.5, h: 0.45, fontSize: 11, color: C.muted, valign: "middle", fontFace: MONO });
s.addText([
  { text: "import ", options: { color: C.rose } }, { text: "scamguard ", options: { color: C.text } }, { text: "as ", options: { color: C.rose } }, { text: "S\n", options: { color: C.text } },
  { text: "\n# быстрый разбор (правила + ML, локально)\n", options: { color: C.muted } },
  { text: "score, verdict, emoji, reasons = S.", options: { color: C.text } }, { text: "analyze", options: { color: C.teal } }, { text: "(text)\n", options: { color: C.text } },
  { text: "\n# глубокий разбор + многоагентный ИИ-мозг\n", options: { color: C.muted } },
  { text: "score, verdict, emoji, reasons = S.", options: { color: C.text } }, { text: "deep_analyze", options: { color: C.teal } }, { text: "(text)\n", options: { color: C.text } },
  { text: "\n>>> ", options: { color: C.muted } }, { text: "88   ", options: { color: C.gold } }, { text: "'СКОРЕЕ ВСЕГО РАЗВОД'", options: { color: C.rose } },
], { x: M + 0.3, y: 2.6, w: 6.5, h: 3.7, fontSize: 13.5, fontFace: MONO, valign: "top", lineSpacingMultiple: 1.08 });
// способы
const ways = [
  ["📦", "Как библиотека", "import scamguard — встраивается в почту, мессенджер, антифрод. Готово сейчас.", C.emerald],
  ["💬", "Telegram-бот", "Переслал сообщение боту → вердикт + совет. Следующий шаг.", C.gold],
  ["🧩", "Браузер-расширение", "Проверка прямо на странице. В планах.", C.teal],
];
ways.forEach((w_, i) => {
  const y = 1.9 + i * 1.57;
  card(s, 7.9, y, 4.83, 1.4, C.card);
  s.addShape(p.shapes.RECTANGLE, { x: 7.9, y, w: 0.1, h: 1.4, fill: { color: w_[3] }, line: { width: 0 } });
  s.addText(w_[0], { x: 8.05, y, w: 0.9, h: 1.4, fontSize: 28, align: "center", valign: "middle" });
  s.addText(w_[1], { x: 9.0, y: y + 0.18, w: 3.6, h: 0.4, fontSize: 15.5, bold: true, color: C.text, fontFace: HEAD });
  s.addText(w_[2], { x: 9.0, y: y + 0.58, w: 3.65, h: 0.75, fontSize: 11.5, color: C.muted, fontFace: BODY, valign: "top", lineSpacingMultiple: 1.05 });
});
footer(s, 8);

/* ─────────────────────────── SLIDE 9 — ЧТО ДАЁТ ЛЮДЯМ ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "Ценность", "Что это даёт живым людям");
s.addText("Главное — ловит «умный» развод, который обманывает даже осторожных: там нет ссылок и стоп-слов, только манипуляция.",
  { x: M, y: 1.8, w: 12.1, h: 0.6, fontSize: 16, color: C.text, fontFace: BODY, valign: "top" });
const scen = [
  ["💔", "Romance scam", "«Любимый» из переписки: «застрял в поездке, переведи $300 через Western Union»", "80", "romance"],
  ["👔", "CEO / BEC фрод", "«Директор»: «срочно оплати новому партнёру, реквизиты пришлю, только между нами»", "88", "impersonation"],
  ["📈", "Pig-butchering", "«Друг»: «поднял $500 до $4000 за месяц на трейдинге, могу показать, без напряга»", "78", "crypto"],
];
scen.forEach((sc, i) => {
  const x = M + i * 4.05;
  card(s, x, 2.65, 3.85, 3.55, C.card);
  s.addShape(p.shapes.RECTANGLE, { x, y: 2.65, w: 3.85, h: 0.1, fill: { color: C.rose }, line: { width: 0 } });
  s.addText(sc[0], { x, y: 2.95, w: 3.85, h: 0.9, fontSize: 44, align: "center" });
  s.addText(sc[1], { x: x + 0.2, y: 3.95, w: 3.45, h: 0.4, fontSize: 17, bold: true, color: C.text, align: "center", fontFace: HEAD });
  s.addText(sc[2], { x: x + 0.25, y: 4.4, w: 3.35, h: 1.05, fontSize: 12, color: C.muted, italic: true, align: "center", fontFace: BODY, valign: "top" });
  s.addShape(p.shapes.RECTANGLE, { x: x + 0.2, y: 5.5, w: 3.45, h: 0.55, fill: { color: C.bg2 }, line: { color: C.rose, width: 1 } });
  s.addText([{ text: "риск ", options: { color: C.text } }, { text: sc[3], options: { color: C.rose, bold: true } }, { text: `  ·  ${sc[4]}`, options: { color: C.muted } }],
    { x: x + 0.2, y: 5.5, w: 3.45, h: 0.55, fontSize: 13.5, align: "center", valign: "middle", fontFace: BODY });
});
footer(s, 9);

/* ─────────────────────────── SLIDE 10 — ДОРОЖНАЯ КАРТА ─────────────────────────── */
s = p.addSlide(); bg(s);
head(s, "План", "Дорожная карта");
const road = [
  ["✅", "Детект-ядро", "9 слоёв правил/ML + многоагентный ИИ-мозг. Точность 98.7%, red-team 0%.", "ГОТОВО", C.emerald],
  ["▶", "Telegram-бот", "Интерфейс для всех: переслал → вердикт. Превращает движок в живой сервис.", "СЛЕДУЮЩИЙ", C.gold],
  ["⏳", "Браузер-расширение", "Проверка ссылок и текста прямо на веб-странице.", "В ПЛАНАХ", C.teal],
  ["⏳", "Публикация на GitHub", "Открытый репозиторий MIT, README с метриками. Всё упаковано.", "В ПЛАНАХ", C.teal],
];
// линия таймлайна
s.addShape(p.shapes.RECTANGLE, { x: 1.05, y: 2.1, w: 0.04, h: 4.2, fill: { color: C.line }, line: { width: 0 } });
road.forEach((r, i) => {
  const y = 2.0 + i * 1.12;
  s.addShape(p.shapes.OVAL, { x: 0.78, y: y + 0.12, w: 0.55, h: 0.55, fill: { color: C.bg2 }, line: { color: r[4], width: 2 } });
  s.addText(r[0], { x: 0.78, y: y + 0.12, w: 0.55, h: 0.55, fontSize: 18, align: "center", valign: "middle" });
  card(s, 1.7, y, 9.3, 0.92, C.card);
  s.addText(r[1], { x: 1.95, y: y + 0.12, w: 5.0, h: 0.4, fontSize: 17, bold: true, color: C.text, fontFace: HEAD });
  s.addText(r[2], { x: 1.95, y: y + 0.5, w: 8.7, h: 0.38, fontSize: 12, color: C.muted, fontFace: BODY, valign: "top" });
  s.addShape(p.shapes.RECTANGLE, { x: 11.2, y: y + 0.26, w: 1.5, h: 0.4, fill: { color: C.bg2 }, line: { color: r[4], width: 1 } });
  s.addText(r[3], { x: 11.2, y: y + 0.26, w: 1.5, h: 0.4, fontSize: 10, bold: true, color: r[4], align: "center", valign: "middle", fontFace: HEAD });
});
footer(s, 10);

/* ─────────────────────────── SLIDE 11 — ФИНАЛ ─────────────────────────── */
s = p.addSlide(); bg(s);
s.addShape(p.shapes.OVAL, { x: -1.8, y: 3.3, w: 6.5, h: 6.5, fill: { color: C.card, transparency: 45 }, line: { width: 0 } });
s.addShape(p.shapes.OVAL, { x: 9.6, y: -2.2, w: 6.0, h: 6.0, fill: { color: C.teal, transparency: 82 }, line: { width: 0 } });
s.addShape(p.shapes.OVAL, { x: 5.95, y: 1.0, w: 1.4, h: 1.4, fill: { color: C.teal, transparency: 76 }, line: { width: 0 } });
s.addText("🛡", { x: 5.5, y: 0.9, w: 2.3, h: 1.6, fontSize: 70, align: "center" });
s.addText("Защита, которую можно дать маме", { x: 1, y: 2.5, w: 11.3, h: 1.0, fontSize: 40, bold: true, color: C.text, align: "center", fontFace: HEAD });
s.addText("Холодная трезвая голова против эмоционального давления мошенника — бесплатно, приватно, открыто.",
  { x: 1.8, y: 3.7, w: 9.7, h: 0.7, fontSize: 16, color: C.muted, align: "center", italic: true, fontFace: BODY });
const fin = [["11", "слоёв защиты"], ["98.7%", "точность"], ["0%", "обход red-team"], ["MIT", "open source"]];
fin.forEach((b, i) => {
  const x = 2.35 + i * 2.2;
  s.addText(b[0], { x, y: 4.7, w: 2.0, h: 0.6, fontSize: 30, bold: true, color: C.teal, align: "center", fontFace: MONO });
  s.addText(b[1], { x, y: 5.32, w: 2.0, h: 0.35, fontSize: 12, color: C.muted, align: "center", fontFace: BODY });
});
s.addText("github.com/…/scamguard  ·  Maxat Zhaksylyk  ·  maxzhaksylyk@gmail.com  ·  2026", { x: 1, y: 6.4, w: 11.3, h: 0.4, fontSize: 13, color: C.teal, align: "center", fontFace: MONO });
footer(s, 11);

p.writeFile({ fileName: "ScamGuard_Presentation.pptx" }).then(f => console.log("OK:", f));
