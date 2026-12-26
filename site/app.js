/* app.js - connects the sliders to the model and shows the numbers. */
(function () {
  const $ = (id) => document.getElementById(id);
  const { settings, thresholds, best, simple, events: packed } = CRY_WOLF_DATA;
  const events = unpackEvents(packed);
  const percent = (x) => Math.round(x * 100) + "%";
  const whole = (x) => Math.round(x).toLocaleString("en-US");
  const slider = $("threshold"), lost = $("lost");

  slider.min = 0;
  slider.max = thresholds.length - 1;
  $("events").textContent = whole(settings.EVENTS);
  $("histories").textContent = whole(events.length / settings.EVENTS);

  function setBar(id, share) { $(id).style.width = (share * 100) + "%"; }

  function show() {
    const place = Number(slider.value), trustLost = Number(lost.value) / 100;
    const now = runModel(events, place, trustLost, settings);

    for (const [input, text] of [[slider, percent(thresholds[place])], [lost, percent(trustLost)]]) {
      $(input.id + "-value").textContent = text;
      input.setAttribute("aria-valuetext", text);
      input.style.setProperty("--fill", (100 * (input.value - input.min) / (input.max - input.min)) + "%");
    }
    $("warnings").textContent = whole(now.warnings);
    $("warnings-detail").textContent = whole(now.falseAlarms) + " of them are false alarms";
    $("trust").textContent = percent(now.trust);
    $("unprotected").textContent = percent(now.unprotected);
    setBar("warnings-bar", now.warnings / settings.EVENTS);
    setBar("trust-bar", now.trust);
    setBar("unprotected-bar", now.unprotected);

    // Compare with the simple rule, on the same events.
    const rule = runModel(events, thresholds.indexOf(simple), trustLost, settings);
    const gap = Math.round(now.cost) - Math.round(rule.cost);
    const versus = gap === 0 ? "the same as" : whole(Math.abs(gap)) + (gap < 0 ? " less than" : " more than");
    $("cost").textContent = "Total cost: " + whole(now.cost) + " points per person. " +
      (thresholds[place] === simple ? "This is the simple " + percent(simple) + " rule."
        : "That is " + versus + " the simple " + percent(simple) + " rule.");
  }

  // Redraw at most once per screen refresh, so dragging stays smooth.
  let waiting = false;
  function soon() {
    if (waiting) return;
    waiting = true;
    requestAnimationFrame(() => { waiting = false; show(); });
  }

  function reset() {
    slider.value = thresholds.indexOf(best);
    lost.value = Math.round(settings.TRUST_LOST * 100);
    show();
  }

  slider.addEventListener("input", soon);
  lost.addEventListener("input", soon);
  $("reset").addEventListener("click", reset);
  // Tap a chart: it grows in place instead of opening a new page.
  document.querySelectorAll("figure a").forEach((a) => a.addEventListener("click", (event) => {
    event.preventDefault();
    a.classList.toggle("big");
  }));

  $("panel").hidden = false;
  reset();
})();
