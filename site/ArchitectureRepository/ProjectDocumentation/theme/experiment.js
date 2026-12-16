(() => {
  const decisions = FOCUS_DATA;
  const titles = {
    decline: "Decline the pause.",
    hold: "Check before pausing.",
    reviewed: "The plan preserves lunch."
  };
  const reasons = {
    protect: "Stopping the route would take away the child’s only meal.",
    check: "Keep the current delivery in place while staff confirm a replacement.",
    review: "A second team has confirmed the meal. The handoff can proceed to review.",
    urgent: "Keep the delivery on schedule. Waiting for a reply puts lunch at risk."
  };
  function show(input) {
    const [decision, , next] = decisions[input.value];
    document.getElementById("ix-verdict").textContent = titles[decision];
    document.getElementById("ix-reason").textContent = reasons[next];
  }
  document.querySelectorAll('#ix-case input[name="case"]').forEach(input => {
    input.addEventListener("change", () => show(input));
    if (input.checked) show(input);
  });
})();
