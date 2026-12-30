import { escapeHtml, formatInline, renderGuideSectionHtml } from "./renderer.js";

function renderWorksheetModeHtml(worksheet, issue, includeAnswers) {
  return `
    <div class="ws-sheet">
      <div class="ws-header">
        <div>
          <div class="ws-brand-tag">PRISM · CLASSROOM WORKSHEET (${escapeHtml(issue.vol)})</div>
          <h1 class="ws-title">${escapeHtml(worksheet.title)}</h1>
          <p class="ws-subtitle">${escapeHtml(worksheet.subtitle)} · ${escapeHtml(worksheet.duration)}</p>
        </div>
        <div class="ws-student-box">
          학년 ______ 반 ______ 번호 ______ 이름 ________________
        </div>
      </div>

      <div class="ws-reading-box">
        <strong>[읽기 핵심 요약]</strong>
        ${worksheet.readingSummary.map((p) => `<p>${escapeHtml(p)}</p>`).join("")}
      </div>

      <div class="ws-figure-grid">
        ${worksheet.figures
          .map(
            (fig) => `
          <figure class="print-figure">
            <img src="${escapeHtml(fig.src)}" alt="${escapeHtml(fig.caption)}" />
            <figcaption>${escapeHtml(fig.caption)}</figcaption>
          </figure>`
          )
          .join("")}
      </div>

      ${worksheet.fillActivities
        .map(
          (act) => `
        <section class="ws-activity">
          <h3>${escapeHtml(act.title)}</h3>
          <p style="margin:0 0 8px; font-size:9.8pt;">${escapeHtml(act.prompt)}</p>
          ${act.blanks.map((b) => `<div class="ws-blank-line">${escapeHtml(b)}</div>`).join("")}
        </section>`
        )
        .join("")}

      ${worksheet.problems
        .map(
          (prob) => `
        <section class="ws-problem">
          <h4>${escapeHtml(prob.level)}</h4>
          <div style="font-size:9.8pt;">${escapeHtml(prob.question)}</div>
          <div class="ws-answer-space"></div>
        </section>`
        )
        .join("")}

      ${
        includeAnswers
          ? `
        <section class="ws-answer-sheet page-break-before">
          <div class="ws-brand-tag">TEACHER ANSWER KEY · 교사용 정답 및 해설</div>
          <h2 style="margin:4px 0 12px; font-size:14pt;">${escapeHtml(worksheet.title)} — 정답·해설</h2>
          ${worksheet.fillActivities
            .map(
              (act) => `
            <div class="ws-answer-item">
              <strong>${escapeHtml(act.title)} 정답:</strong> ${escapeHtml(act.answer)}
            </div>`
            )
            .join("")}
          ${worksheet.problems
            .map(
              (prob) => `
            <div class="ws-answer-item">
              <strong>${escapeHtml(prob.level)} 정답:</strong> ${escapeHtml(prob.answer)}<br/>
              <span>${escapeHtml(prob.solution)}</span>
            </div>`
            )
            .join("")}
        </section>`
          : ""
      }
    </div>
  `;
}

function renderMagazineEditionHtml(issue, coverStory, guide, includeGuide) {
  const storyHtml = coverStory.chapters
    .map(
      (ch) => `
      <section style="margin-bottom:14px; border-top:1px solid #D8D2C5; padding-top:10px;">
        <div style="font-family:var(--font-mono); font-size:8.5pt; color:#0E6BA8; font-weight:700;">${escapeHtml(ch.num)}</div>
        <h3 style="margin:2px 0 6px; font-size:12.5pt;">${escapeHtml(ch.title)}</h3>
        ${ch.blocks
          .map((b) => {
            if (b.type === "p") return `<p style="margin:0 0 7px; font-size:9.8pt;">${formatInline(b.text)}</p>`;
            if (b.type === "math") return `<div class="story-math">${escapeHtml(b.latex)}</div>`;
            if (b.type === "callout")
              return `<div class="ws-reading-box"><strong>${escapeHtml(b.title)}:</strong> ${formatInline(b.text)}</div>`;
            if (b.type === "figure")
              return `<figure class="print-figure"><img src="${escapeHtml(b.src)}" alt="${escapeHtml(b.caption)}" /><figcaption>${escapeHtml(b.caption)}</figcaption></figure>`;
            return "";
          })
          .join("")}
      </section>`
    )
    .join("");

  const radarHtml = issue.radar
    .map(
      (r) => `
      <div class="ws-activity">
        <div style="font-family:var(--font-mono); font-size:8.5pt; color:#D94E28; font-weight:700;">${escapeHtml(r.sourceCode)} · ${escapeHtml(r.reliability)}</div>
        <h3>${escapeHtml(r.title)}</h3>
        <figure class="print-figure"><img src="${escapeHtml(r.figure)}" alt="${escapeHtml(r.title)}" /><figcaption>${escapeHtml(r.figureCaption)}</figcaption></figure>
        <p style="font-size:9.5pt; margin:6px 0;">${escapeHtml(r.paragraphs[0])}</p>
        <div class="story-math">${escapeHtml(r.keyFormula)}</div>
      </div>`
    )
    .join("");

  const guideMergeHtml = includeGuide
    ? `
      <section class="page-break-before">
        <div class="ws-header">
          <div>
            <div class="ws-brand-tag">COMPANION GUIDE · 별책 교사용 지도서 합본</div>
            <h2 class="ws-title">${escapeHtml(guide.title)}</h2>
            <p class="ws-subtitle">${escapeHtml(guide.subtitle)}</p>
          </div>
        </div>
        ${guide.sections
          .map(
            (sec) => `
          <div class="ws-activity" style="break-inside:auto; page-break-inside:auto;">
            ${renderGuideSectionHtml(sec)}
          </div>`
          )
          .join("")}
      </section>`
    : "";

  return `
    <div class="ws-sheet">
      <div class="ws-header">
        <div>
          <div class="ws-brand-tag">PRISM ${escapeHtml(issue.vol)} · PRINT EDITION (${escapeHtml(issue.dateLabel)})</div>
          <h1 class="ws-title">${escapeHtml(coverStory.title.replace("\n", " "))}</h1>
          <p class="ws-subtitle">${escapeHtml(coverStory.subtitle)}</p>
        </div>
      </div>

      <figure class="print-figure" style="margin-bottom:14px;">
        <img src="${escapeHtml(coverStory.heroImage)}" alt="커버 스토리 개념 일러스트" />
        <figcaption>${escapeHtml(coverStory.heroCaption)}</figcaption>
      </figure>

      ${storyHtml}

      <section class="page-break-before">
        <div class="ws-brand-tag">MATH RADAR · 이달의 수리 레이더</div>
        <h2 style="margin:4px 0 10px; font-size:13.5pt;">주간 수집 이슈 브리핑 3선</h2>
        ${radarHtml}
      </section>

      ${guideMergeHtml}
    </div>
  `;
}

export function renderPrintStudio(container, state) {
  const { printMode, includeAnswers, includeGuide, issue, coverStory, guide, worksheet } = state;

  const sheetHtml =
    printMode === "worksheet"
      ? renderWorksheetModeHtml(worksheet, issue, includeAnswers)
      : renderMagazineEditionHtml(issue, coverStory, guide, includeGuide);

  container.innerHTML = `
    <div class="print-toolbar">
      <div class="print-toolbar-top">
        <div>
          <div class="section-kicker">DUAL PDF STUDIO · A4 인쇄 및 PDF 저장</div>
          <h2 style="margin:0.15rem 0 0; font-family:var(--font-serif); font-size:1.3rem;">원하는 목적의 PDF 템플릿을 선택하세요</h2>
        </div>
        <div style="display:flex; gap:0.5rem; flex-wrap:wrap;">
          <button type="button" class="btn-action" id="btn-print-back">← 매거진으로 돌아가기</button>
          <button type="button" class="btn-action btn-print" id="btn-trigger-print">🖨️ PDF로 저장 / 인쇄 실행</button>
        </div>
      </div>

      <div class="print-options-row">
        <div class="print-mode-tabs">
          <button type="button" class="print-mode-btn ${printMode === "worksheet" ? "is-active" : ""}" data-print-mode="worksheet">
            모드 A · 학생용 탐구 활동지 (2~4쪽)
          </button>
          <button type="button" class="print-mode-btn ${printMode === "magazine" ? "is-active" : ""}" data-print-mode="magazine">
            모드 B · 매거진 프린트 에디션 (교사 독서·필기용)
          </button>
        </div>

        <div>
          ${
            printMode === "worksheet"
              ? `
            <label class="print-checkbox">
              <input type="checkbox" id="chk-include-answers" ${includeAnswers ? "checked" : ""} />
              교사용 정답 및 해설 페이지 포함 (체크 해제 시 학생 배포용)
            </label>`
              : `
            <label class="print-checkbox">
              <input type="checkbox" id="chk-include-guide" ${includeGuide ? "checked" : ""} />
              별책 교사용 지도서(경계선·손풀이·코드) 합본 인쇄
            </label>`
          }
        </div>
      </div>
    </div>

    <div id="print-sheet-preview" class="print-sheet-preview">
      ${sheetHtml}
    </div>
  `;
}
