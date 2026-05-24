const contactForm = document.getElementById("contact-form");
const formHint = document.getElementById("form-hint");
const submitButton = contactForm?.querySelector('button[type="submit"]');
const redirectField = document.getElementById("form-redirect");

if (contactForm) {
  const syncFormMeta = () => {
    const baseUrl = new URL("./thanks.html", window.location.href).toString();

    if (redirectField) {
      redirectField.value = baseUrl;
    }
  };

  syncFormMeta();

  contactForm.addEventListener("submit", () => {
    syncFormMeta();

    if (submitButton) {
      submitButton.disabled = true;
      submitButton.textContent = "Sending...";
    }

    if (formHint) {
      formHint.textContent =
        "Sending your message to the MedGuard AI inbox. If this inbox has not been activated yet, confirm the first activation email from FormSubmit.";
    }
  });
}
