const search = document.getElementById("search");
if (search) {
  const filter = document.getElementById("filter");
  const items = document.querySelectorAll("[data-item]");
  const update = () => {
    const term = search.value.trim().toLowerCase();
    let shown = 0;
    items.forEach(item => {
      item.hidden = !item.textContent.toLowerCase().includes(term) ||
        (filter.value !== "" && item.dataset.tag !== filter.value);
      if (!item.hidden) shown++;
    });
    document.getElementById("count").textContent =
      shown ? `Showing ${shown} of ${items.length}` : "No matches. Try a different search or filter.";
  };
  search.addEventListener("input", update);
  filter.addEventListener("change", update);
  update();
}

document.querySelectorAll(".sort").forEach((button, column) => {
  let direction = 1;
  button.addEventListener("click", () => {
    const body = document.querySelector("tbody");
    [...body.rows]
      .sort((a, b) => direction * a.cells[column].textContent.localeCompare(b.cells[column].textContent, undefined, { numeric: true }))
      .forEach(row => body.appendChild(row));
    direction *= -1;
  });
});

const health = document.getElementById("health");
if (health) {
  fetch("/health").then(r => r.json())
    .then(d => health.textContent = d.status)
    .catch(() => health.textContent = "unreachable");
  const test = document.getElementById("test");
  test.addEventListener("click", async () => {
    test.disabled = true;
    const counts = {};
    for (let i = 0; i < 10; i++) {
      try {
        const data = await (await fetch("/server-info", { cache: "no-store" })).json();
        counts[data.hostname] = (counts[data.hostname] || 0) + 1;
      } catch {
        counts["Failed"] = (counts["Failed"] || 0) + 1;
      }
    }
    document.getElementById("results").replaceChildren(...Object.entries(counts).map(([name, n]) => {
      const li = document.createElement("li");
      li.textContent = `${name}: ${n}`;
      return li;
    }));
    test.disabled = false;
  });
}

const message = document.getElementById("message");
if (message) {
  const count = () => document.getElementById("chars").textContent = `${message.value.length} / 1000 characters`;
  message.addEventListener("input", count);
  count();
}

const form = document.getElementById("contact");
if (form) {
  form.addEventListener("submit", event => {
    const value = id => document.getElementById(id).value.trim();
    const errors = {
      name: value("name").length >= 2 && value("name").length <= 60 ? "" : "Enter a name of 2 to 60 characters.",
      email: /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value("email")) ? "" : "Enter a valid email address.",
      message: value("message").length >= 10 && value("message").length <= 1000 ? "" : "Enter a message of 10 to 1000 characters."
    };
    for (const [field, text] of Object.entries(errors)) {
      form.querySelector(`[data-for="${field}"]`).textContent = text;
    }
    if (Object.values(errors).some(Boolean)) event.preventDefault();
  });
}
