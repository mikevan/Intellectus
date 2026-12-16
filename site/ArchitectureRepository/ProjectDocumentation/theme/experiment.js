(() => {
  const decisions = FOCUS_DATA;
  const titles = {hold: "Withhold the portrait.", decline: "Decline the request.", reviewed: "Reviewed for this use only."};
  const reasons = {
    "unknown-custom": "One person’s request cannot establish a cultural norm.",
    missing: "A community cannot give permission for this person.",
    portrait: "The custom applies, the person accepts it and the permission covers this exact portrait and audience. A new use requires a new check.",
    withdrawn: "The person withdrew permission. The custom cannot override that choice."
  };
  function show(input) {
    document.getElementById("ix-verdict").textContent = titles[decisions[input.value]];
    document.getElementById("ix-reason").textContent = reasons[input.value];
  }
  document.querySelectorAll('#ix-case input[name="case"]').forEach(input => {
    input.addEventListener("change", () => show(input));
    if (input.checked) show(input);
  });
})();
