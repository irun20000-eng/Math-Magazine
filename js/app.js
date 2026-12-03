import { renderMath } from "./math-render.js";
import {
  escapeHtml,
  renderArchiveView,
  renderGuideSectionHtml,
  renderGuideView,
  renderMagazineView,
} from "./renderer.js";
import { renderPrintStudio } from "./pdf-engine.js";

const state = {
  activeView: "magazine",
  activeIssueId: "vol-01",
  activeSubject: "전체",
  printMode: "worksheet",
  includeAnswers: true,
  includeGuide: false,
  catalog: null,
  issue: null,
  coverStory: null,
  guide: null,
  worksheet: null,
};

const els = {
  loading: document.getElementById("loading-banner"),
  subnav: document.getElementById("magazine-subnav"),
  issueSelect: document.getElementById("issue-select"),
  viewMagazine: document.getElementById("view-magazine"),
  viewArchive: document.getElementById("view-archive"),
  viewGuide: document.getElementById("view-guide"),
  viewPrint: document.getElementById("view-print-studio"),
  drawer: document.getElementById("guide-drawer"),
  drawerTitle: document.getElementById("drawer-title"),
  drawerBody: document.getElementById("drawer-body"),
  toast: document.getElementById("toast"),
  themeBtn: document.getElementById("btn-toggle-theme"),
};

function showToast(msg) {
  els.toast.textContent = msg;
  els.toast.classList.add("is-show");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => els.toast.classList.remove("is-show"), 2400);
}

function populateIssueSelector(catalog, activeIssueId) {
  const published = (catalog.issues || []).filter((i) => i.status === "published");
  els.issueSelect.innerHTML = published
    .map(
      (iss) =>
        `<option value="${escapeHtml(iss.id)}">${escapeHtml(iss.vol)} (${escapeHtml(iss.date)})</option>`
    )
    .join("");
  els.issueSelect.value = activeIssueId;
}

function setActiveView(viewName) {
  state.activeView = viewName;

  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.view === viewName);
  });

  els.subnav.classList.toggle("is-hidden", viewName !== "magazine");

  els.viewMagazine.classList.toggle("is-active", viewName === "magazine");
  els.viewArchive.classList.toggle("is-active", viewName === "archive");
  els.viewGuide.classList.toggle("is-active", viewName === "guide");
  els.viewPrint.classList.toggle("is-active", viewName === "print");

  if (viewName === "print") {
    renderPrintStudio(els.viewPrint, state);
    renderMath(els.viewPrint);
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function openGuideDrawer(refId) {
  const sec = state.guide.sections.find((s) => s.id === refId) || state.guide.sections[0];
  if (!sec) return;
  els.drawerTitle.textContent = sec.title;
  els.drawerBody.innerHTML = renderGuideSectionHtml(sec);
  renderMath(els.drawerBody);
  els.drawer.classList.add("is-open");
  els.drawer.setAttribute("aria-hidden", "false");
}

function closeGuideDrawer() {
  els.drawer.classList.remove("is-open");
  els.drawer.setAttribute("aria-hidden", "true");
}

function copyCodeById(codeId) {
  const pre = document.querySelector(`pre[data-code-id="${codeId}"]`);
  if (!pre) return;
  navigator.clipboard?.writeText(pre.textContent || "").then(
    () => showToast("클립보드에 복사되었습니다."),
    () => showToast("복사에 실패했습니다. 직접 드래그해 복사해 주세요.")
  );
}

async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return res.json();
}

async function loadIssue(issueId) {
  const base = `./data/issues/${issueId}`;
  const [issue, coverStory, guide, worksheet] = await Promise.all([
    fetchJson(`${base}/issue.json`),
    fetchJson(`${base}/cover-story.json`),
    fetchJson(`${base}/teacher-guide.json`),
    fetchJson(`${base}/worksheet.json`),
  ]);

  state.activeIssueId = issueId;
  state.issue = issue;
  state.coverStory = coverStory;
  state.guide = guide;
  state.worksheet = worksheet;

  if (els.issueSelect) {
    els.issueSelect.value = issueId;
  }

  renderMagazineView(els.viewMagazine, issue, coverStory);
  renderGuideView(els.viewGuide, guide);
  renderMath(els.viewMagazine);
  renderMath(els.viewGuide);
  if (state.activeView === "print") {
    renderPrintStudio(els.viewPrint, state);
    renderMath(els.viewPrint);
  }
}

async function ensureIssueLoaded(issueId) {
  if (issueId && issueId !== state.activeIssueId) {
    await loadIssue(issueId);
  }
}

function bindEvents() {
  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.addEventListener("click", () => setActiveView(btn.dataset.view));
  });

  document.getElementById("btn-brand-home").addEventListener("click", (e) => {
    e.preventDefault();
    setActiveView("magazine");
  });

  els.issueSelect.addEventListener("change", async (e) => {
    const nextId = e.target.value;
    try {
      await loadIssue(nextId);
      setActiveView("magazine");
      showToast(`${state.issue.vol} (${state.issue.dateLabel})로 전환했습니다.`);
    } catch (err) {
      showToast(`권호 로드 실패: ${err.message}`);
    }
  });

  document.getElementById("btn-open-print").addEventListener("click", () => {
    setActiveView("print");
  });

  els.themeBtn.addEventListener("click", () => {
    const html = document.documentElement;
    const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
    html.setAttribute("data-theme", next);
    els.themeBtn.textContent = next === "dark" ? "☀️ 라이트" : "🌙 다크";
    const metaTheme = document.getElementById("meta-theme-color");
    if (metaTheme) {
      metaTheme.setAttribute("content", next === "dark" ? "#0E1116" : "#F6F3EB");
    }
  });

  document.getElementById("drawer-backdrop").addEventListener("click", closeGuideDrawer);
  document.getElementById("btn-drawer-close").addEventListener("click", closeGuideDrawer);
  document.getElementById("btn-drawer-full").addEventListener("click", () => {
    closeGuideDrawer();
    setActiveView("guide");
  });

  document.body.addEventListener("click", async (e) => {
    const refBtn = e.target.closest("[data-guide-ref]");
    if (refBtn) {
      openGuideDrawer(refBtn.dataset.guideRef);
      return;
    }

    const optBtn = e.target.closest(".quiz-opt");
    if (optBtn) {
      const card = optBtn.closest(".quiz-card");
      const chosen = Number(optBtn.dataset.optIdx);
      const ans = Number(card.dataset.answerIdx);
      card.querySelectorAll(".quiz-opt").forEach((b, idx) => {
        b.classList.remove("is-correct", "is-wrong");
        if (idx === ans) b.classList.add("is-correct");
        else if (idx === chosen) b.classList.add("is-wrong");
      });
      card.querySelector("[data-feedback]").classList.add("is-visible");
      return;
    }

    const filterChip = e.target.closest("[data-subject]");
    if (filterChip) {
      state.activeSubject = filterChip.dataset.subject;
      renderArchiveView(els.viewArchive, state.catalog, state.activeSubject);
      return;
    }

    const openIssueBtn = e.target.closest("[data-open-issue]");
    if (openIssueBtn) {
      await ensureIssueLoaded(openIssueBtn.dataset.openIssue);
      setActiveView("magazine");
      return;
    }

    const gotoSec = e.target.closest("[data-goto-section]");
    if (gotoSec) {
      await ensureIssueLoaded(gotoSec.dataset.issueId);
      const secId = gotoSec.dataset.gotoSection;
      setActiveView("magazine");
      setTimeout(() => {
        document.getElementById(`sec-${secId}`)?.scrollIntoView({ behavior: "smooth" });
      }, 60);
      return;
    }

    const gotoGuide = e.target.closest("[data-goto-guide]");
    if (gotoGuide) {
      await ensureIssueLoaded(gotoGuide.dataset.issueId);
      setActiveView("guide");
      return;
    }

    const gotoPdf = e.target.closest("[data-goto-pdf]");
    if (gotoPdf) {
      await ensureIssueLoaded(gotoPdf.dataset.issueId);
      state.printMode = gotoPdf.dataset.gotoPdf;
      setActiveView("print");
      return;
    }

    const copyBtn = e.target.closest("[data-copy-target]");
    if (copyBtn) {
      copyCodeById(copyBtn.dataset.copyTarget);
      return;
    }

    if (e.target.id === "btn-quiz-to-pdf") {
      state.printMode = "worksheet";
      setActiveView("print");
      return;
    }

    if (e.target.id === "btn-guide-to-pdf") {
      state.printMode = "magazine";
      state.includeGuide = true;
      setActiveView("print");
      return;
    }

    if (e.target.id === "btn-print-back") {
      setActiveView("magazine");
      return;
    }

    if (e.target.id === "btn-trigger-print") {
      window.print();
      return;
    }

    const modeBtn = e.target.closest("[data-print-mode]");
    if (modeBtn) {
      state.printMode = modeBtn.dataset.printMode;
      renderPrintStudio(els.viewPrint, state);
      renderMath(els.viewPrint);
    }
  });

  document.body.addEventListener("change", (e) => {
    if (e.target.id === "chk-include-answers") {
      state.includeAnswers = e.target.checked;
      renderPrintStudio(els.viewPrint, state);
      renderMath(els.viewPrint);
    } else if (e.target.id === "chk-include-guide") {
      state.includeGuide = e.target.checked;
      renderPrintStudio(els.viewPrint, state);
      renderMath(els.viewPrint);
    }
  });
}

function setupPwa() {
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker
        .register("./sw.js", { scope: "./" })
        .catch((err) => console.warn("SW registration skipped:", err));
    });
  }

  const installBtn = document.getElementById("btn-install-pwa");
  if (!installBtn) return;

  let deferredPrompt = null;
  const isIos = /iphone|ipad|ipod/i.test(navigator.userAgent);
  const isStandalone =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

  if (isIos && !isStandalone) {
    installBtn.hidden = false;
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
    if (!isStandalone) {
      installBtn.hidden = false;
    }
  });

  installBtn.addEventListener("click", async () => {
    if (deferredPrompt) {
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      deferredPrompt = null;
      if (outcome === "accepted") {
        installBtn.hidden = true;
      }
      return;
    }
    if (isIos) {
      showToast("Safari 하단 공유 버튼 → '홈 화면에 추가'를 누르면 앱으로 설치됩니다.");
    } else {
      showToast("브라우저 메뉴에서 '홈 화면에 추가' 또는 '앱 설치'를 선택해 주세요.");
    }
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    installBtn.hidden = true;
    showToast("PRISM 앱이 홈 화면에 설치되었습니다.");
  });
}

async function init() {
  setupPwa();
  bindEvents();
  try {
    const catalog = await fetchJson("./data/catalog.json");
    state.catalog = catalog;

    const published = (catalog.issues || []).filter((i) => i.status === "published");
    const hashMatch = window.location.hash.match(/issue=([a-z0-9-]+)/i);
    const requestedId = hashMatch ? hashMatch[1] : null;
    const initialIssue =
      published.find((i) => i.id === requestedId) ||
      published[published.length - 1];

    if (!initialIssue) {
      throw new Error("발행된 권호(status: published)가 없습니다.");
    }

    populateIssueSelector(catalog, initialIssue.id);
    renderArchiveView(els.viewArchive, catalog, state.activeSubject);
    await loadIssue(initialIssue.id);

    els.loading.style.display = "none";
  } catch (err) {
    els.loading.textContent = `데이터를 불러오지 못했습니다: ${err.message}. 로컬 HTTP 서버(python -m http.server) 또는 GitHub Pages를 통해 접속해 주세요.`;
    console.error(err);
  }
}

init();
