// Theme toggle - improved small button
document.addEventListener('DOMContentLoaded', function() {
    const toggle = document.getElementById('themeToggle');
    if (!toggle) return;

    function updateToggle() {
        const isDark = document.body.classList.contains('dark-theme');
        toggle.innerHTML = isDark ? '☀' : '🌙';
        toggle.title = isDark ? 'Переключить на светлую тему' : 'Переключить на тёмную тему';
    }

    // Load theme
    const savedTheme = localStorage.getItem('darkTheme');
    const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    if (savedTheme === 'true' || (savedTheme === null && systemDark)) {
        document.body.classList.add('dark-theme');
    }
    updateToggle();

    toggle.addEventListener('click', function() {
        document.body.classList.toggle('dark-theme');
        const isDark = document.body.classList.contains('dark-theme');
        localStorage.setItem('darkTheme', isDark);
        updateToggle();
    });

    // Listen system changes
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function(e) {
        if (!localStorage.getItem('darkTheme')) {
            document.body.classList.toggle('dark-theme', e.matches);
            updateToggle();
        }
    });
});
