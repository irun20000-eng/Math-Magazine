/**
 * Safely renders KaTeX math expressions inside a target DOM element.
 * Supports deferred KaTeX script loading on slow connections.
 */
export function renderMath(rootEl) {
  if (!rootEl) return;

  const attemptRender = (triesLeft) => {
    if (typeof window.renderMathInElement === "function") {
      try {
        window.renderMathInElement(rootEl, {
          delimiters: [
            { left: "$$", right: "$$", display: true },
            { left: "$", right: "$", display: false }
          ],
          throwOnError: false,
          strict: false
        });
      } catch (err) {
        console.warn("KaTeX render warning:", err);
      }
      return;
    }
    if (triesLeft > 0) {
      setTimeout(() => attemptRender(triesLeft - 1), 120);
    }
  };

  attemptRender(18);
}
