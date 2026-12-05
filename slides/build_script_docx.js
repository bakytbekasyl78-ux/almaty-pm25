// Word version of the defence script: slides/SCRIPT.md -> slides/Defence_Script.docx
// Each speaker's part starts on a new page; [click] cues are highlighted so they are easy to see while rehearsing.
// Run: node slides/build_script_docx.js
const fs = require("fs");
const path = require("path");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, AlignmentType, PageBreak, Footer, PageNumber } = require("docx");

const md = fs.readFileSync(path.join(__dirname, "SCRIPT.md"), "utf8");
const AMBER = "B7791F", INK = "1F2937", MUTED = "6B7280", FONT = "Calibri";

// inline markdown -> runs: **bold**, *italic*, `code`, [click] cue
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*\[click\]\*\*|\[click\]|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  const push = (t, o = {}) => t && out.push(new TextRun({ text: t, font: FONT, size: 23, color: INK, ...base, ...o }));
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index));
    const t = m[0];
    if (t.includes("[click]")) out.push(new TextRun({ text: " ▶ click ", font: FONT, size: 18, bold: true, color: "FFFFFF", shading: { type: ShadingType.CLEAR, fill: AMBER, color: "auto" } }), new TextRun({ text: " ", size: 23 }));
    else if (t.startsWith("**")) push(t.slice(2, -2), { bold: true });
    else if (t.startsWith("`")) push(t.slice(1, -1), { font: "Courier New", size: 21 });
    else push(t.slice(1, -1), { italics: true, color: MUTED });
    last = re.lastIndex;
  }
  push(text.slice(last));
  return out;
}

const children = [];
const p = (text, opt = {}) => children.push(new Paragraph({ children: runs(text, opt.run || {}), spacing: { after: 120, line: 300 }, ...opt.para }));

const lines = md.split("\n");
let i = 0, firstSpeaker = true;
// title
children.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: "Almaty Air — Defence Script", font: FONT, size: 44, bold: true, color: INK })], spacing: { after: 80 } }));
children.push(new Paragraph({ children: [new TextRun({ text: "SDS 311 Final Project · three speakers · 10 minutes", font: FONT, size: 24, color: MUTED })], spacing: { after: 240 } }));

while (i < lines.length) {
  let line = lines[i];
  if (line.startsWith("# ")) { i++; continue; }                         // the md title is replaced by ours
  if (line.startsWith("|")) {                                          // speaker table
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) { if (!/^\|[-| ]+\|$/.test(lines[i])) rows.push(lines[i].split("|").slice(1, -1).map((c) => c.trim())); i++; }
    const widths = [1700, 1100, 3600, 2626];
    children.push(new Table({
      width: { size: 9026, type: WidthType.DXA }, columnWidths: widths,
      rows: rows.map((r, ri) => new TableRow({ children: r.map((c, ci) => new TableCell({
        width: { size: widths[ci], type: WidthType.DXA },
        shading: ri === 0 ? { type: ShadingType.CLEAR, fill: "F3E7D3", color: "auto" } : undefined,
        margins: { top: 80, bottom: 80, left: 120, right: 120 },
        children: [new Paragraph({ children: runs(c, ri === 0 ? { bold: true } : {}) })] })) })),
    }));
    children.push(new Paragraph({ children: [], spacing: { after: 120 } }));
    continue;
  }
  if (line.startsWith("## ")) {                                        // speaker part: new page
    if (!firstSpeaker) children.push(new Paragraph({ children: [new PageBreak()] }));
    firstSpeaker = false;
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: line.slice(3), font: FONT, size: 32, bold: true, color: AMBER })], spacing: { before: 240, after: 160 }, keepNext: true }));
    i++; continue;
  }
  const slide = line.match(/^\*\*(\d+) · ([^*]+)\*\*(?: — \*(.+)\*)?(.*)$/);
  if (slide) {                                                         // "**3 · PM2.5** — *message.*"
    const [, num, name, msg, rest] = slide;
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, keepNext: true, spacing: { before: 220, after: 60 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "E5E7EB", space: 2 } },
      children: [new TextRun({ text: `Slide ${num} · ${name.trim()}`, font: FONT, size: 26, bold: true, color: INK }),
        ...(msg ? [new TextRun({ text: `   — ${msg}`, font: FONT, size: 22, italics: true, color: MUTED })] : [])] }));
    if (rest && rest.trim()) p(rest.trim(), { run: { italics: true, color: MUTED } });
    i++;
    const body = [];
    while (i < lines.length && lines[i].trim() && !/^\*\*\d+ · /.test(lines[i]) && !lines[i].startsWith("---") && !lines[i].startsWith("#")) { body.push(lines[i].trim()); i++; }
    if (body.length) p(body.join(" "));
    continue;
  }
  if (line.startsWith("---") || !line.trim()) { i++; continue; }
  const para = [];
  while (i < lines.length && lines[i].trim() && !lines[i].startsWith("|") && !lines[i].startsWith("#") && !lines[i].startsWith("---") && !/^\*\*\d+ · /.test(lines[i])) { para.push(lines[i].trim()); i++; }
  p(para.join(" "), { run: { size: 21, color: MUTED } });
}

const doc = new Document({
  creator: "SDS 311 team", title: "Almaty Air — Defence Script",
  styles: {
    default: { document: { run: { font: FONT, size: 23 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 44, bold: true }, paragraph: { spacing: { before: 0, after: 80 } } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 32, bold: true, color: AMBER }, paragraph: { spacing: { before: 240, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 26, bold: true }, paragraph: { spacing: { before: 220, after: 60 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18, color: MUTED })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(path.join(__dirname, "Defence_Script.docx"), buf); console.log("slides/Defence_Script.docx"); });
