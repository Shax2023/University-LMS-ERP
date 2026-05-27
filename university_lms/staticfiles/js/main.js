/* =============================================
   UniLMS — Main JavaScript
   ============================================= */

document.addEventListener('DOMContentLoaded', function () {

  // ---- THEME MANAGEMENT ----
  const htmlRoot = document.getElementById('html-root');
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');

  function applyTheme(theme) {
    if (!htmlRoot) return;
    htmlRoot.setAttribute('data-bs-theme', theme);
    if (themeIcon) {
      themeIcon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    }
    localStorage.setItem('theme', theme);
  }

  const savedTheme = localStorage.getItem('theme') || 'light';
  applyTheme(savedTheme);

  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      const current = htmlRoot.getAttribute('data-bs-theme');
      applyTheme(current === 'dark' ? 'light' : 'dark');
    });
  }

  // ---- SIDEBAR TOGGLE ----
  const sidebar = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebarClose = document.getElementById('sidebarClose');
  const sidebarOverlay = document.getElementById('sidebarOverlay');
  const body = document.body;

  function isMobile() { return window.innerWidth < 992; }

  if (sidebarToggle) {
    sidebarToggle.addEventListener('click', function () {
      if (isMobile()) {
        sidebar.classList.toggle('show');
        sidebarOverlay.classList.toggle('show');
      } else {
        body.classList.toggle('sidebar-collapsed');
        localStorage.setItem('sidebar-collapsed', body.classList.contains('sidebar-collapsed') ? '1' : '0');
      }
    });
  }

  if (sidebarClose) {
    sidebarClose.addEventListener('click', function () {
      sidebar.classList.remove('show');
      sidebarOverlay.classList.remove('show');
    });
  }

  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', function () {
      sidebar.classList.remove('show');
      sidebarOverlay.classList.remove('show');
    });
  }

  // Restore sidebar state
  if (!isMobile() && localStorage.getItem('sidebar-collapsed') === '1') {
    body.classList.add('sidebar-collapsed');
  }

  // ---- NOTIFICATIONS ----
  function loadNotifications() {
    const countEl = document.getElementById('notif-count');
    const badgeEl = document.getElementById('notif-badge');
    const listEl = document.getElementById('notif-list');

    if (!countEl) return;

    fetch('/notifications/unread-count/', {
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(r => r.json())
    .then(data => {
      const count = data.count || 0;
      if (count > 0) {
        if (countEl) { countEl.textContent = count; countEl.style.display = 'block'; }
        if (badgeEl) { badgeEl.textContent = count; badgeEl.style.display = 'block'; }
      }
    }).catch(() => {});
  }

  loadNotifications();

  // ---- KATEX AUTO-RENDER ----
  if (typeof renderMathInElement !== 'undefined') {
    renderMathInElement(document.body, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '$', right: '$', display: false },
        { left: '\\(', right: '\\)', display: false },
        { left: '\\[', right: '\\]', display: true },
      ],
      throwOnError: false
    });
  }

  // ---- CSRF for AJAX ----
  const csrfToken = document.querySelector('meta[name="csrf-token"]');
  if (csrfToken) {
    document.addEventListener('htmx:configRequest', function (e) {
      e.detail.headers['X-CSRFToken'] = csrfToken.content;
    });
  }

  // ---- AUTO-DISMISS ALERTS ----
  document.querySelectorAll('.alert:not(.alert-permanent)').forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 5000);
  });

  // ---- TOOLTIPS ----
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (el) {
    bootstrap.Tooltip.getOrCreateInstance(el);
  });

  // ---- FADE IN ANIMATION ----
  document.querySelectorAll('.fade-in, .stagger-in').forEach(function(el) {
    el.style.opacity = '0';
    requestAnimationFrame(function() {
      el.style.opacity = '';
    });
  });
});

// ---- EXAM TIMER ----
function startExamTimer(seconds, elementId) {
  const timerEl = document.getElementById(elementId);
  if (!timerEl) return;

  let remaining = seconds;

  function update() {
    const h = Math.floor(remaining / 3600);
    const m = Math.floor((remaining % 3600) / 60);
    const s = remaining % 60;
    timerEl.textContent =
      (h > 0 ? String(h).padStart(2, '0') + ':' : '') +
      String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');

    if (remaining <= 300) timerEl.classList.add('warning');
    if (remaining <= 60) timerEl.classList.add('danger');
    if (remaining <= 0) {
      clearInterval(interval);
      document.getElementById('exam-form')?.submit();
    }
    remaining--;
  }

  update();
  const interval = setInterval(update, 1000);
  return interval;
}

// ---- EXAM AUTO-SAVE ----
function setupAutoSave(attemptPk, csrfToken) {
  function saveAnswer(questionId, data) {
    fetch(`/exams/attempt/${attemptPk}/save/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken,
      },
      body: JSON.stringify({ question_id: questionId, ...data })
    }).catch(console.error);
  }

  // Multiple choice
  document.querySelectorAll('.answer-radio').forEach(function (radio) {
    radio.addEventListener('change', function () {
      const qId = this.dataset.questionId;
      const answerId = parseInt(this.value);
      // Update UI
      document.querySelectorAll(`[data-question-id="${qId}"]`).forEach(el => {
        el.closest('.answer-option')?.classList.remove('selected');
      });
      this.closest('.answer-option')?.classList.add('selected');
      document.getElementById(`q-${qId}`)?.classList.add('answered');
      saveAnswer(qId, { answer_ids: [answerId] });
    });
  });

  // Multiple select
  document.querySelectorAll('.answer-checkbox').forEach(function (cb) {
    cb.addEventListener('change', function () {
      const qId = this.dataset.questionId;
      const checked = Array.from(
        document.querySelectorAll(`.answer-checkbox[data-question-id="${qId}"]:checked`)
      ).map(el => parseInt(el.value));
      saveAnswer(qId, { answer_ids: checked });
    });
  });

  // Text / formula
  let textTimer;
  document.querySelectorAll('.text-answer-input').forEach(function (input) {
    input.addEventListener('input', function () {
      clearTimeout(textTimer);
      const qId = this.dataset.questionId;
      textTimer = setTimeout(() => {
        saveAnswer(qId, { text: this.value });
        if (typeof renderMathInElement !== 'undefined') {
          const preview = document.getElementById(`preview-${qId}`);
          if (preview) {
            preview.textContent = this.value;
            renderMathInElement(preview, { throwOnError: false });
          }
        }
      }, 800);
    });
  });
}

// ---- CHART HELPERS ----
function createBarChart(canvasId, labels, data, label, color) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{ label: label, data: data, backgroundColor: color || 'rgba(79,70,229,0.8)', borderRadius: 8 }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true } }
    }
  });
}

function createDoughnutChart(canvasId, labels, data, colors) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'doughnut',
    data: { labels: labels, datasets: [{ data: data, backgroundColor: colors, borderWidth: 0 }] },
    options: {
      responsive: true,
      plugins: { legend: { position: 'bottom' } },
      cutout: '70%'
    }
  });
}

function createLineChart(canvasId, labels, data, label) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: label,
        data: data,
        borderColor: '#6366f1',
        backgroundColor: 'rgba(99,102,241,0.1)',
        borderWidth: 2,
        fill: true,
        tension: 0.4,
        pointRadius: 4,
        pointBackgroundColor: '#6366f1'
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true } }
    }
  });
}
