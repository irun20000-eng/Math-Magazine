export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function formatInline(value) {
  return escapeHtml(value).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
}

function renderStoryBlock(block) {
  if (block.type === "p") {
    return `<p>${formatInline(block.text)}</p>`;
  }
  if (block.type === "math") {
    return `<div class="story-math">${escapeHtml(block.latex)}</div>`;
  }
  if (block.type === "callout") {
    return `
      <div class="callout-box">
        <strong>${escapeHtml(block.title)}</strong>
        <div>${formatInline(block.text)}</div>
      </div>`;
  }
  if (block.type === "figure") {
    return `
      <figure class="figure-box">
        <img src="${escapeHtml(block.src)}" alt="${escapeHtml(block.caption)}" loading="lazy" />
        <figcaption class="figure-caption">${escapeHtml(block.caption)}</figcaption>
      </figure>`;
  }
  return "";
}

export function renderMagazineView(container, issue, coverStory) {
  const coverHtml = `
    <section id="sec-cover" class="mag-section">
      <div class="cover-spread">
        <article class="cover-poster">
          <img class="cover-bg" src="${escapeHtml(issue.cover.image)}" alt="PRISM ${escapeHtml(issue.vol)} 표지 일러스트" />
          <div class="cover-top">
            <div class="cover-kicker">${escapeHtml(issue.cover.kicker)}</div>
            <h1 class="cover-masthead">${escapeHtml(issue.cover.masthead)}</h1>
            <div class="cover-meta-line">${escapeHtml(issue.vol)} · ${escapeHtml(issue.dateLabel)}</div>
          </div>
          <div class="cover-bottom">
            <h2 class="cover-headline">${escapeHtml(issue.cover.headline)}</h2>
            <p class="cover-deck">${escapeHtml(issue.cover.deck)}</p>
            <div class="cover-badges">
              ${issue.cover.badges.map((b) => `<span class="cover-badge">${escapeHtml(b)}</span>`).join("")}
            </div>
          </div>
        </article>

        <div class="contents-panel">
          <div class="editorial-note">
            <div class="editorial-eyebrow">
              <span class="toc-heading" style="margin:0;">EDITOR'S NOTE · 편집장의 글</span>
              <span class="editorial-source-meta">${escapeHtml(issue.sourceMeta)}</span>
            </div>
            <h2>${escapeHtml(issue.editorialNote.title)}</h2>
            <p class="editorial-lead">${escapeHtml(issue.editorialNote.lead)}</p>
            ${issue.editorialNote.paragraphs.map((p) => `<p>${escapeHtml(p)}</p>`).join("")}
          </div>

          <div>
            <div class="toc-heading">CONTENTS · 이번 호 목차</div>
            <div class="toc-list">
              ${issue.toc
                .map(
                  (item) => `
                <a class="toc-item" href="#sec-${escapeHtml(item.sectionId)}">
                  <span class="toc-num">${escapeHtml(item.num)}</span>
                  <div>
                    <div class="toc-title">${escapeHtml(item.title)}</div>
                    <div class="toc-desc">${escapeHtml(item.desc)}</div>
                  </div>
                  <span class="toc-meta">${escapeHtml(item.meta)}</span>
                </a>`
                )
                .join("")}
            </div>
          </div>
        </div>
      </div>
    </section>
  `;

  const radarHtml = `
    <section id="sec-radar" class="mag-section">
      <div class="section-header">
        <div>
          <div class="section-kicker">SECTION 01 · INFOGRAPHIC BRIEFING</div>
          <h2 class="section-title">Math Radar · 이달의 수리 레이더 3선</h2>
        </div>
        <span class="pill">주간 수집본 핵심 브리핑</span>
      </div>

      <div class="radar-stack">
        ${issue.radar
          .map(
            (card) => `
          <article class="radar-card" id="${escapeHtml(card.id)}">
            <div class="meta-pill-row">
              <span class="pill pill-code">${escapeHtml(card.sourceCode)}</span>
              <span class="pill">${escapeHtml(card.date)} · ${escapeHtml(card.sourceName)}</span>
              <span class="pill ${card.reliabilityTone === "warn" ? "pill-warn" : "pill-safe"}">${escapeHtml(card.reliability)}</span>
              ${card.subjects.map((s) => `<span class="pill">${escapeHtml(s)}</span>`).join("")}
            </div>
            <h3>${escapeHtml(card.title)}</h3>
            <p class="radar-deck">${escapeHtml(card.deck)}</p>

            <figure class="figure-box">
              <img src="${escapeHtml(card.figure)}" alt="${escapeHtml(card.title)} 인포그래픽" loading="lazy" />
              <figcaption class="figure-caption">${escapeHtml(card.figureCaption)}</figcaption>
            </figure>

            <div class="prose">
              ${card.paragraphs.map((p) => `<p>${formatInline(p)}</p>`).join("")}
            </div>

            <div class="story-math">${escapeHtml(card.keyFormula)}</div>

            <div class="teacher-tip-box">
              <strong>교실 연결 메모 ·</strong> ${escapeHtml(card.teacherTip)}
            </div>
          </article>`
          )
          .join("")}
      </div>
    </section>
  `;

  const coverStoryHtml = `
    <section id="sec-cover-story" class="mag-section">
      <div class="section-header">
        <div>
          <div class="section-kicker">SECTION 02 · DEEP DIVE FEATURE</div>
          <h2 class="section-title">Cover Story · 메인 심층 특집</h2>
        </div>
        <div class="guide-link-row">
          <button type="button" class="guide-ref-btn" data-guide-ref="sec-1">🧭 교사용 지도서 전체 열기</button>
        </div>
      </div>

      <article class="cover-story-shell">
        <div class="story-header">
          <div class="meta-pill-row">
            <span class="pill pill-code">${escapeHtml(coverStory.sourceCode)}</span>
            <span class="pill">${escapeHtml(coverStory.date)} · ${escapeHtml(coverStory.sourceTitle)}</span>
          </div>
          <h2 class="story-title">${escapeHtml(coverStory.title)}</h2>
          <p class="story-subtitle">${escapeHtml(coverStory.subtitle)}</p>
        </div>

        <figure class="figure-box story-hero">
          <img src="${escapeHtml(coverStory.heroImage)}" alt="격자 기저 개념 일러스트" />
          <figcaption class="figure-caption">${escapeHtml(coverStory.heroCaption)}</figcaption>
        </figure>

        <div class="kpi-strip">
          ${coverStory.kpis
            .map(
              (k) => `
            <div class="kpi-card">
              <div class="kpi-label">${escapeHtml(k.label)}</div>
              <div class="kpi-value">${escapeHtml(k.value)}</div>
              <div class="kpi-note">${escapeHtml(k.note)}</div>
            </div>`
            )
            .join("")}
        </div>

        <div class="story-body prose">
          ${coverStory.chapters
            .map(
              (ch) => `
            <section class="story-chapter" id="chapter-${escapeHtml(ch.id)}">
              <div class="chapter-head">
                <div>
                  <div class="chapter-num">${escapeHtml(ch.num)}</div>
                  <h3 class="chapter-title">${escapeHtml(ch.title)}</h3>
                </div>
                <div class="guide-link-row">
                  ${(ch.guideLinks || [])
                    .map(
                      (gl) => `
                    <button type="button" class="guide-ref-btn" data-guide-ref="${escapeHtml(gl.refId)}">
                      [${escapeHtml(gl.label)}]
                    </button>`
                    )
                    .join("")}
                </div>
              </div>
              ${ch.blocks.map(renderStoryBlock).join("")}
            </section>`
            )
            .join("")}
        </div>
      </article>
    </section>
  `;

  const classroomHtml = `
    <section id="sec-classroom" class="mag-section">
      <div class="section-header">
        <div>
          <div class="section-kicker">SECTION 03 · CLASSROOM LENS</div>
          <h2 class="section-title">교실·수능 시선 단평</h2>
        </div>
        <div class="meta-pill-row">
          ${issue.classroomLens.sourceCodes.map((c) => `<span class="pill pill-code">${escapeHtml(c)}</span>`).join("")}
        </div>
      </div>

      <article class="lens-card">
        <div class="meta-pill-row">
          ${issue.classroomLens.badges.map((b) => `<span class="pill pill-safe">${escapeHtml(b)}</span>`).join("")}
        </div>
        <h3>${escapeHtml(issue.classroomLens.title)}</h3>
        <p class="radar-deck">${escapeHtml(issue.classroomLens.subtitle)}</p>
        <div class="prose">
          ${issue.classroomLens.paragraphs.map((p) => `<p>${formatInline(p)}</p>`).join("")}
        </div>
      </article>
    </section>
  `;

  const quizHtml = `
    <section id="sec-quiz" class="mag-section">
      <div class="section-header">
        <div>
          <div class="section-kicker">SECTION 04 · QUIZ LOUNGE</div>
          <h2 class="section-title">독자 개념 확인 퀴즈 (즉시 채점)</h2>
        </div>
        <button type="button" class="btn-small" id="btn-quiz-to-pdf">🖨️ 이 개념들로 학생 활동지(PDF) 만들기 →</button>
      </div>

      <div class="quiz-grid">
        ${issue.quiz
          .map(
            (q, qIdx) => `
          <article class="quiz-card" data-quiz-idx="${qIdx}" data-answer-idx="${q.answerIndex}">
            <h4>${escapeHtml(q.title)}</h4>
            <div>${escapeHtml(q.question)}</div>
            <div class="quiz-options">
              ${q.options
                .map(
                  (opt, oIdx) => `
                <button type="button" class="quiz-opt" data-opt-idx="${oIdx}">
                  ${oIdx + 1}. ${escapeHtml(opt)}
                </button>`
                )
                .join("")}
            </div>
            <div class="quiz-feedback" data-feedback>
              <strong>해설:</strong> ${escapeHtml(q.explanation)}
            </div>
          </article>`
          )
          .join("")}
      </div>
    </section>
  `;

  container.innerHTML = coverHtml + radarHtml + coverStoryHtml + classroomHtml + quizHtml;
}

export function renderArchiveView(container, catalog, activeSubject = "전체") {
  const allSubjects = ["전체"];
  for (const entry of catalog.archiveEntries) {
    for (const subj of entry.subjects) {
      if (!allSubjects.includes(subj)) allSubjects.push(subj);
    }
  }

  const filtered =
    activeSubject === "전체"
      ? catalog.archiveEntries
      : catalog.archiveEntries.filter((e) => e.subjects.includes(activeSubject));

  container.innerHTML = `
    <div class="section-header">
      <div>
        <div class="section-kicker">CURRICULUM ARCHIVE · 교과·단원별 색인</div>
        <h2 class="section-title">교육과정 단원별 매거진 아카이브</h2>
      </div>
      <span class="pill">총 ${filtered.length}편 수록</span>
    </div>

    <div class="filter-bar" role="group" aria-label="교과 필터">
      ${allSubjects
        .map(
          (subj) => `
        <button type="button" class="filter-chip ${subj === activeSubject ? "is-active" : ""}" data-subject="${escapeHtml(subj)}">
          ${escapeHtml(subj)}
        </button>`
        )
        .join("")}
    </div>

    <div class="archive-grid">
      ${filtered
        .map(
          (entry) => `
        <article class="archive-card">
          <div>
            <div class="meta-pill-row">
              <span class="pill pill-code">${escapeHtml(entry.vol)} · ${escapeHtml(entry.sourceCode)}</span>
              <span class="pill">${escapeHtml(entry.kind)}</span>
            </div>
            <h3>${escapeHtml(entry.title)}</h3>
            <p class="toc-desc"><strong>교과 연결:</strong> ${escapeHtml(entry.curriculumLink)}</p>
            <p class="toc-desc">${escapeHtml(entry.summary)}</p>
            <div class="meta-pill-row" style="margin-top:0.65rem;">
              ${entry.subjects.map((s) => `<span class="pill">${escapeHtml(s)}</span>`).join("")}
            </div>
          </div>
          <div class="archive-actions">
            <button type="button" class="btn-small" data-goto-section="${escapeHtml(entry.targetSection)}" data-issue-id="${escapeHtml(entry.issueId)}">본편 읽기 →</button>
            ${entry.hasGuide ? `<button type="button" class="btn-small" data-goto-guide="sec-1" data-issue-id="${escapeHtml(entry.issueId)}">지도서 보기</button>` : ""}
            ${entry.hasWorksheet ? `<button type="button" class="btn-small" data-goto-pdf="worksheet" data-issue-id="${escapeHtml(entry.issueId)}">PDF 활동지</button>` : ""}
          </div>
        </article>`
        )
        .join("")}
    </div>

    <div class="guide-section-card" style="margin-top:2rem;">
      <div class="section-kicker">ISSUE SHELF · 권호 서가</div>
      <h3 style="margin:0.25rem 0 0.85rem;">발행 권호 목록</h3>
      <div class="toc-list">
        ${catalog.issues
          .map(
            (iss) => `
          <div class="toc-item">
            <span class="toc-num">${escapeHtml(iss.vol)}</span>
            <div>
              <div class="toc-title">${escapeHtml(iss.title)}</div>
              <div class="toc-desc">${escapeHtml(iss.subtitle)}</div>
            </div>
            ${
              iss.status === "published"
                ? `<button type="button" class="btn-small" data-open-issue="${escapeHtml(iss.id)}">발행 완료 · ${escapeHtml(iss.date)} 열기</button>`
                : `<span class="pill pill-warn">${escapeHtml(iss.date)}</span>`
            }
          </div>`
          )
          .join("")}
      </div>
    </div>
  `;
}

export function renderGuideSectionHtml(sec) {
  let inner = `
    <div class="meta-pill-row">
      <span class="pill pill-code">${escapeHtml(sec.badge)}</span>
    </div>
    <h3 style="font-family:var(--font-serif); margin:0.2rem 0 0.4rem;">${escapeHtml(sec.title)}</h3>
    <p class="toc-desc" style="font-size:0.95rem; margin-bottom:1rem;">${escapeHtml(sec.intro)}</p>
  `;

  if (sec.boundaryTable) {
    inner += `
      <div style="overflow-x:auto;">
        <table class="boundary-table">
          <thead>
            <tr>
              <th>주제 영역</th>
              <th>고교 교육과정 (직접 증명)</th>
              <th>대학·전공 수학 (참고 경계)</th>
              <th>교사 수업 컷라인</th>
            </tr>
          </thead>
          <tbody>
            ${sec.boundaryTable
              .map(
                (row) => `
              <tr>
                <td><strong>${escapeHtml(row.topic)}</strong></td>
                <td>${escapeHtml(row.highSchool)}</td>
                <td>${escapeHtml(row.university)}</td>
                <td>${escapeHtml(row.teachingCut)}</td>
              </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>`;
  }

  if (sec.steps) {
    inner += sec.steps
      .map(
        (st) => `
      <div class="guide-step-card">
        <strong>${escapeHtml(st.label)}</strong>
        <p style="margin:0.45rem 0 0.5rem;">${escapeHtml(st.detail)}</p>
        <div class="story-math">${escapeHtml(st.latex)}</div>
      </div>`
      )
      .join("");
  }

  if (sec.openerScript) {
    inner += `
      <div class="guide-step-card">
        <strong>수업 도입 5분 발문 시나리오</strong>
        ${sec.openerScript.map((line) => `<p style="margin:0.45rem 0 0;">${escapeHtml(line)}</p>`).join("")}
      </div>`;
  }

  if (sec.faqs) {
    inner += sec.faqs
      .map(
        (f) => `
      <details class="faq-item" open>
        <summary>${escapeHtml(f.q)}</summary>
        <p style="margin:0.55rem 0 0; color:var(--ink-soft);">${escapeHtml(f.a)}</p>
      </details>`
      )
      .join("");
  }

  if (sec.rubric) {
    inner += `
      <div class="guide-step-card">
        <strong>3단계 세특·탐구 루브릭</strong>
        ${sec.rubric
          .map(
            (r) => `<p style="margin:0.45rem 0 0;"><strong>${escapeHtml(r.stage)}:</strong> ${escapeHtml(r.goal)}</p>`
          )
          .join("")}
      </div>`;
  }

  if (sec.pythonCode) {
    inner += `
      <div class="code-block-wrap">
        <div class="code-block-head">
          <span>Python 검증 시뮬레이션 (NumPy)</span>
          <button type="button" class="btn-small" data-copy-target="py">📋 코드 복사</button>
        </div>
        <pre data-code-id="py">${escapeHtml(sec.pythonCode)}</pre>
      </div>`;
  }

  if (sec.geogebraScript) {
    inner += `
      <div class="code-block-wrap">
        <div class="code-block-head">
          <span>GeoGebra 클래식 시각화 명령어</span>
          <button type="button" class="btn-small" data-copy-target="ggb">📋 스크립트 복사</button>
        </div>
        <pre data-code-id="ggb">${escapeHtml(sec.geogebraScript)}</pre>
      </div>`;
  }

  return inner;
}

export function renderGuideView(container, guide) {
  container.innerHTML = `
    <div class="section-header">
      <div>
        <div class="section-kicker">COMPANION GUIDE · 별책 교사용 해설서</div>
        <h2 class="section-title">${escapeHtml(guide.title)}</h2>
        <p class="radar-deck" style="margin:0.35rem 0 0;">${escapeHtml(guide.subtitle)}</p>
      </div>
      <button type="button" class="btn-small" id="btn-guide-to-pdf">🖨️ 지도서 합본 PDF 인쇄 →</button>
    </div>

    <div class="guide-stack">
      ${guide.sections
        .map(
          (sec) => `
        <article class="guide-section-card" id="guide-${escapeHtml(sec.id)}">
          ${renderGuideSectionHtml(sec)}
        </article>`
        )
        .join("")}
    </div>
  `;
}
