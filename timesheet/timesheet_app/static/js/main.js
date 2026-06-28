// ===== Modal Helpers =====
function showModal(id) {
  document.getElementById('modalOverlay').classList.add('open');
  document.getElementById(id).classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeModal() {
  document.querySelectorAll('.modal.open').forEach(m => m.classList.remove('open'));
  document.getElementById('modalOverlay').classList.remove('open');
  document.body.style.overflow = '';
}

document.getElementById('modalOverlay').addEventListener('click', closeModal);

// ===== Toast =====
let toastTimer;
function showToast(msg, type = 'success') {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.className = `toast ${type} show`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 3000);
}

// ===== Mobile Sidebar =====
const menuToggle = document.getElementById('menuToggle');
const sidebar    = document.getElementById('sidebar');
const sidebarClose = document.getElementById('sidebarClose');

menuToggle?.addEventListener('click', () => sidebar.classList.toggle('open'));
sidebarClose?.addEventListener('click', () => sidebar.classList.remove('open'));

// Close sidebar when clicking outside on mobile
document.addEventListener('click', (e) => {
  if (window.innerWidth <= 900 && sidebar.classList.contains('open') &&
      !sidebar.contains(e.target) && e.target !== menuToggle) {
    sidebar.classList.remove('open');
  }
});

// ===== Auto-dismiss alerts =====
document.querySelectorAll('.alert').forEach(a => {
  setTimeout(() => { a.style.opacity = '0'; a.style.transition = 'opacity 0.4s'; setTimeout(() => a.remove(), 400); }, 4000);
});
