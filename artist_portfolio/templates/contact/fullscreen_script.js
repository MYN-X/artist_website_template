document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("hireForm");
    const status = document.getElementById("contactFormStatus");

    if (!form || !status) return;

    form.addEventListener("submit", async event => {
        event.preventDefault();
        if (!form.reportValidity()) return;

        const submitButton = form.querySelector('button[type="submit"]');
        submitButton.disabled = true;
        status.dataset.state = "";
        status.textContent = "Sending your message…";

        try {
            const response = await fetch(form.action, {
                method: "POST",
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                    "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content
                },
                body: new FormData(form)
            });
            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.message || "Unable to send your message.");
            }

            status.dataset.state = "success";
            status.textContent = result.message;
            form.reset();
        } catch (error) {
            status.dataset.state = "error";
            status.textContent = error instanceof Error
                ? error.message
                : "Unable to send your message. Please try again.";
        } finally {
            submitButton.disabled = false;
        }
    });
});
