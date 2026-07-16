// Auto-dismiss flash messages after 4 seconds
document.addEventListener('DOMContentLoaded', () => {
    // Flash dismiss
    document.querySelectorAll('.alert').forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });

    // Mobile nav toggle
    const navbar = document.querySelector('.navbar');
    const navLinks = document.querySelector('.nav-links');
    if (navbar && navLinks) {
        // Create burger button
        const burger = document.createElement('button');
        burger.className = 'nav-burger';
        burger.setAttribute('aria-label', 'Toggle navigation');
        burger.setAttribute('aria-expanded', 'false');
        burger.innerHTML = '☰';
        navbar.insertBefore(burger, navLinks);

        function openNav() {
            navLinks.classList.add('nav-open');
            burger.innerHTML = '✕';
            burger.setAttribute('aria-expanded', 'true');
        }

        function closeNav() {
            navLinks.classList.remove('nav-open');
            burger.innerHTML = '☰';
            burger.setAttribute('aria-expanded', 'false');
        }

        burger.addEventListener('click', (e) => {
            e.stopPropagation();
            navLinks.classList.contains('nav-open') ? closeNav() : openNav();
        });

        // Close when clicking a nav link
        navLinks.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', closeNav);
        });

        // Close when clicking outside
        document.addEventListener('click', (e) => {
            if (navLinks.classList.contains('nav-open') &&
                !navbar.contains(e.target)) {
                closeNav();
            }
        });

        // Close on Escape key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') closeNav();
        });
    }

    // Guest dark mode toggle (navbar button)
    const guestToggle = document.getElementById('guestDarkToggle');
    if (guestToggle) {
        const isDark = () => document.documentElement.getAttribute('data-theme') === 'dark';
        // Set initial icon
        guestToggle.textContent = isDark() ? '☀️' : '🌙';
        guestToggle.addEventListener('click', () => {
            const dark = !isDark();
            document.documentElement.setAttribute('data-theme', dark ? 'dark' : '');
            localStorage.setItem('cloudiq_dark', dark ? '1' : '0');
            guestToggle.textContent = dark ? '☀️' : '🌙';
        });
    }

    // Logged-in dark mode toggle (settings page)
    const darkToggle = document.getElementById('darkModeToggle');
    if (darkToggle) {
        darkToggle.addEventListener('change', () => {
            document.documentElement.setAttribute(
                'data-theme',
                darkToggle.checked ? 'dark' : ''
            );
        });
    }

    // Loading state on all search/weather forms
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', () => {
            const btn = form.querySelector('button[type="submit"]');
            if (btn && !btn.classList.contains('btn-danger')) {
                btn.disabled = true;
                btn.textContent = 'Loading...';
            }
        });
    });
});
