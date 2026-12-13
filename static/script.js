const form = document.getElementById("contact-form");
const result = document.getElementById("result");
const entriesList = document.getElementById("entries-list");

function showResult(message, isSuccess) {
  result.hidden = false;
  result.textContent = message;
  result.className = "result " + (isSuccess ? "success" : "error");
}

async function loadEntries() {
  try {
    const res = await fetch("/api/entries");
    const data = await res.json();
    entriesList.innerHTML = "";
    if (data.success) {
      data.entries.forEach((entry) => {
        const li = document.createElement("li");
        li.innerHTML = `<strong>${entry.name}</strong> (${entry.email}): ${entry.message}`;
        entriesList.appendChild(li);
      });
    }
  } catch (err) {
    // Entry list is a convenience; ignore failures silently here.
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const payload = {
    name: document.getElementById("name").value,
    email: document.getElementById("email").value,
    message: document.getElementById("message").value,
  };

  const submitButton = form.querySelector("button");
  submitButton.disabled = true;

  try {
    const res = await fetch("/api/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (res.ok && data.success) {
      showResult(`Success: ${data.message} (id: ${data.id})`, true);
      form.reset();
      loadEntries();
    } else {
      showResult(`Error: ${data.error || "Unknown error occurred"}`, false);
    }
  } catch (err) {
    showResult(`Network error: ${err.message}`, false);
  } finally {
    submitButton.disabled = false;
  }
});

loadEntries();
