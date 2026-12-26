document.addEventListener("DOMContentLoaded", function () {
    const greetingBtn = document.querySelector("#greet-btn");
    const greetingOutput = document.querySelector("#greeting-output");
    if (greetingBtn && greetingOutput) {
        const messages = [
            "Welcome to my CS50x 2026 homepage!",
            "Tip: Use the top navbar or cards to jump between all four pages.",
            "Built with semantic HTML, Bootstrap 5, custom CSS, and JavaScript."
        ];
        let idx = 0;
        greetingBtn.addEventListener("click", function () {
            idx = (idx + 1) % messages.length;
            greetingOutput.textContent = messages[idx];
        });
    }

    const contactForm = document.querySelector("#contact-form");
    const formStatus = document.querySelector("#form-status");
    if (contactForm && formStatus) {
        contactForm.addEventListener("submit", function (event) {
            event.preventDefault();
            const nameInput = document.querySelector("#visitor-name");
            const name = nameInput && nameInput.value.trim() ? nameInput.value.trim() : "friend";
            formStatus.className = "alert alert-success mt-3";
            formStatus.textContent = "Thanks, " + name + "! Your note was recorded locally for this demo.";
            contactForm.reset();
        });
    }
});

