document.addEventListener("DOMContentLoaded", function () {

    // Confirm before submitting a company application
    const applicationForm = document.querySelector(
        'form[action*="/apply"]'
    );

    if (applicationForm) {
        applicationForm.addEventListener("submit", function (event) {
            const confirmApply = confirm(
                "Are you sure you want to apply?"
            );

            if (!confirmApply) {
                event.preventDefault();
            }
        });
    }

    // Automatically hide flash messages
    const messages = document.querySelector(".messages");

    if (messages) {
        setTimeout(function () {
            messages.style.display = "none";
        }, 5000);
    }

});