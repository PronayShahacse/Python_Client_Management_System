const toggleButton = document.querySelector('[data-menu-toggle]');
const sidebar = document.querySelector('#sidebar');

if (toggleButton && sidebar) {
    toggleButton.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });
}
