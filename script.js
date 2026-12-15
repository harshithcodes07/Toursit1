// =========================================================
// TOURIST GUIDE WEBSITE - MAIN JAVASCRIPT
// =========================================================

document.addEventListener('DOMContentLoaded', function () {
    initNavToggle();
    initSmoothScroll();
    initFlashAutoHide();
    initHeroSearchSuggestions();
});

// ---------------------------------------------------------
// Mobile Navigation Toggle
// ---------------------------------------------------------
function initNavToggle() {
    const toggle = document.getElementById('navToggle');
    const links = document.getElementById('navLinks');
    if (!toggle || !links) return;

    toggle.addEventListener('click', function () {
        links.classList.toggle('active');
        toggle.classList.toggle('active');
    });

    // Close menu when a link is clicked (mobile UX)
    links.querySelectorAll('a').forEach(function (link) {
        link.addEventListener('click', function () {
            links.classList.remove('active');
        });
    });
}

// ---------------------------------------------------------
// Smooth Scrolling for in-page anchor links
// ---------------------------------------------------------
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            const targetId = this.getAttribute('href');
            if (targetId.length > 1) {
                const target = document.querySelector(targetId);
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth' });
                }
            }
        });
    });
}

// ---------------------------------------------------------
// Auto-hide flash messages after a few seconds
// ---------------------------------------------------------
function initFlashAutoHide() {
    const messages = document.querySelectorAll('.flash-msg');
    messages.forEach(function (msg) {
        setTimeout(function () {
            msg.style.transition = 'opacity 0.5s ease';
            msg.style.opacity = '0';
            setTimeout(function () { msg.remove(); }, 500);
        }, 4000);
    });
}

// ---------------------------------------------------------
// Hero search: quick client-side redirect helper
// (Form already submits to /explore?q=... via GET,
//  this just gives a small alert if the field is empty)
// ---------------------------------------------------------
function initHeroSearchSuggestions() {
    const forms = document.querySelectorAll('.search-box');
    forms.forEach(function (form) {
        form.addEventListener('submit', function (e) {
            const input = form.querySelector('input[name="q"]');
            if (input && input.value.trim() === '') {
                e.preventDefault();
                showAlert('Please type a destination to search, e.g. Hampi, Mysore, or Coorg.');
                input.focus();
            }
        });
    });
}

// ---------------------------------------------------------
// Simple in-page alert banner (used instead of window.alert
// for a nicer UX consistent with the site theme)
// ---------------------------------------------------------
function showAlert(message, type) {
    type = type || 'error';
    const container = document.getElementById('flashContainer') || document.body;
    const alertDiv = document.createElement('div');
    alertDiv.className = 'flash-msg flash-' + type;
    alertDiv.textContent = message;
    container.prepend(alertDiv);
    setTimeout(function () {
        alertDiv.style.transition = 'opacity 0.5s ease';
        alertDiv.style.opacity = '0';
        setTimeout(function () { alertDiv.remove(); }, 500);
    }, 4000);
}

// ---------------------------------------------------------
// Validation helpers
// ---------------------------------------------------------
function isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function setFieldError(inputEl, errorEl, message) {
    if (message) {
        inputEl.classList.add('invalid');
        if (errorEl) errorEl.textContent = message;
        return false;
    } else {
        inputEl.classList.remove('invalid');
        if (errorEl) errorEl.textContent = '';
        return true;
    }
}

// ---------------------------------------------------------
// Signup Form Validation
// ---------------------------------------------------------
function validateSignupForm() {
    const form = document.getElementById('signupForm');
    if (!form) return;

    form.addEventListener('submit', function (e) {
        let valid = true;

        const username = document.getElementById('username');
        const email = document.getElementById('email');
        const password = document.getElementById('password');
        const confirmPassword = document.getElementById('confirm_password');

        valid = setFieldError(username, document.getElementById('usernameError'),
            username.value.trim().length < 3 ? 'Username must be at least 3 characters.' : '') && valid;

        valid = setFieldError(email, document.getElementById('emailError'),
            !isValidEmail(email.value.trim()) ? 'Please enter a valid email address.' : '') && valid;

        valid = setFieldError(password, document.getElementById('passwordError'),
            password.value.length < 6 ? 'Password must be at least 6 characters.' : '') && valid;

        valid = setFieldError(confirmPassword, document.getElementById('confirmPasswordError'),
            confirmPassword.value !== password.value ? 'Passwords do not match.' : '') && valid;

        if (!valid) {
            e.preventDefault();
            showAlert('Please fix the highlighted fields before continuing.');
        }
    });
}

// ---------------------------------------------------------
// Login Form Validation
// ---------------------------------------------------------
function validateLoginForm() {
    const form = document.getElementById('loginForm');
    if (!form) return;

    form.addEventListener('submit', function (e) {
        let valid = true;
        const username = document.getElementById('username');
        const password = document.getElementById('password');

        valid = setFieldError(username, document.getElementById('loginUsernameError'),
            username.value.trim() === '' ? 'Username is required.' : '') && valid;

        valid = setFieldError(password, document.getElementById('loginPasswordError'),
            password.value === '' ? 'Password is required.' : '') && valid;

        if (!valid) {
            e.preventDefault();
            showAlert('Please enter both username and password.');
        }
    });
}

// ---------------------------------------------------------
// Contact Form Validation
// ---------------------------------------------------------
function validateContactForm() {
    const form = document.getElementById('contactForm');
    if (!form) return;

    form.addEventListener('submit', function (e) {
        let valid = true;

        const name = document.getElementById('name');
        const email = document.getElementById('email');
        const phone = document.getElementById('phone');
        const message = document.getElementById('message');

        valid = setFieldError(name, document.getElementById('nameError'),
            name.value.trim() === '' ? 'Name is required.' : '') && valid;

        valid = setFieldError(email, document.getElementById('contactEmailError'),
            !isValidEmail(email.value.trim()) ? 'Please enter a valid email address.' : '') && valid;

        if (phone.value.trim() !== '' && !/^[0-9+\-\s()]{7,15}$/.test(phone.value.trim())) {
            valid = setFieldError(phone, document.getElementById('phoneError'), 'Please enter a valid phone number.') && valid;
        } else {
            setFieldError(phone, document.getElementById('phoneError'), '');
        }

        valid = setFieldError(message, document.getElementById('messageError'),
            message.value.trim().length < 5 ? 'Please enter a message (at least 5 characters).' : '') && valid;

        if (!valid) {
            e.preventDefault();
            showAlert('Please fix the highlighted fields before submitting.');
        }
    });
}
