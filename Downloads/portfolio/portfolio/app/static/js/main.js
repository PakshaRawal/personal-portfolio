// ---------------------------------------------------------------------------
// Footer year
// ---------------------------------------------------------------------------
document.getElementById("year").textContent = new Date().getFullYear();

// ---------------------------------------------------------------------------
// Mobile nav toggle
// ---------------------------------------------------------------------------
const navToggle = document.getElementById("navToggle");
const navLinks = document.getElementById("navLinks");

if (navToggle && navLinks) {
  navToggle.addEventListener("click", () => {
    const isOpen = navLinks.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  // Close the mobile menu after clicking a link
  navLinks.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      navLinks.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });
}

// ---------------------------------------------------------------------------
// Contact form — submitted via fetch() to /contact.
// Client-side "required" attributes give instant feedback, but the real
// validation happens on the server (see app/blueprints/contact/routes.py) —
// never trust the browser alone.
// ---------------------------------------------------------------------------
const contactForm = document.getElementById("contactForm");
const formStatus = document.getElementById("formStatus");
const submitBtn = document.getElementById("contactSubmit");

if (contactForm) {
  contactForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    submitBtn.disabled = true;
    submitBtn.textContent = "Sending...";
    formStatus.textContent = "";
    formStatus.className = "form-status";

    const formData = new FormData(contactForm);

    try {
      const response = await fetch("/contact", {
        method: "POST",
        body: formData,
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });

      const data = await response.json();

      if (response.ok && data.success) {
        formStatus.textContent = "Thanks! Your message has been sent.";
        formStatus.classList.add("success");
        contactForm.reset();
      } else if (response.status === 429) {
        formStatus.textContent = "Too many submissions — please try again in a minute.";
        formStatus.classList.add("error");
      } else {
        const firstError =
          data.errors && Object.values(data.errors)[0]
            ? Object.values(data.errors)[0][0]
            : "Please check the form and try again.";
        formStatus.textContent = firstError;
        formStatus.classList.add("error");
      }
    } catch (err) {
      formStatus.textContent = "Something went wrong. Please try again later.";
      formStatus.classList.add("error");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Send Message";
    }
  });
}
