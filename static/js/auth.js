
document.addEventListener("DOMContentLoaded", () => {

    const passwordInput =
        document.getElementById("id_password");

    const toggleButton =
        document.getElementById("togglePassword");

    if (!passwordInput || !toggleButton) {
        return;
    }

    toggleButton.addEventListener("click", () => {

        const isHidden =
            passwordInput.type === "password";

        passwordInput.type =
            isHidden ? "text" : "password";

        toggleButton.textContent =
            isHidden ? "Hide" : "Show";

        toggleButton.setAttribute(
            "aria-pressed",
            String(isHidden)
        );

    });

});
