/**
 * FitZone Gym Management System — app.js v4.9
 * Role-based dashboard: Admin | Member | Trainer
 * Live Supabase synchronization + Chart.js infographics
 */

const API = `http://${window.location.hostname || 'localhost'}:8000/api`;

// ======================= AUTH =======================
const session = {
  token: sessionStorage.getItem('fz_token'),
  role: sessionStorage.getItem('fz_role'),
  loginId: sessionStorage.getItem('fz_login_id'),
  displayName: sessionStorage.getItem('fz_display_name'),
  linkedId: sessionStorage.getItem('fz_linked_id'),
};

// Guard: redirect to login if not authenticated
if (!session.token || !session.role) {
  window.location.href = 'login.html';
}

function authHeaders() {
  return { 'Authorization': `Bearer ${session.token}`, 'Content-Type': 'application/json' };
}

// ======================= STATE =======================
const state = {
  stats: null, members: [], plans: [], trainers: [],
  payments: [], sessions: [], attendance: [],
  currentMemberFilter: 'ALL',
  currentExFilter: 'ALL',
  charts: {},
  chartData: { admin: null, member: null, trainer: null },
  memberData: null,
  memberProgress: null,
  trainerData: null,
  library: []
};

const METRIC_ICON_PATHS = {
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"></rect><path d="M8 3v4m8-4v4M3 10h18"></path>',
  plan: '<path d="M7 3h10l4 4v14H7z"></path><path d="M17 3v5h5M10 13h8m-8 4h8"></path>',
  sessions: '<path d="m6 4 4 4m4 8 4 4M4 6l4-4 4 4-4 4zm8 12 4-4 4 4-4 4zM8 16l8-8"></path>',
  payment: '<rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M3 10h18m-14 5h4"></path>',
  target: '<circle cx="12" cy="12" r="9"></circle><circle cx="12" cy="12" r="5"></circle><circle cx="12" cy="12" r="1"></circle>',
  clock: '<circle cx="12" cy="12" r="9"></circle><path d="M12 7v5l3 2"></path>',
  complete: '<circle cx="12" cy="12" r="9"></circle><path d="m8 12 2.5 2.5L16 9"></path>',
  people: '<path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2m6-10a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm7-7.5a4 4 0 0 1 0 7.7m5.5 10v-2a4 4 0 0 0-3-3.9"></path>',
  visits: '<rect x="4" y="4" width="16" height="18" rx="2"></rect><path d="M9 4.5h6v3H9zm-1 9 2.5 2.5L16 10"></path>',
  exercises: '<path d="m6 4 4 4m4 8 4 4M4 6l4-4 4 4-4 4zm8 12 4-4 4 4-4 4zM8 16l8-8"></path>'
};

function metricIconMarkup(name) {
  return `<span class="metric-icon-bubble" aria-hidden="true"><svg viewBox="0 0 24 24">${METRIC_ICON_PATHS[name]}</svg></span>`;
}

// ======================= INIT =======================
document.addEventListener('DOMContentLoaded', () => {
  applyRoleUI();
  setupThemeToggle();
  setupTabs();
  setupModals();
  setupEventListeners();
  loadDataForRole();
  window.setInterval(() => {
    if (!document.hidden) refreshRoleDashboard();
  }, 60_000);
});

function setupThemeToggle() {
  const toggle = document.getElementById('theme-toggle');
  const label = document.getElementById('theme-toggle-label');
  if (!toggle || !label) return;

  const updateToggle = () => {
    const activeTheme = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
    const nextTheme = activeTheme === 'dark' ? 'light' : 'dark';
    const action = `Switch to ${nextTheme} mode`;
    label.textContent = `${nextTheme[0].toUpperCase()}${nextTheme.slice(1)} mode`;
    toggle.setAttribute('aria-label', action);
    toggle.setAttribute('title', action);
    toggle.setAttribute('aria-pressed', String(activeTheme === 'light'));
  };

  toggle.addEventListener('click', () => {
    const nextTheme = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
    document.documentElement.dataset.theme = nextTheme;
    try {
      localStorage.setItem('fz_theme', nextTheme);
    } catch (err) {
      console.error('Unable to save the theme preference:', err);
    }
    updateToggle();
    refreshChartsForCurrentTheme();
  });

  updateToggle();
}

function refreshChartsForCurrentTheme() {
  if (session.role === 'admin' && state.chartData.admin) {
    renderAdminCharts(state.chartData.admin);
  } else if (session.role === 'member' && state.chartData.member) {
    renderMemberCharts({ charts: state.chartData.member });
    if (state.memberProgress) renderMemberGoalsChart(state.memberProgress.goals || []);
  } else if (session.role === 'trainer' && state.chartData.trainer) {
    renderTrainerCharts({ charts: state.chartData.trainer });
  }
}

function applyRoleUI() {
  const role = session.role;
  document.body.dataset.portal = role;
  document.getElementById('user-display-name').textContent = session.displayName || 'User';
  document.getElementById('user-role-badge').textContent =
    role === 'admin' ? 'Admin' : role === 'trainer' ? 'Trainer' : 'Member';

  // Show/hide tabs and elements by role
  document.querySelectorAll('.admin-only').forEach(el => {
    el.classList.toggle('hidden', role !== 'admin');
  });
  document.querySelectorAll('.member-only').forEach(el => {
    el.classList.toggle('hidden', role !== 'member');
  });
  document.querySelectorAll('.trainer-only').forEach(el => {
    el.classList.toggle('hidden', role !== 'trainer');
  });

  if (role === 'admin') {
    document.getElementById('admin-actions')?.classList.remove('hidden');
  }

  // Set default active tab per role
  const firstTabMap = { admin: 'dashboard', member: 'my-overview', trainer: 'trainer-overview' };
  const firstTab = firstTabMap[role] || 'dashboard';
  activateTab(firstTab);
}

async function loadDataForRole() {
  if (session.role === 'admin') {
    await Promise.all([
      loadDashboardStats(), loadAnalyticsCharts(),
      loadPlans(), loadTrainers(), loadMembers(),
      loadPayments(), loadSessions(), loadAttendance()
    ]);
    populateDropdowns();
  } else if (session.role === 'member' && session.linkedId) {
    await loadMemberDashboard(session.linkedId);
    await loadMemberProfile(session.linkedId);
    await loadMemberWorkouts(session.linkedId);
    await loadMemberProgress(session.linkedId);
    await loadMemberRenewalInfo(session.linkedId);
    await loadMemberNotifications(session.linkedId);
    await loadMemberSupportTickets(session.linkedId);
    await loadTrainers();
    populateMemberTrainerDropdown();
  } else if (session.role === 'trainer' && session.linkedId) {
    await loadTrainerDashboard(session.linkedId);
    await loadTrainerMembers(session.linkedId);
    await loadTrainerAvailability(session.linkedId);
    await loadTrainerLibrary(session.linkedId);
    await loadTrainerAnnouncements(session.linkedId);
    await loadTrainerNotifications(session.linkedId);
  }
}

// ======================= TABS =======================
function setupTabs() {
  const nav = document.getElementById('nav-tabs');
  const toggle = document.getElementById('mobile-nav-toggle');
  toggle?.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', String(isOpen));
  });

  document.querySelectorAll('.nav-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      const tab = btn.dataset.tab;
      activateTab(tab);
      nav.classList.remove('is-open');
      toggle?.setAttribute('aria-expanded', 'false');
    });
  });
}

function activateTab(tab) {
  document.querySelectorAll('.nav-tab').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
  const btn = document.querySelector(`.nav-tab[data-tab="${tab}"]`);
  const pane = document.getElementById(`tab-${tab}`);
  if (btn) {
    btn.classList.add('active');
    btn.setAttribute('aria-current', 'page');
  }
  document.querySelectorAll('.nav-tab:not(.active)').forEach(b => b.removeAttribute('aria-current'));
  if (pane) pane.classList.add('active');

  requestAnimationFrame(() => {
    Object.values(state.charts).forEach(chart => {
      chart.resize();
    });
  });
}

function refreshRoleDashboard() {
  if (session.role === 'admin') {
    Promise.all([loadDashboardStats(), loadAnalyticsCharts()]);
  } else if (session.role === 'member' && session.linkedId) {
    loadMemberDashboard(session.linkedId);
  } else if (session.role === 'trainer' && session.linkedId) {
    loadTrainerDashboard(session.linkedId);
  }
}

// ======================= MODALS =======================
function setupModals() {
  document.querySelectorAll('[data-close]').forEach(el => {
    el.addEventListener('click', () => closeModal(el.dataset.close));
  });
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', e => {
      if (e.target === overlay) closeModal(overlay.id);
    });
  });
}

function openModal(id) {
  const el = document.getElementById(id);
  if (el) { el.classList.add('open'); document.body.style.overflow = 'hidden'; }
}
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) { el.classList.remove('open'); document.body.style.overflow = ''; }
}

// ======================= TOAST =======================
function toast(msg, type = 'success') {
  const c = document.getElementById('toast-container');
  if (!c) return;
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => t.remove(), 4500);
}

// ======================= ESCAPE & STATUS =======================
function esc(str) {
  if (!str) return '';
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function statusBadge(s) {
  const cls = s === 'ACTIVE' ? 'badge-active' : s === 'EXPIRING_SOON' ? 'badge-expiring' : 'badge-expired';
  const label = (s || '').replace('_', ' ');
  return `<span class="badge-status ${cls}">${label}</span>`;
}

// ==================== ADMIN: DASHBOARD STATS ====================
async function loadDashboardStats() {
  try {
    const res = await fetch(`${API}/dashboard/stats`, { headers: authHeaders() });
    if (!res.ok) throw new Error('Failed to fetch dashboard stats');
    state.stats = await res.json();

    document.getElementById('kpi-total-revenue').textContent =
      `$${state.stats.total_revenue.toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
    document.getElementById('kpi-active-members').textContent = state.stats.active_members;
    document.getElementById('kpi-expiring-members').textContent = state.stats.expiring_soon_members;
    document.getElementById('kpi-expired-members').textContent = state.stats.expired_members;
    document.getElementById('kpi-today-checkins').textContent = state.stats.today_checkins;

    renderExpiryActionCenter();
    renderRecentPayments();
    updateConnectionStatus(true);
  } catch (err) {
    updateConnectionStatus(false);
    console.error('Dashboard error:', err);
  }
}

function renderExpiryActionCenter() {
  const container = document.getElementById('expiring-members-list');
  if (!container) return;
  container.innerHTML = '';
  const list = state.stats?.expiring_members || [];
  if (!list.length) {
    container.innerHTML = `<div style="text-align:center;color:var(--white-muted);padding:2rem;">
      ✅ All member accounts are currently in good standing.</div>`;
    return;
  }
  list.forEach(m => {
    const row = document.createElement('div');
    row.className = 'alert-member-row';
    row.innerHTML = `
      <div>
        <div style="font-weight:800;font-size:0.88rem;">${esc(m.full_name)} ${statusBadge(m.status)}</div>
        <div class="text-sm text-muted" style="margin-top:0.2rem;">
          📅 Expires: <strong style="color:var(--white)">${m.expiry_date}</strong> &nbsp;|&nbsp; 📞 ${esc(m.phone)}
        </div>
      </div>
      <button class="btn btn-sky-outline btn-sm" onclick="openRenewalForMember('${m.id}')">💳 Renew</button>
    `;
    container.appendChild(row);
  });
}

function renderRecentPayments() {
  const container = document.getElementById('recent-payments-list');
  if (!container) return;
  container.innerHTML = '';
  const payments = state.stats?.recent_payments || [];
  if (!payments.length) {
    container.innerHTML = `<div style="text-align:center;color:var(--white-muted);padding:2rem;">No payments yet.</div>`;
    return;
  }
  payments.forEach(p => {
    const memberName = p.member?.full_name || p.members?.full_name || '—';
    const planName = p.plan?.name || p.membership_plans?.name || '—';
    const row = document.createElement('div');
    row.className = 'table-compact-row';
    row.innerHTML = `
      <div>
        <div style="font-weight:700;font-size:0.82rem;">${esc(memberName)}</div>
        <div class="text-sm text-muted">${esc(planName)} · ${p.payment_date}</div>
      </div>
      <div style="font-weight:800;color:var(--sky);font-size:0.9rem;">$${parseFloat(p.amount).toFixed(2)}</div>
    `;
    container.appendChild(row);
  });
}

// ==================== ANALYTICS CHARTS ====================
const EMPTY_CHART_PLUGIN = {
  id: 'fittrack-empty-state',
  afterDraw(chart) {
    if (chart.options.plugins?.['fittrack-empty-state'] === false) return;
    const datasets = chart.data.datasets || [];
    const hasActivity = datasets.some(dataset =>
      Array.isArray(dataset.data) && dataset.data.some(value => Number(value) > 0)
    );
    if (hasActivity || !chart.chartArea) return;

    const ctx = chart.ctx;
    const theme = getComputedStyle(document.body);
    ctx.save();
    ctx.fillStyle = theme.getPropertyValue('--white-muted').trim() || '#c5cee8';
    ctx.font = `500 12px ${theme.getPropertyValue('font-family') || 'sans-serif'}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(
      'No activity in this period',
      chart.chartArea.left + chart.chartArea.width / 2,
      chart.chartArea.top + chart.chartArea.height / 2
    );
    ctx.restore();
  }
};

let emptyChartPluginRegistered = false;

function applyChartDefaults() {
  if (typeof Chart === 'undefined') return false;
  if (!emptyChartPluginRegistered) {
    Chart.register(EMPTY_CHART_PLUGIN);
    emptyChartPluginRegistered = true;
  }
  const theme = getComputedStyle(document.body);
  Chart.defaults.color = theme.getPropertyValue('--white-muted').trim() || '#c5cee8';
  Chart.defaults.borderColor = theme.getPropertyValue('--chart-grid').trim() || 'rgba(197,206,232,0.16)';
  Chart.defaults.font.family = "'Plus Jakarta Sans', sans-serif";
  Chart.defaults.plugins.legend.labels.color = theme.getPropertyValue('--white-muted').trim() || '#c5cee8';
  Chart.defaults.plugins.legend.labels.usePointStyle = true;
  Chart.defaults.plugins.legend.labels.pointStyle = 'circle';
  Chart.defaults.plugins.legend.labels.boxWidth = 8;
  Chart.defaults.plugins.tooltip.backgroundColor = theme.getPropertyValue('--black-card').trim() || '#111b66';
  Chart.defaults.plugins.tooltip.titleColor = theme.getPropertyValue('--white').trim() || '#ffffff';
  Chart.defaults.plugins.tooltip.bodyColor = theme.getPropertyValue('--white-soft').trim() || '#ffffff';
  Chart.defaults.plugins.tooltip.borderColor = theme.getPropertyValue('--border').trim() || '#293b85';
  Chart.defaults.plugins.tooltip.borderWidth = 1;
  Chart.defaults.plugins.tooltip.padding = 12;
  Chart.defaults.plugins.tooltip.cornerRadius = 8;
  return true;
}

function chartAxisOptions(yPrefix = '', integerOnly = false, horizontal = false) {
  const theme = getComputedStyle(document.body);
  const tickColor = theme.getPropertyValue('--white-muted').trim() || '#c5cee8';
  const gridColor = theme.getPropertyValue('--chart-grid').trim() || 'rgba(197,206,232,0.16)';
  const valueScale = {
    beginAtZero: true,
    ticks: {
      color: tickColor,
      padding: 8,
      ...(integerOnly ? { precision: 0 } : {}),
      ...(yPrefix ? { callback: v => yPrefix + v } : {})
    },
    grid: { color: gridColor, drawBorder: false }
  };
  const categoryScale = {
    ticks: { color: tickColor, padding: 8 },
    grid: { display: false, drawBorder: false, color: gridColor }
  };
  return horizontal ? { x: valueScale, y: categoryScale } : { x: categoryScale, y: valueScale };
}

const CHART_PALETTES = {
  dark: {
    admin: {
      revenue: ['#E4C580'],
      memberStatus: ['#22D3EE', '#15DB95', '#E4C580', '#6578C5'],
      attendance: ['#22D3EE'],
      plans: ['#0D19A3', '#22D3EE', '#15DB95', '#E4C580', '#6578C5', '#F4E4C1'],
      trainers: ['#15DB95']
    },
    member: {
      attendance: ['#22D3EE'],
      sessions: ['#22D3EE', '#15DB95', '#E4C580', '#6578C5'],
      payments: ['#E4C580'],
      goals: ['#22D3EE', '#15DB95', '#E4C580', '#6578C5', '#0D19A3', '#F4E4C1']
    },
    trainer: {
      sessionStatus: ['#22D3EE', '#15DB95', '#E4C580', '#6578C5'],
      traineeLoad: ['#15DB95'],
      timeline: ['#22D3EE']
    }
  },
  light: {
    admin: {
      revenue: ['#0D19A3'],
      memberStatus: ['#0D19A3', '#15DB95', '#B8944F', '#6578C5'],
      attendance: ['#080F5B'],
      plans: ['#0D19A3', '#080F5B', '#B8944F', '#15DB95', '#22D3EE', '#6578C5'],
      trainers: ['#0D19A3']
    },
    member: {
      attendance: ['#0D19A3'],
      sessions: ['#0D19A3', '#15DB95', '#B8944F', '#6578C5'],
      payments: ['#B8944F'],
      goals: ['#0D19A3', '#15DB95', '#B8944F', '#22D3EE', '#6578C5', '#080F5B']
    },
    trainer: {
      sessionStatus: ['#0D19A3', '#15DB95', '#B8944F', '#6578C5'],
      traineeLoad: ['#0D19A3'],
      timeline: ['#080F5B']
    }
  }
};

function activeChartPalettes() {
  const theme = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
  return CHART_PALETTES[theme];
}

function chartDataWithPalette(chartData, palette) {
  if (!chartData || !Array.isArray(chartData.datasets)) return chartData;
  const surfaceColor = getComputedStyle(document.body).getPropertyValue('--black-card').trim() || '#111b66';
  return {
    ...chartData,
    datasets: chartData.datasets.map((dataset, datasetIndex) => {
      const baseColor = palette[datasetIndex % palette.length];
      const pointColors = Array.from(
        { length: Array.isArray(dataset.data) ? dataset.data.length : 1 },
        (_, index) => palette[index % palette.length]
      );
      const perPointColors = Array.isArray(dataset.backgroundColor);
      const fill = dataset.fill
        ? context => {
          const { ctx, chartArea } = context.chart;
          if (!chartArea) return baseColor;
          const red = parseInt(baseColor.slice(1, 3), 16);
          const green = parseInt(baseColor.slice(3, 5), 16);
          const blue = parseInt(baseColor.slice(5, 7), 16);
          const gradient = ctx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
          gradient.addColorStop(0, `rgba(${red},${green},${blue},0.3)`);
          gradient.addColorStop(1, `rgba(${red},${green},${blue},0.02)`);
          return gradient;
        }
        : baseColor;

      return {
        ...dataset,
        backgroundColor: perPointColors ? pointColors : fill,
        borderColor: perPointColors ? surfaceColor : baseColor,
        pointBackgroundColor: baseColor,
        pointBorderColor: baseColor,
        hoverBackgroundColor: perPointColors ? pointColors : baseColor,
        hoverBorderColor: perPointColors ? surfaceColor : baseColor
      };
    })
  };
}

async function loadAnalyticsCharts() {
  try {
    if (typeof Chart === 'undefined') {
      console.error('Chart.js library not loaded');
      return;
    }
    const res = await fetch(`${API}/analytics/charts`, { headers: authHeaders() });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      console.error('Charts API error:', res.status, errBody);
      return;
    }
    const data = await res.json();
    state.chartData.admin = data;
    renderAdminCharts(data);
  } catch (err) {
    console.error('Charts load error:', err);
  }
}

function renderAdminCharts(data) {
  if (!data || !applyChartDefaults()) return;

  const theme = getComputedStyle(document.body);
  const palettes = activeChartPalettes().admin;
  const chartText = theme.getPropertyValue('--white-soft').trim() || '#ffffff';
  const baseOpts = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { intersect: false, mode: 'index' },
    plugins: {
      legend: {
        display: false,
        labels: { color: chartText, usePointStyle: true, pointStyle: 'circle', boxWidth: 8, padding: 16 }
      },
      tooltip: {
        backgroundColor: theme.getPropertyValue('--black-card').trim() || '#111b66',
        titleColor: theme.getPropertyValue('--white').trim() || '#ffffff',
        bodyColor: chartText,
        borderColor: theme.getPropertyValue('--border').trim() || '#293b85',
        borderWidth: 1,
        padding: 12,
        cornerRadius: 8,
        displayColors: true
      }
    }
  };

  destroyChart('chart-revenue');
  const ctxRev = document.getElementById('chart-revenue')?.getContext('2d');
  if (ctxRev) {
    state.charts['chart-revenue'] = new Chart(ctxRev, {
      type: 'bar',
      data: chartDataWithPalette(data.revenue_by_month, palettes.revenue),
      options: { ...baseOpts, scales: chartAxisOptions('$', false, false) }
    });
  }

  destroyChart('chart-member-status');
  const ctxStatus = document.getElementById('chart-member-status')?.getContext('2d');
  if (ctxStatus) {
    state.charts['chart-member-status'] = new Chart(ctxStatus, {
      type: 'doughnut',
      data: chartDataWithPalette(data.member_status_distribution, palettes.memberStatus),
      options: {
        ...baseOpts,
        plugins: {
          ...baseOpts.plugins,
          legend: {
            display: true,
            position: 'bottom',
            labels: { color: chartText, usePointStyle: true, pointStyle: 'circle', boxWidth: 8, padding: 16 }
          }
        },
        cutout: '68%'
      }
    });
  }

  destroyChart('chart-attendance');
  const ctxAtt = document.getElementById('chart-attendance')?.getContext('2d');
  if (ctxAtt) {
    state.charts['chart-attendance'] = new Chart(ctxAtt, {
      type: 'line',
      data: chartDataWithPalette(data.daily_attendance_7d, palettes.attendance),
      options: {
        ...baseOpts,
        scales: chartAxisOptions('', true, false),
        elements: { line: { tension: 0.35, borderWidth: 2.5 }, point: { radius: 3, hoverRadius: 5 } }
      }
    });
  }

  destroyChart('chart-plans');
  const ctxPlans = document.getElementById('chart-plans')?.getContext('2d');
  if (ctxPlans) {
    state.charts['chart-plans'] = new Chart(ctxPlans, {
      type: 'doughnut',
      data: chartDataWithPalette(data.plan_popularity, palettes.plans),
      options: {
        ...baseOpts,
        plugins: {
          ...baseOpts.plugins,
          legend: {
            display: true,
            position: 'bottom',
            labels: { color: chartText, usePointStyle: true, pointStyle: 'circle', boxWidth: 8, padding: 16 }
          }
        },
        cutout: '68%'
      }
    });
  }

  destroyChart('chart-trainers');
  const ctxTrn = document.getElementById('chart-trainers')?.getContext('2d');
  if (ctxTrn) {
    state.charts['chart-trainers'] = new Chart(ctxTrn, {
      type: 'bar',
      data: chartDataWithPalette(data.trainer_session_load, palettes.trainers),
      options: {
        ...baseOpts,
        indexAxis: 'y',
        scales: chartAxisOptions('', true, true)
      }
    });
  }
}

function destroyChart(id) {
  if (state.charts[id]) {
    state.charts[id].destroy();
    delete state.charts[id];
  }
}

// ==================== MEMBERS MANAGEMENT ====================
async function loadMembers() {
  try {
    const res = await fetch(`${API}/members`, { headers: authHeaders() });
    state.members = await res.json();
    document.getElementById('members-count-badge').textContent = state.members.length;
    renderMembersTable(state.members);
  } catch (err) {
    console.error('Load members error:', err);
  }
}

function renderMembersTable(members) {
  const tbody = document.getElementById('members-table-body');
  if (!tbody) return;
  const filter = state.currentMemberFilter;
  const filtered = filter === 'ALL' ? members : members.filter(m => m.status === filter);

  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--white-muted);padding:2rem;">No members matching filter.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtered.map(m => {
    const planName = m.plan?.name || (m.membership_plans && m.membership_plans.name) || '—';
    const trainerName = m.trainer?.full_name || (m.trainers && m.trainers.full_name) || 'None';
    return `<tr>
      <td style="font-weight:700;">${esc(m.full_name)}</td>
      <td class="text-sm">${esc(m.email)}</td>
      <td class="text-sm">${esc(m.phone)}</td>
      <td class="text-sm text-sky font-bold">${esc(planName)}</td>
      <td class="font-mono text-sm">${m.expiry_date || '—'}</td>
      <td>${statusBadge(m.status)}</td>
      <td class="action-cell">
        <div class="action-buttons">
        <button class="btn btn-sky-outline btn-sm" onclick="openRenewalForMember('${m.id}')">💳 Renew</button>
        <button class="btn btn-delete btn-sm" onclick="deleteMember('${m.id}')">Delete</button>
        </div>
      </td>
    </tr>`;
  }).join('');
}

window.editMember = function(memberId) {
  const m = state.members.find(x => x.id === memberId);
  if (!m) return;
  document.getElementById('member-modal-title').textContent = 'Edit Member Profile';
  document.getElementById('member-edit-id').value = m.id;
  document.getElementById('member-name').value = m.full_name;
  document.getElementById('member-email').value = m.email;
  document.getElementById('member-phone').value = m.phone;
  document.getElementById('member-emergency').value = m.emergency_contact || '';
  document.getElementById('member-address').value = m.address || '';
  document.getElementById('member-plan').value = m.current_plan_id || '';
  document.getElementById('member-trainer').value = m.assigned_trainer_id || '';
  document.getElementById('member-notes').value = m.notes || '';
  const payFields = document.getElementById('enrollment-payment-fields');
  if (payFields) payFields.style.display = 'none';
  openModal('member-modal');
};

window.deleteMember = async function(memberId) {
  const member = state.members.find(item => item.id === memberId);
  const memberName = member?.full_name || 'this member';
  if (!confirm(`Permanently delete ${memberName}? Related payments, attendance, and training-session records may also be removed.`)) return;

  try {
    const res = await fetch(`${API}/members/${memberId}`, {
      method: 'DELETE',
      headers: authHeaders()
    });
    if (!res.ok) {
      const error = await res.json().catch(() => ({}));
      throw new Error(error.detail || 'Member deletion failed.');
    }
    toast(`${memberName} deleted.`);
    await Promise.all([
      loadMembers(),
      loadDashboardStats(),
      loadAnalyticsCharts(),
      loadPayments(),
      loadSessions(),
      loadAttendance()
    ]);
    populateDropdowns();
  } catch (err) {
    toast(err.message, 'error');
  }
};

// ==================== PAYMENTS AUDIT ====================
async function loadPayments() {
  try {
    const res = await fetch(`${API}/payments`, { headers: authHeaders() });
    state.payments = await res.json();
    document.getElementById('payments-count-badge').textContent = state.payments.length;
    renderPaymentsTable();
  } catch (err) {
    console.error('Load payments error:', err);
  }
}

function renderPaymentsTable() {
  const tbody = document.getElementById('payments-table-body');
  if (!tbody) return;
  if (!state.payments.length) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--white-muted);padding:2rem;">No payments found.</td></tr>`;
    return;
  }
  tbody.innerHTML = state.payments.map(p => {
    const memberName = (p.members && p.members.full_name) || (p.member && p.member.full_name) || '—';
    const planName = (p.membership_plans && p.membership_plans.name) || (p.plan && p.plan.name) || '—';
    return `<tr>
      <td class="font-mono text-sm text-sky font-bold">${esc(p.receipt_number)}</td>
      <td style="font-weight:700;">${esc(memberName)}</td>
      <td class="text-sm">${p.payment_date}</td>
      <td class="text-sm">${esc(planName)}</td>
      <td style="font-weight:800;color:var(--sky);">$${parseFloat(p.amount).toFixed(2)}</td>
      <td class="text-sm">${esc(p.payment_method)}</td>
      <td>
        <button class="btn btn-sky-outline btn-sm" onclick="openReceiptModal('${p.id}')">🧾 Receipt</button>
      </td>
    </tr>`;
  }).join('');
}

// ==================== SESSIONS ====================
async function loadSessions() {
  try {
    const res = await fetch(`${API}/training-sessions`, { headers: authHeaders() });
    state.sessions = await res.json();
    document.getElementById('sessions-count-badge').textContent = state.sessions.length;
    renderSessionsTable();
  } catch (err) {
    console.error('Load sessions error:', err);
  }
}

function renderSessionsTable() {
  const tbody = document.getElementById('sessions-table-body');
  if (!tbody) return;
  if (!state.sessions.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--white-muted);padding:2rem;">No sessions found.</td></tr>`;
    return;
  }
  tbody.innerHTML = state.sessions.map(s => {
    const memberName = (s.members && s.members.full_name) || (s.member && s.member.full_name) || '—';
    const trainerName = (s.trainers && s.trainers.full_name) || (s.trainer && s.trainer.full_name) || '—';
    const time = `${(s.start_time || '').substring(0,5)} – ${(s.end_time || '').substring(0,5)}`;
    const sCls = s.status === 'Scheduled' ? 'badge-active' : s.status === 'Completed' ? 'badge-expiring' : 'badge-expired';
    return `<tr>
      <td class="font-mono text-sm">${s.session_date}</td>
      <td class="font-mono text-sm text-sky">${time}</td>
      <td style="font-weight:700;">${esc(trainerName)}</td>
      <td style="font-weight:700;">${esc(memberName)}</td>
      <td class="text-sm text-muted">${s.topic ? esc(s.topic).substring(0,35) : '—'}</td>
      <td><span class="badge-status ${sCls}">${esc(s.status)}</span></td>
    </tr>`;
  }).join('');
}

// ==================== ATTENDANCE ====================
async function loadAttendance() {
  try {
    const res = await fetch(`${API}/attendance`, { headers: authHeaders() });
    state.attendance = await res.json();
    document.getElementById('attendance-count-badge').textContent = state.attendance.length;
    renderAttendanceTable();
  } catch (err) {
    console.error('Load attendance error:', err);
  }
}

function renderAttendanceTable() {
  const tbody = document.getElementById('attendance-table-body');
  if (!tbody) return;
  if (!state.attendance.length) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--white-muted);padding:2rem;">No attendance records found.</td></tr>`;
    return;
  }
  tbody.innerHTML = state.attendance.map(a => {
    const memberName = a.member?.full_name || a.members?.full_name || '—';
    const expiry = a.member?.expiry_date || a.members?.expiry_date || '—';
    const checkTime = new Date(a.check_in_time).toLocaleString();
    const ms = a.membership_status_at_checkin;
    const access = ms === 'EXPIRED'
      ? `<span class="badge-status badge-denied">❌ Access Denied</span>`
      : `<span class="badge-status badge-access">✅ Access Granted</span>`;
    return `<tr>
      <td class="font-mono text-sm">${checkTime}</td>
      <td style="font-weight:700;">${esc(memberName)}</td>
      <td>${statusBadge(ms)}</td>
      <td class="font-mono text-sm">${expiry}</td>
      <td>${access}</td>
    </tr>`;
  }).join('');
}

// ==================== PLANS & TRAINERS CRUD ====================
async function loadPlans() {
  try {
    const res = await fetch(`${API}/plans`, { headers: authHeaders() });
    state.plans = await res.json();
    renderPlans();
  } catch (err) {
    console.error('Load plans error:', err);
  }
}

function renderPlans() {
  const container = document.getElementById('plans-container');
  if (!container) return;
  if (!state.plans.length) {
    container.innerHTML = `<div class="text-muted text-sm">No plans found. Click "+ New Plan" above to create one.</div>`;
    return;
  }
  container.innerHTML = state.plans.map(p => `
    <div class="plan-card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.4rem;">
        <div style="font-weight:800;color:var(--white);">${esc(p.name)}</div>
        <div style="font-size:1.3rem;font-weight:900;color:var(--sky);">$${parseFloat(p.price).toFixed(0)}</div>
      </div>
      <div class="text-sm text-muted">${p.duration_days} days &nbsp;|&nbsp; ${esc(p.description || 'No description')}</div>
      <div style="margin-top:0.75rem; display:flex; justify-content:space-between; align-items:center; gap:0.75rem; flex-wrap:wrap;">
        <span class="badge-status ${p.is_active ? 'badge-active' : 'badge-expired'}">${p.is_active ? 'Active' : 'Inactive'}</span>
        <div class="action-buttons">
          <button class="btn btn-sky-outline btn-sm" onclick="editPlan('${p.id}')">✏️ Edit</button>
          <button class="btn btn-delete btn-sm" onclick="deletePlan('${p.id}')">🗑️ Delete</button>
        </div>
      </div>
    </div>
  `).join('');
}

window.editPlan = function(planId) {
  const p = state.plans.find(x => x.id === planId);
  if (!p) return;
  document.getElementById('plan-modal-title').textContent = 'Edit Membership Plan';
  document.getElementById('plan-edit-id').value = p.id;
  document.getElementById('plan-name-input').value = p.name;
  document.getElementById('plan-price-input').value = p.price;
  document.getElementById('plan-duration-input').value = p.duration_days;
  document.getElementById('plan-desc-input').value = p.description || '';
  openModal('plan-modal');
};

window.deletePlan = async function(planId) {
  if (!confirm('Are you sure you want to delete or deactivate this plan?')) return;
  try {
    const res = await fetch(`${API}/plans/${planId}`, { method: 'DELETE', headers: authHeaders() });
    const data = await res.json();
    toast(data.message || 'Plan updated.');
    await loadPlans();
    populateDropdowns();
  } catch (err) {
    toast(err.message, 'error');
  }
};

async function loadTrainers() {
  try {
    const res = await fetch(`${API}/trainers`, { headers: authHeaders() });
    state.trainers = await res.json();
    renderTrainers();
  } catch (err) {
    console.error('Load trainers error:', err);
  }
}

function renderTrainers() {
  const container = document.getElementById('trainers-container');
  if (!container) return;
  if (!state.trainers.length) {
    container.innerHTML = `<div class="text-muted text-sm">No trainers found. Click "+ New Trainer" above to register one.</div>`;
    return;
  }
  container.innerHTML = state.trainers.map(t => `
    <div class="trainer-card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.3rem;">
        <div style="font-weight:800;color:var(--white);">${esc(t.full_name)}</div>
        <span class="badge-status ${t.is_available ? 'badge-active' : 'badge-expired'}">${t.is_available ? 'Available' : 'Unavailable'}</span>
      </div>
      <div class="text-sm" style="color:var(--sky);font-weight:600;">${esc(t.specialization)}</div>
      <div class="text-sm text-muted" style="margin-top:0.3rem;">${esc(t.email)} &nbsp;·&nbsp; ${esc(t.phone)}</div>
      <div class="action-buttons">
        <button class="btn btn-sky-outline btn-sm" onclick="editTrainer('${t.id}')">✏️ Edit</button>
        <button class="btn btn-delete btn-sm" onclick="deleteTrainer('${t.id}')">Delete</button>
      </div>
    </div>
  `).join('');
}

window.editTrainer = function(trainerId) {
  const t = state.trainers.find(x => x.id === trainerId);
  if (!t) return;
  document.getElementById('trainer-modal-title').textContent = 'Edit Trainer Profile';
  document.getElementById('trainer-edit-id').value = t.id;
  document.getElementById('trainer-name-input').value = t.full_name;
  document.getElementById('trainer-email-input').value = t.email;
  document.getElementById('trainer-phone-input').value = t.phone;
  document.getElementById('trainer-spec-input').value = t.specialization;
  openModal('trainer-modal');
};

window.deleteTrainer = async function(trainerId) {
  const trainer = state.trainers.find(item => item.id === trainerId);
  const trainerName = trainer?.full_name || 'this trainer';
  if (!confirm(`Permanently delete ${trainerName}? Assigned members will be unassigned, and this trainer's training sessions will be deleted.`)) return;
  try {
    const res = await fetch(`${API}/trainers/${trainerId}`, { method: 'DELETE', headers: authHeaders() });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || data.message || 'Trainer deletion failed.');
    toast(data.message || `${trainerName} deleted.`);
    await Promise.all([loadTrainers(), loadMembers(), loadDashboardStats(), loadAnalyticsCharts(), loadSessions()]);
    populateDropdowns();
  } catch (err) {
    toast(err.message, 'error');
  }
};

// ==================== MEMBER DASHBOARD (10 FULL FEATURES) ====================
async function loadMemberDashboard(memberId) {
  try {
    const res = await fetch(`${API}/members/${memberId}/my-dashboard`, { headers: authHeaders() });
    if (!res.ok) throw new Error('Could not load member dashboard');
    const data = await res.json();
    state.memberData = data;
    const m = data.member;
    const plan = m.membership_plans || m.plan;

    // Feature 1: Digital Membership Card
    document.getElementById('card-disp-login-id').textContent = session.loginId || 'FZ-MEM-001';
    document.getElementById('card-disp-name').textContent = m.full_name;
    document.getElementById('card-disp-plan').textContent = plan ? plan.name : 'Standard Access';
    document.getElementById('card-disp-expiry').textContent = m.expiry_date || 'N/A';
    const cardStatusEl = document.getElementById('card-disp-status');
    if (cardStatusEl) {
      cardStatusEl.textContent = m.status;
      cardStatusEl.className = 'badge-status ' + (m.status === 'ACTIVE' ? 'badge-active' : m.status === 'EXPIRING_SOON' ? 'badge-expiring' : 'badge-expired');
    }

    // Days Remaining Countdown
    if (m.expiry_date) {
      const today = new Date();
      const exp = new Date(m.expiry_date);
      const diffTime = exp - today;
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      const daysEl = document.getElementById('member-days-remaining-num');
      if (daysEl) {
        daysEl.textContent = diffDays > 0 ? diffDays : '0';
        document.getElementById('member-status-explanation').textContent =
          diffDays > 7 ? `Your membership cycle is active with ${diffDays} days remaining.` :
          diffDays > 0 ? `⚠️ Membership expires in ${diffDays} day(s). Renew now to prevent interruption.` :
          '🛑 Your membership has expired. Please renew below.';
      }
    }

    // KPI Summary
    const kpiGrid = document.getElementById('member-kpi-grid');
    if (kpiGrid) {
      kpiGrid.innerHTML = `
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Membership Status</span>${metricIconMarkup('calendar')}</div>
          <div style="margin-top:0.5rem;">${statusBadge(m.status)}</div>
          <div class="metric-subtext" style="margin-top:0.5rem;">Expires: ${m.expiry_date || 'N/A'}</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Active Plan</span>${metricIconMarkup('plan')}</div>
          <div style="font-size:1.1rem;font-weight:800;color:var(--sky);margin-top:0.3rem;">${plan ? esc(plan.name) : '—'}</div>
          <div class="metric-subtext">${plan ? plan.duration_days + ' days access' : ''}</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Personal Sessions</span>${metricIconMarkup('sessions')}</div>
          <div class="metric-value metric-sky">${data.recent_sessions.length}</div>
          <div class="metric-subtext">Booked personal sessions</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Payment Receipts</span>${metricIconMarkup('payment')}</div>
          <div class="metric-value metric-sky">${data.payment_history.length}</div>
          <div class="metric-subtext">Official receipts on record</div>
        </div>
      `;
    }

    // Upcoming sessions table
    renderMemberSessionsTable(data.recent_sessions.slice(0, 5), 'member-sessions-body');
    renderMemberSessionsTable(data.recent_sessions, 'member-all-sessions-body', true);
    renderMemberAttendanceTable(data.recent_attendance);
    renderMemberPaymentsTable(data.payment_history);

    // Next Session Info
    const upcoming = data.recent_sessions.filter(s => s.status === 'Scheduled');
    const nextBox = document.getElementById('member-next-session-box');
    if (nextBox) {
      if (upcoming.length > 0) {
        const next = upcoming[0];
        const trName = next.trainer?.full_name || next.trainers?.full_name || 'Assigned Trainer';
        nextBox.innerHTML = `<strong>${next.session_date} at ${(next.start_time || '').substring(0,5)}</strong> with <em>${esc(trName)}</em><br><span style="color:var(--sky);">${esc(next.topic || 'General Training')}</span>`;
      } else {
        nextBox.textContent = 'No sessions scheduled for today.';
      }
    }

    // Render live Member Dashboard charts
    renderMemberCharts(data);
  } catch (err) {
    toast(err.message, 'error');
  }
}

function renderMemberCharts(data) {
  if (!applyChartDefaults() || !data?.charts) return;
  const charts = data.charts;
  const palettes = activeChartPalettes().member;
  state.chartData.member = charts;

  destroyChart('chart-member-attendance');
  const ctxAtt = document.getElementById('chart-member-attendance')?.getContext('2d');
  if (ctxAtt && charts.attendance_trend) {
    state.charts['chart-member-attendance'] = new Chart(ctxAtt, {
      type: 'bar',
      data: chartDataWithPalette(charts.attendance_trend, palettes.attendance),
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: chartAxisOptions('', true, false)
      }
    });
  }

  destroyChart('chart-member-sessions');
  const ctxSes = document.getElementById('chart-member-sessions')?.getContext('2d');
  if (ctxSes && charts.session_breakdown) {
    state.charts['chart-member-sessions'] = new Chart(ctxSes, {
      type: 'doughnut',
      data: chartDataWithPalette(charts.session_breakdown, palettes.sessions),
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: true, position: 'bottom', labels: { color: getComputedStyle(document.body).getPropertyValue('--white-soft').trim(), padding: 14 } }
        },
        cutout: '62%'
      }
    });
  }

  destroyChart('chart-member-payments');
  const ctxPay = document.getElementById('chart-member-payments')?.getContext('2d');
  if (ctxPay && charts.payment_history_chart) {
    state.charts['chart-member-payments'] = new Chart(ctxPay, {
      type: 'line',
      data: chartDataWithPalette(charts.payment_history_chart, palettes.payments),
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: chartAxisOptions('$', false, false)
      }
    });
  }
}

// Feature 2: My Profile
async function loadMemberProfile(memberId) {
  try {
    const res = await fetch(`${API}/members/${memberId}`, { headers: authHeaders() });
    if (!res.ok) return;
    const m = await res.json();
    document.getElementById('prof-full-name').value = m.full_name || '';
    document.getElementById('prof-email').value = m.email || '';
    document.getElementById('prof-phone').value = m.phone || '';
    document.getElementById('prof-emergency').value = m.emergency_contact || '';
    document.getElementById('prof-address').value = m.address || '';
    document.getElementById('prof-notes').value = m.notes || '';
  } catch (err) {
    console.error('Profile load error:', err);
  }
}

// Feature 4: My Workout Plan
async function loadMemberWorkouts(memberId) {
  try {
    const res = await fetch(`${API}/members/${memberId}/workout-plans`, { headers: authHeaders() });
    const plans = await res.json();
    const container = document.getElementById('member-workout-plans-container');
    if (!container) return;

    if (!plans.length) {
      container.innerHTML = `<div class="text-muted text-sm" style="padding:1.5rem; text-align:center;">
        🏋️ No custom workout routine assigned yet. Your personal trainer will assign your customized workout plan shortly!
      </div>`;
    } else {
      container.innerHTML = plans.map(p => {
        const exercises = p.exercises || [];
        // Group exercises by day_of_week
        const byDay = {};
        exercises.forEach(ex => {
          byDay[ex.day_of_week] = byDay[ex.day_of_week] || [];
          byDay[ex.day_of_week].push(ex);
        });

        const daysHtml = Object.keys(byDay).map(day => `
          <div class="workout-day-card">
            <div class="workout-day-header">
              <span class="workout-day-title">📅 ${esc(day)}</span>
              <span class="text-sm text-muted">${byDay[day].length} Exercises</span>
            </div>
            <div>
              ${byDay[day].map(ex => `
                <div class="exercise-row-item">
                  <input type="checkbox" class="exercise-check-box" data-ex-name="${esc(ex.exercise_name)}" data-ex-sets="${ex.sets}" data-ex-reps="${ex.reps}" onchange="toggleExerciseCompletion(this)">
                  <div>
                    <div class="exercise-name-text">${esc(ex.exercise_name)}</div>
                    <div class="text-sm text-muted">${esc(ex.category || 'General')}</div>
                  </div>
                  <span class="exercise-spec-badge">${ex.sets} Sets</span>
                  <span class="exercise-spec-badge">${ex.reps} Reps</span>
                  <span class="exercise-spec-badge">⏱️ ${ex.rest_seconds}s Rest</span>
                  <span class="text-sm text-sky font-bold" id="badge-comp-${esc(ex.exercise_name).replace(/[^a-zA-Z0-9]/g,'')}">Pending</span>
                </div>
              `).join('')}
            </div>
          </div>
        `).join('');

        return `
          <div style="margin-bottom:1.5rem; padding:1.25rem; background:var(--black-elev); border-radius:var(--radius-md); border:1px solid var(--border);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
              <h3 style="color:var(--white);">${esc(p.title)}</h3>
              <span class="badge-status badge-active">Active Routine</span>
            </div>
            <div class="text-sm text-muted" style="margin-bottom:1rem;">
              <strong>Goal:</strong> ${esc(p.goal || 'Hypertrophy & Conditioning')} &nbsp;|&nbsp; 
              <em>${esc(p.notes || 'Execute form with controlled tempo')}</em>
            </div>
            ${daysHtml}
          </div>
        `;
      }).join('');
    }

    // Load workout logs
    const logsRes = await fetch(`${API}/members/${memberId}/workout-logs`, { headers: authHeaders() });
    const logs = await logsRes.json();
    const logsTbody = document.getElementById('member-workout-logs-body');
    if (logsTbody) {
      if (!logs.length) {
        logsTbody.innerHTML = `<tr><td colspan="4" style="text-align:center;color:var(--white-muted);padding:1.5rem;">No completed exercises logged yet. Check off exercises above to record your session!</td></tr>`;
      } else {
        logsTbody.innerHTML = logs.map(l => `
          <tr>
            <td class="font-mono text-sm">${l.completed_date}</td>
            <td style="font-weight:700; color:var(--white);">${esc(l.exercise_name)}</td>
            <td class="font-mono text-sky font-bold">${l.sets_done}</td>
            <td class="font-mono text-sky font-bold">${l.reps_done}</td>
          </tr>
        `).join('');
      }
    }
  } catch (err) {
    console.error('Workouts load error:', err);
  }
}

window.toggleExerciseCompletion = async function(checkbox) {
  if (!checkbox.checked) return;
  const exName = checkbox.dataset.exName;
  const sets = parseInt(checkbox.dataset.exSets) || 3;
  const reps = parseInt(checkbox.dataset.exReps) || 10;
  try {
    const res = await fetch(`${API}/members/${session.linkedId}/workout-logs`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({
        exercise_name: exName,
        sets_done: sets,
        reps_done: reps
      })
    });
    if (!res.ok) throw new Error('Failed to record completion');
    toast(`✅ "${exName}" completed & logged!`);
    const badgeKey = exName.replace(/[^a-zA-Z0-9]/g,'');
    const badge = document.getElementById(`badge-comp-${badgeKey}`);
    if (badge) {
      badge.textContent = 'Completed ✅';
      badge.style.color = 'var(--white)';
    }
    await loadMemberWorkouts(session.linkedId);
    await loadMemberProgress(session.linkedId);
  } catch (err) {
    checkbox.checked = false;
    toast(err.message, 'error');
  }
};

// Feature 5: Progress & Goals
async function loadMemberProgress(memberId) {
  try {
    const res = await fetch(`${API}/members/${memberId}/progress`, { headers: authHeaders() });
    const prog = await res.json();
    state.memberProgress = prog;
    document.getElementById('prog-total-checkins').textContent = prog.total_checkins;
    document.getElementById('prog-completed-exercises').textContent = prog.completed_exercises;
    document.getElementById('prog-completed-sessions').textContent = prog.completed_sessions;

    const goalsContainer = document.getElementById('member-goals-container');
    if (goalsContainer) {
      const goals = prog.goals || [];
      if (!goals.length) {
        goalsContainer.innerHTML = `<div class="text-muted text-sm" style="padding:1rem;">No goals set yet. Use the form below to set your fitness milestones!</div>`;
      } else {
        goalsContainer.innerHTML = goals.map(g => `
          <div style="margin-bottom:1.25rem; padding:1rem; background:var(--black-elev); border-radius:var(--radius-md); border:1px solid var(--border);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
              <strong style="color:var(--white);">${esc(g.goal_text)}</strong>
              <span class="text-sky font-bold text-sm">${g.progress_pct}%</span>
            </div>
            <div style="height:8px; background:var(--black-hover); border-radius:4px; overflow:hidden;">
              <div style="width:${Math.min(100, Math.max(0, g.progress_pct))}%; height:100%; background:var(--sky); border-radius:4px;"></div>
            </div>
            <div class="text-sm text-muted" style="margin-top:0.4rem;">Target: ${g.target_date || 'Ongoing'} &nbsp;·&nbsp; Status: ${g.status}</div>
          </div>
        `).join('');
      }
      renderMemberGoalsChart(goals);
    }
  } catch (err) {
    console.error('Progress load error:', err);
  }
}

function renderMemberGoalsChart(goals) {
  if (!applyChartDefaults()) return;
  destroyChart('chart-member-goals');
  const ctx = document.getElementById('chart-member-goals')?.getContext('2d');
  if (!ctx) return;

  const palettes = activeChartPalettes().member;
  const labels = goals.length ? goals.map(g => (g.goal_text || 'Goal').slice(0, 28)) : ['No Goals Yet'];
  const values = goals.length ? goals.map(g => Math.min(100, Math.max(0, Number(g.progress_pct) || 0))) : [0];
  const theme = getComputedStyle(document.body);
  const tickColor = theme.getPropertyValue('--white-muted').trim() || '#c5cee8';
  const gridColor = theme.getPropertyValue('--chart-grid').trim() || 'rgba(197,206,232,0.16)';

  state.charts['chart-member-goals'] = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Progress (%)',
        data: values,
        backgroundColor: labels.map((_, i) => palettes.goals[i % palettes.goals.length]),
        borderColor: getComputedStyle(document.body).getPropertyValue('--black-card').trim(),
        borderWidth: 1,
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: 'y',
      plugins: { legend: { display: false }, 'fittrack-empty-state': false },
      scales: {
        x: { beginAtZero: true, max: 100, ticks: { color: tickColor, callback: v => v + '%' }, grid: { color: gridColor, drawBorder: false } },
        y: { ticks: { color: tickColor }, grid: { display: false, color: gridColor, drawBorder: false } }
      }
    }
  });
}

// Feature 6: Membership & Renewal
async function loadMemberRenewalInfo(memberId) {
  try {
    const res = await fetch(`${API}/members/${memberId}/renewal-info`, { headers: authHeaders() });
    const info = await res.json();
    const m = info.member;
    const plan = m.membership_plans;

    document.getElementById('renew-current-plan-name').textContent = plan ? plan.name : 'Standard Access';
    document.getElementById('renew-current-plan-desc').textContent = plan ? `${plan.duration_days} days · $${parseFloat(plan.price).toFixed(2)}` : '';
    document.getElementById('renew-expiry-countdown-big').textContent = `${info.days_left} Days Remaining`;
    document.getElementById('renew-expiry-date-label').textContent = `Official Expiry Date: ${m.expiry_date || 'N/A'}`;

    const plansGrid = document.getElementById('member-renewal-plans-grid');
    const selectPlan = document.getElementById('renewal-select-plan');
    if (plansGrid && info.available_plans) {
      plansGrid.innerHTML = info.available_plans.map(p => `
        <div class="plan-card">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.4rem;">
            <div style="font-weight:800;color:var(--white);">${esc(p.name)}</div>
            <div style="font-size:1.3rem;font-weight:900;color:var(--sky);">$${parseFloat(p.price).toFixed(0)}</div>
          </div>
          <div class="text-sm text-muted">${p.duration_days} days · ${esc(p.description || '')}</div>
          <button type="button" class="btn btn-sky-outline btn-sm btn-block" style="margin-top:0.75rem;" onclick="prefillRenewalPlan('${p.id}')">Select this Plan</button>
        </div>
      `).join('');
    }
    if (selectPlan && info.available_plans) {
      selectPlan.innerHTML = `<option value="">-- Choose Plan --</option>` +
        info.available_plans.map(p => `<option value="${p.id}">${esc(p.name)} ($${parseFloat(p.price).toFixed(0)} / ${p.duration_days}d)</option>`).join('');
    }
  } catch (err) {
    console.error('Renewal info load error:', err);
  }
}

window.prefillRenewalPlan = function(planId) {
  const sel = document.getElementById('renewal-select-plan');
  if (sel) {
    sel.value = planId;
    sel.scrollIntoView({ behavior: 'smooth' });
    toast('Plan selected! Click Submit Renewal Request below.');
  }
};

// Feature 10: Notifications
async function loadMemberNotifications(memberId) {
  try {
    const res = await fetch(`${API}/notifications?role=member&recipient_id=${memberId}`, { headers: authHeaders() });
    const notifications = await res.json();
    const container = document.getElementById('member-notifications-container');
    if (!container) return;
    if (!notifications.length) {
      container.innerHTML = `<div class="text-muted text-sm" style="padding:1.5rem; text-align:center;">🔔 You're all caught up! No unread notifications.</div>`;
      return;
    }
    container.innerHTML = notifications.map(n => `
      <div class="notification-card-item ${n.is_read ? '' : 'unread'}">
        <div>
          <div style="font-weight:800; color:var(--white); font-size:0.9rem;">${esc(n.title)}</div>
          <div class="text-sm" style="color:var(--white-soft); margin-top:0.25rem;">${esc(n.message)}</div>
          <div class="text-sm text-muted font-mono" style="margin-top:0.3rem;">${new Date(n.created_at).toLocaleString()}</div>
        </div>
        ${!n.is_read ? `<button class="btn btn-sky-outline btn-sm" onclick="markNotificationAsRead('${n.id}', this)">Mark Read</button>` : `<span class="text-sm text-muted">✓ Read</span>`}
      </div>
    `).join('');
  } catch (err) {
    console.error('Notifications load error:', err);
  }
}

window.markNotificationAsRead = async function(notifId, btn) {
  try {
    await fetch(`${API}/notifications/${notifId}/read`, { method: 'PUT', headers: authHeaders() });
    btn.parentElement.classList.remove('unread');
    btn.outerHTML = `<span class="text-sm text-muted">✓ Read</span>`;
    toast('Notification marked as read');
  } catch (err) {
    toast(err.message, 'error');
  }
};

// Feature 11: Support Center
async function loadMemberSupportTickets(memberId) {
  try {
    const res = await fetch(`${API}/support-tickets?member_id=${memberId}`, { headers: authHeaders() });
    const tickets = await res.json();
    const container = document.getElementById('member-tickets-container');
    if (!container) return;
    if (!tickets.length) {
      container.innerHTML = `<div class="text-muted text-sm" style="padding:1.5rem; text-align:center;">No tickets submitted yet. Have a question? Submit the form on the left.</div>`;
      return;
    }
    container.innerHTML = tickets.map(t => `
      <div style="padding:1.25rem; background:var(--black-elev); border-radius:var(--radius-md); border:1px solid var(--border); margin-bottom:1rem;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
          <strong style="color:var(--white); font-size:0.95rem;">${esc(t.subject)}</strong>
          <span class="badge-status ${t.status === 'RESOLVED' ? 'badge-active' : 'badge-expiring'}">${esc(t.status)}</span>
        </div>
        <div class="text-sm text-sky font-bold" style="margin-bottom:0.3rem;">[${esc(t.category)}]</div>
        <p class="text-sm text-muted">${esc(t.message)}</p>
        ${t.admin_reply ? `
          <div class="ticket-response-box">
            <strong style="color:var(--sky);">Gym Staff Response:</strong>
            <p style="margin-top:0.25rem; color:var(--white-soft);">${esc(t.admin_reply)}</p>
          </div>
        ` : `<div class="text-sm text-muted" style="margin-top:0.5rem; font-style:italic;">⏳ Awaiting response from gym front desk...</div>`}
      </div>
    `).join('');
  } catch (err) {
    console.error('Support tickets load error:', err);
  }
}

function populateMemberTrainerDropdown() {
  const sel = document.getElementById('book-trainer-select');
  if (sel && state.trainers.length) {
    sel.innerHTML = `<option value="">-- Choose Trainer --</option>` +
      state.trainers.filter(t => t.is_available).map(t => `<option value="${t.id}">${esc(t.full_name)} — ${esc(t.specialization)}</option>`).join('');
  }
}

function renderMemberSessionsTable(sessions, tbodyId, allowCancel = false) {
  const tbody = document.getElementById(tbodyId);
  if (!tbody) return;
  if (!sessions.length) {
    tbody.innerHTML = `<tr><td colspan="${allowCancel ? 6 : 5}" style="text-align:center;color:var(--white-muted);padding:2rem;">No sessions scheduled.</td></tr>`;
    return;
  }
  tbody.innerHTML = sessions.map(s => {
    const tr = s.trainer || s.trainers;
    const time = `${(s.start_time || '').substring(0,5)} – ${(s.end_time || '').substring(0,5)}`;
    const sCls = s.status === 'Scheduled' ? 'badge-active' : s.status === 'Completed' ? 'badge-active' : 'badge-expired';
    const cancelBtn = (allowCancel && s.status === 'Scheduled') ? `
      <button class="btn btn-secondary btn-sm" onclick="cancelSession('${s.id}')">Cancel</button>
    ` : `<span class="text-sm text-muted">—</span>`;
    return `<tr>
      <td class="font-mono text-sm">${s.session_date}</td>
      <td class="font-mono text-sm text-sky font-bold">${time}</td>
      <td style="font-weight:700;">${tr ? esc(tr.full_name) : '—'}</td>
      <td class="text-sm text-muted">${s.topic ? esc(s.topic).substring(0,40) : 'Personal Session'}</td>
      <td><span class="badge-status ${sCls}">${esc(s.status)}</span></td>
      ${allowCancel ? `<td>${cancelBtn}</td>` : ''}
    </tr>`;
  }).join('');
}

window.cancelSession = async function(sessionId) {
  if (!confirm('Are you sure you want to cancel this scheduled training session?')) return;
  try {
    const res = await fetch(`${API}/training-sessions/${sessionId}/status`, {
      method: 'PUT',
      headers: authHeaders(),
      body: JSON.stringify({ status: 'Cancelled' })
    });
    if (!res.ok) throw new Error('Failed to cancel session');
    toast('Session cancelled.');
    if (session.role === 'trainer') {
      await loadTrainerDashboard(session.linkedId);
    } else {
      await loadMemberDashboard(session.linkedId);
    }
  } catch (err) {
    toast(err.message, 'error');
  }
};

function renderMemberAttendanceTable(att) {
  const tbody = document.getElementById('member-attendance-body');
  if (!tbody) return;
  if (!att.length) {
    tbody.innerHTML = `<tr><td colspan="3" style="text-align:center;color:var(--white-muted);padding:2rem;">No attendance records yet. Check-in history will appear here after your attendance is recorded.</td></tr>`;
    return;
  }
  tbody.innerHTML = att.map(a => {
    const ms = a.membership_status_at_checkin;
    const access = ms === 'EXPIRED'
      ? `<span class="badge-status badge-denied">❌ Denied</span>`
      : `<span class="badge-status badge-access">✅ Access Granted</span>`;
    return `<tr>
      <td class="font-mono text-sm">${new Date(a.check_in_time).toLocaleString()}</td>
      <td>${statusBadge(ms)}</td>
      <td>${access}</td>
    </tr>`;
  }).join('');
}

function renderMemberPaymentsTable(payments) {
  const tbody = document.getElementById('member-payments-body');
  if (!tbody) return;
  if (!payments.length) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--white-muted);padding:2rem;">No payments found.</td></tr>`;
    return;
  }
  tbody.innerHTML = payments.map(p => {
    const planName = (p.membership_plans && p.membership_plans.name) || (p.plan && p.plan.name) || 'Standard Access';
    return `<tr>
      <td class="font-mono text-sm text-sky font-bold">${esc(p.receipt_number)}</td>
      <td class="text-sm font-mono">${p.payment_date}</td>
      <td class="text-sm">${esc(planName)}</td>
      <td style="font-weight:800;color:var(--sky);">$${parseFloat(p.amount).toFixed(2)}</td>
      <td class="text-sm">${esc(p.payment_method)}</td>
      <td class="text-sm">${esc(p.payment_type)}</td>
      <td>
        <button class="btn btn-sky-outline btn-sm" onclick="openReceiptModal('${p.id}')">🧾 Receipt</button>
      </td>
    </tr>`;
  }).join('');
}

// Receipt Modal preview & print
window.openReceiptModal = function(paymentId) {
  let pay = state.payments.find(x => x.id === paymentId);
  if (!pay && state.memberData?.payment_history) {
    pay = state.memberData.payment_history.find(x => x.id === paymentId);
  }
  if (!pay) return;

  const memberName = pay.members?.full_name || pay.member?.full_name || session.displayName || 'FitZone Member';
  const planName = pay.membership_plans?.name || pay.plan?.name || 'Standard Membership';

  document.getElementById('rcpt-num').textContent = pay.receipt_number || 'FZ-REC-000';
  document.getElementById('rcpt-date').textContent = `Date: ${pay.payment_date}`;
  document.getElementById('rcpt-member-name').textContent = memberName;
  document.getElementById('rcpt-plan-name').textContent = planName;
  document.getElementById('rcpt-method').textContent = pay.payment_method;
  document.getElementById('rcpt-type').textContent = pay.payment_type;
  document.getElementById('rcpt-amount').textContent = `$${parseFloat(pay.amount).toFixed(2)}`;

  openModal('receipt-modal');
};

window.printReceiptArea = function() {
  window.print();
};

// ==================== TRAINER DASHBOARD (10 FULL FEATURES) ====================
async function loadTrainerDashboard(trainerId) {
  try {
    const res = await fetch(`${API}/trainers/${trainerId}/my-dashboard`, { headers: authHeaders() });
    if (!res.ok) throw new Error('Could not load trainer dashboard');
    const data = await res.json();
    state.trainerData = data;

    const kpiGrid = document.getElementById('trainer-kpi-grid');
    if (kpiGrid) {
      kpiGrid.innerHTML = `
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Specialization</span>${metricIconMarkup('target')}</div>
          <div style="font-size:1rem;font-weight:700;color:var(--sky);margin-top:0.4rem;">${esc(data.trainer.specialization)}</div>
          <div class="metric-subtext">Certified Coach</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Upcoming Sessions</span>${metricIconMarkup('calendar')}</div>
          <div class="metric-value metric-sky">${data.upcoming_sessions.length}</div>
          <div class="metric-subtext">Scheduled from today</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Sessions Completed</span>${metricIconMarkup('complete')}</div>
          <div class="metric-value metric-white">${data.past_sessions.length}</div>
          <div class="metric-subtext">Verified sessions</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Assigned Trainees</span>${metricIconMarkup('people')}</div>
          <div class="metric-value metric-sky">${data.assigned_members.length}</div>
          <div class="metric-subtext">Active trainees</div>
        </div>
      `;
    }

    renderTrainerUpcomingSessions(data.upcoming_sessions);
    document.getElementById('trainer-profile-name').textContent = data.trainer.full_name || '—';
    document.getElementById('trainer-profile-email').textContent = data.trainer.email || '—';
    document.getElementById('trainer-profile-phone').textContent = data.trainer.phone || '—';
    document.getElementById('trainer-profile-specialization').textContent = data.trainer.specialization || '—';
    document.getElementById('trainer-profile-availability').textContent =
      data.trainer.is_available ? 'Available' : 'Unavailable';
    renderTrainerAttendance([...data.upcoming_sessions, ...data.past_sessions]);
    renderTrainerAllSessions([...data.upcoming_sessions, ...data.past_sessions]);
    renderTrainerHistoryTable(data.past_sessions);
    renderTrainerCharts(data);
  } catch (err) {
    toast(err.message, 'error');
  }
}

function renderTrainerCharts(data) {
  if (!applyChartDefaults() || !data?.charts) return;
  const charts = data.charts;
  const palettes = activeChartPalettes().trainer;
  state.chartData.trainer = charts;

  destroyChart('chart-trainer-sessions-status');
  const ctxSes = document.getElementById('chart-trainer-sessions-status')?.getContext('2d');
  if (ctxSes && charts.session_status_breakdown) {
    state.charts['chart-trainer-sessions-status'] = new Chart(ctxSes, {
      type: 'doughnut',
      data: chartDataWithPalette(charts.session_status_breakdown, palettes.sessionStatus),
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: true, position: 'bottom', labels: { color: getComputedStyle(document.body).getPropertyValue('--white-soft').trim(), padding: 14 } }
        },
        cutout: '62%'
      }
    });
  }

  destroyChart('chart-trainer-trainee-load');
  const ctxTrainee = document.getElementById('chart-trainer-trainee-load')?.getContext('2d');
  if (ctxTrainee && charts.trainee_session_load) {
    state.charts['chart-trainer-trainee-load'] = new Chart(ctxTrainee, {
      type: 'bar',
      data: chartDataWithPalette(charts.trainee_session_load, palettes.traineeLoad),
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: chartAxisOptions('', true, false)
      }
    });
  }

  destroyChart('chart-trainer-timeline');
  const ctxTime = document.getElementById('chart-trainer-timeline')?.getContext('2d');
  if (ctxTime && charts.session_timeline) {
    state.charts['chart-trainer-timeline'] = new Chart(ctxTime, {
      type: 'line',
      data: chartDataWithPalette(charts.session_timeline, palettes.timeline),
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: chartAxisOptions('', true, false)
      }
    });
  }
}

function renderTrainerUpcomingSessions(sessions) {
  const tbody = document.getElementById('trainer-upcoming-body');
  const verifyList = document.getElementById('trainer-verify-quick-list');
  if (tbody) {
    if (!sessions.length) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--white-muted);padding:2rem;">No upcoming sessions scheduled for today.</td></tr>`;
    } else {
      tbody.innerHTML = sessions.map(s => {
        const memberName = (s.member && s.member.full_name) || (s.members && s.members.full_name) || '—';
        const time = `${(s.start_time || '').substring(0,5)} – ${(s.end_time || '').substring(0,5)}`;
        return `<tr>
          <td class="font-mono text-sm">${s.session_date}</td>
          <td class="font-mono text-sm text-sky font-bold">${time}</td>
          <td style="font-weight:700;">${esc(memberName)}</td>
          <td class="text-sm text-muted">${esc(s.topic || 'General Coaching')}</td>
          <td><span class="badge-status badge-active">${esc(s.status)}</span></td>
          <td>
            <button class="btn btn-sky-outline btn-sm" onclick="trainerVerifySession('${s.id}')">⚡ Verify Attendance</button>
          </td>
        </tr>`;
      }).join('');
    }
  }

  if (verifyList) {
    const unverified = sessions.filter(s => s.status === 'Scheduled');
    if (!unverified.length) {
      verifyList.innerHTML = `<div class="text-muted text-sm" style="text-align:center; padding:1.5rem;">✅ All scheduled sessions up to date!</div>`;
    } else {
      verifyList.innerHTML = unverified.slice(0, 3).map(s => {
        const mName = s.members?.full_name || s.member?.full_name || 'Member';
        return `
          <div style="padding:0.85rem; background:var(--black-card); border-radius:var(--radius-sm); border:1px solid var(--border); margin-bottom:0.75rem; display:flex; justify-content:space-between; align-items:center;">
            <div>
              <div style="font-weight:700; color:var(--white); font-size:0.88rem;">${esc(mName)}</div>
              <div class="text-sm text-muted font-mono">${s.session_date} at ${(s.start_time || '').substring(0,5)}</div>
            </div>
            <button class="btn btn-sky btn-sm" onclick="trainerVerifySession('${s.id}')">Verify</button>
          </div>
        `;
      }).join('');
    }
  }
}

function renderTrainerAttendance(sessions) {
  const tbody = document.getElementById('trainer-attendance-body');
  if (!tbody) return;
  if (!sessions.length) {
    tbody.innerHTML = '<tr><td colspan="6" class="empty-table-message">No training attendance records.</td></tr>';
    return;
  }

  tbody.innerHTML = sessions.map(s => {
    const memberName = s.members?.full_name || s.member?.full_name || '—';
    const time = `${(s.start_time || '').substring(0, 5)} – ${(s.end_time || '').substring(0, 5)}`;
    const action = s.status === 'Scheduled'
      ? `<button class="btn btn-sky-outline btn-sm" onclick="trainerVerifySession('${s.id}')">Verify Attendance</button>`
      : '<span class="text-sm text-muted">Recorded</span>';
    return `<tr>
      <td class="font-mono text-sm">${esc(s.session_date)}</td>
      <td class="font-mono text-sm text-sky">${time}</td>
      <td>${esc(memberName)}</td>
      <td>${esc(s.topic || 'Coaching')}</td>
      <td><span class="badge-status ${s.status === 'Scheduled' ? 'badge-active' : 'badge-expiring'}">${esc(s.status)}</span></td>
      <td>${action}</td>
    </tr>`;
  }).join('');
}

window.trainerVerifySession = async function(sessionId) {
  try {
    const res = await fetch(`${API}/trainers/${session.linkedId}/verify-attendance?session_id=${sessionId}`, {
      method: 'POST',
      headers: authHeaders()
    });
    if (!res.ok) {
      const error = await res.json().catch(() => ({}));
      throw new Error(error.detail || 'Attendance verification failed.');
    }
    toast('Session completed and member check-in verified!');
    await loadTrainerDashboard(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
};

async function loadTrainerMembers(trainerId) {
  try {
    const res = await fetch(`${API}/trainers/${trainerId}/members`, { headers: authHeaders() });
    const members = await res.json();
    const tbody = document.getElementById('trainer-members-body');
    const wplanSelect = document.getElementById('wplan-member-select');
    const inspectSelect = document.getElementById('trainer-inspect-member-select');

    if (tbody) {
      if (!members.length) {
        tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--white-muted);padding:2rem;">No trainees currently assigned to you. Admin can assign trainees during member enrollment!</td></tr>`;
      } else {
        tbody.innerHTML = members.map(m => `
          <tr>
            <td style="font-weight:700; color:var(--white);">${esc(m.full_name)}</td>
            <td class="text-sm">${esc(m.email)}</td>
            <td class="text-sm">${esc(m.phone)}</td>
            <td class="font-mono text-sm">${m.expiry_date || '—'}</td>
            <td class="text-sm text-sky">${m.current_goal ? esc(m.current_goal.goal_text) : 'Standard Fitness'}</td>
            <td class="font-mono text-sm">${m.attendance_count || 0} Visits</td>
            <td>
              <button class="btn btn-sky-outline btn-sm" onclick="openWorkoutCreatorForMember('${m.id}')">💪 Assign Routine</button>
            </td>
          </tr>
        `).join('');
      }
    }

    if (wplanSelect && members.length) {
      wplanSelect.innerHTML = `<option value="">-- Choose Trainee --</option>` +
        members.map(m => `<option value="${m.id}">${esc(m.full_name)} (${esc(m.email)})</option>`).join('');
    }
    if (inspectSelect && members.length) {
      inspectSelect.innerHTML = `<option value="">-- Choose Trainee --</option>` +
        members.map(m => `<option value="${m.id}">${esc(m.full_name)}</option>`).join('');
      inspectSelect.onchange = () => inspectTraineeProgress(inspectSelect.value);
    }
  } catch (err) {
    console.error('Trainer members load error:', err);
  }
}

window.openWorkoutCreatorForMember = function(memberId) {
  const sel = document.getElementById('wplan-member-select');
  if (sel) sel.value = memberId;
  activateTab('trainer-workout-creator');
};

async function inspectTraineeProgress(memberId) {
  const container = document.getElementById('trainer-trainee-progress-details');
  if (!container || !memberId) return;
  try {
    const res = await fetch(`${API}/members/${memberId}/progress`, { headers: authHeaders() });
    const p = await res.json();
    container.innerHTML = `
      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Total Gym Visits</span>${metricIconMarkup('visits')}</div>
          <div class="metric-value metric-sky">${p.total_checkins}</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Completed Exercises</span>${metricIconMarkup('exercises')}</div>
          <div class="metric-value metric-white">${p.completed_exercises}</div>
        </div>
        <div class="metric-card">
          <div class="metric-header"><span class="metric-title">Conducted Sessions</span>${metricIconMarkup('sessions')}</div>
          <div class="metric-value metric-sky">${p.completed_sessions}</div>
        </div>
      </div>
      <div style="margin-top:1.5rem;">
        <h3>Fitness Goals</h3>
        ${(p.goals && p.goals.length) ? p.goals.map(g => `
          <div style="margin-top:0.75rem; padding:0.85rem; background:var(--black-elev); border-radius:var(--radius-sm); border:1px solid var(--border);">
            <div style="display:flex; justify-content:space-between; margin-bottom:0.3rem;">
              <strong>${esc(g.goal_text)}</strong>
              <span class="text-sky font-bold">${g.progress_pct}%</span>
            </div>
            <div style="height:6px; background:var(--black-hover); border-radius:3px;">
              <div style="width:${g.progress_pct}%; height:100%; background:var(--sky); border-radius:3px;"></div>
            </div>
          </div>
        `).join('') : '<div class="text-sm text-muted" style="margin-top:0.5rem;">No goals logged yet.</div>'}
      </div>
    `;
  } catch (err) {
    container.innerHTML = `<div class="text-sm text-muted">Error loading trainee statistics.</div>`;
  }
}

function renderTrainerAllSessions(sessions) {
  const tbody = document.getElementById('trainer-all-sessions-body');
  if (!tbody) return;
  if (!sessions.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--white-muted);padding:2rem;">No sessions scheduled.</td></tr>`;
    return;
  }
  tbody.innerHTML = sessions.map(s => {
    const memberName = (s.member && s.member.full_name) || (s.members && s.members.full_name) || '—';
    const time = `${(s.start_time || '').substring(0,5)} – ${(s.end_time || '').substring(0,5)}`;
    const sCls = s.status === 'Scheduled' ? 'badge-active' : s.status === 'Completed' ? 'badge-expiring' : 'badge-expired';
    return `<tr>
      <td class="font-mono text-sm">${s.session_date}</td>
      <td class="font-mono text-sm text-sky font-bold">${time}</td>
      <td style="font-weight:700;">${esc(memberName)}</td>
      <td class="text-sm text-muted">${esc(s.topic || 'Coaching')}</td>
      <td><span class="badge-status ${sCls}">${esc(s.status)}</span></td>
      <td>
        ${s.status === 'Scheduled' ? `
          <button class="btn btn-sky-outline btn-sm" onclick="openSessionStatusModal('${s.id}')">📝 Update</button>
          <button class="btn btn-secondary btn-sm" onclick="cancelSession('${s.id}')">Cancel</button>
        ` : `<span class="text-sm text-muted">Archived</span>`}
      </td>
    </tr>`;
  }).join('');
}

window.openSessionStatusModal = function(sessionId) {
  document.getElementById('status-session-id').value = sessionId;
  openModal('session-status-modal');
};

function renderTrainerHistoryTable(sessions) {
  const tbody = document.getElementById('trainer-history-body');
  if (!tbody) return;
  if (!sessions.length) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--white-muted);padding:2rem;">No completed session archives.</td></tr>`;
    return;
  }
  tbody.innerHTML = sessions.map(s => {
    const mName = s.members?.full_name || s.member?.full_name || 'Member';
    return `<tr>
      <td class="font-mono text-sm">${s.session_date}</td>
      <td style="font-weight:700;">${esc(mName)}</td>
      <td class="font-mono text-sm text-sky">${(s.start_time || '').substring(0,5)}</td>
      <td class="text-sm">${esc(s.topic || 'Personal Session Completed')}</td>
      <td><span class="badge-status badge-active">${esc(s.status)}</span></td>
    </tr>`;
  }).join('');
}

// Feature 6: Availability Manager
async function loadTrainerAvailability(trainerId) {
  try {
    const res = await fetch(`${API}/trainers/${trainerId}/availability`, { headers: authHeaders() });
    const slots = await res.json();
    const container = document.getElementById('availability-slots-container');
    if (!container) return;
    const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
    container.innerHTML = days.map(d => {
      const existing = slots.find(s => s.day_of_week === d) || { start_time: "08:00", end_time: "18:00", is_active: 1 };
      return `
        <div style="display:grid; grid-template-columns: 160px 1fr 1fr auto; gap:1rem; align-items:center; padding:0.75rem 0; border-bottom:1px solid var(--border);">
          <strong style="color:var(--white);">${esc(d)}</strong>
          <div class="form-group" style="margin-bottom:0;">
            <label class="text-sm text-muted">Start Time</label>
            <input type="time" class="form-input" id="avail-start-${d}" value="${existing.start_time.substring(0,5)}">
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="text-sm text-muted">End Time</label>
            <input type="time" class="form-input" id="avail-end-${d}" value="${existing.end_time.substring(0,5)}">
          </div>
          <label class="checkbox-label" style="margin-top:1.2rem;">
            <input type="checkbox" id="avail-active-${d}" ${existing.is_active ? 'checked' : ''}>
            <span>Working</span>
          </label>
        </div>
      `;
    }).join('');
  } catch (err) {
    console.error('Availability load error:', err);
  }
}

// Feature 7: Workout Library
async function loadTrainerLibrary(trainerId) {
  try {
    const res = await fetch(`${API}/trainers/${trainerId}/library`, { headers: authHeaders() });
    state.library = await res.json();
    renderWorkoutLibrary();
  } catch (err) {
    console.error('Library load error:', err);
  }
}

function renderWorkoutLibrary() {
  const container = document.getElementById('exercise-library-container');
  if (!container) return;
  const filter = state.currentExFilter;
  const filtered = filter === 'ALL' ? state.library : state.library.filter(x => x.category.toLowerCase() === filter.toLowerCase());

  if (!filtered.length) {
    container.innerHTML = `<div class="text-muted text-sm" style="padding:1rem;">No exercises found for this category. Add one using the form on the right!</div>`;
    return;
  }
  container.innerHTML = filtered.map(ex => `
    <div style="padding:1rem; background:var(--black-elev); border-radius:var(--radius-md); border:1px solid var(--border); margin-bottom:0.75rem;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.3rem;">
        <strong style="color:var(--white); font-size:0.95rem;">${esc(ex.name)}</strong>
        <span class="exercise-spec-badge">${esc(ex.category)}</span>
      </div>
      <div class="text-sm text-muted font-mono" style="margin-bottom:0.3rem;">Default: ${ex.default_sets} sets × ${ex.default_reps} reps</div>
      <div class="text-sm text-muted">${esc(ex.instructions || 'Execute with proper range of motion.')}</div>
    </div>
  `).join('');
}

// Feature 8: Announcements
async function loadTrainerAnnouncements(trainerId) {
  try {
    const res = await fetch(`${API}/announcements`, { headers: authHeaders() });
    const anns = await res.json();
    const container = document.getElementById('trainer-announcements-container');
    if (!container) return;
    if (!anns.length) {
      container.innerHTML = `<div class="text-muted text-sm" style="padding:1rem;">No past broadcasts. Use the composer on the left to send an announcement to your trainees.</div>`;
      return;
    }
    container.innerHTML = anns.map(a => `
      <div style="padding:1rem; background:var(--black-elev); border-radius:var(--radius-md); border:1px solid var(--border); margin-bottom:0.75rem;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.3rem;">
          <strong style="color:var(--white); font-size:0.95rem;">${esc(a.title)}</strong>
          <span class="text-sm text-muted font-mono">${new Date(a.created_at).toLocaleDateString()}</span>
        </div>
        <p class="text-sm text-muted">${esc(a.message)}</p>
      </div>
    `).join('');
  } catch (err) {
    console.error('Announcements load error:', err);
  }
}

// Feature 10: Notifications
async function loadTrainerNotifications(trainerId) {
  try {
    const res = await fetch(`${API}/notifications?role=trainer&recipient_id=${trainerId}`, { headers: authHeaders() });
    const notifs = await res.json();
    const container = document.getElementById('trainer-notifications-container');
    if (!container) return;
    if (!notifs.length) {
      container.innerHTML = `<div class="text-muted text-sm" style="padding:1.5rem; text-align:center;">🔔 You're all caught up! No unread notifications.</div>`;
      return;
    }
    container.innerHTML = notifs.map(n => `
      <div class="notification-card-item ${n.is_read ? '' : 'unread'}">
        <div>
          <div style="font-weight:800; color:var(--white); font-size:0.9rem;">${esc(n.title)}</div>
          <div class="text-sm" style="color:var(--white-soft); margin-top:0.25rem;">${esc(n.message)}</div>
          <div class="text-sm text-muted font-mono" style="margin-top:0.3rem;">${new Date(n.created_at).toLocaleString()}</div>
        </div>
        ${!n.is_read ? `<button class="btn btn-sky-outline btn-sm" onclick="markNotificationAsRead('${n.id}', this)">Mark Read</button>` : `<span class="text-sm text-muted">✓ Read</span>`}
      </div>
    `).join('');
  } catch (err) {
    console.error('Trainer notifications load error:', err);
  }
}

// ==================== DYNAMIC EXERCISE ROW BUILDER ====================
let exerciseRowIndex = 0;
window.addExerciseRow = function() {
  const container = document.getElementById('wplan-exercises-container');
  if (!container) return;
  const rowId = `ex-row-${exerciseRowIndex++}`;
  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const row = document.createElement('div');
  row.id = rowId;
  row.style.cssText = 'display:grid; grid-template-columns: 140px 2fr 1fr 1fr 1fr auto; gap:0.75rem; align-items:center; margin-bottom:0.75rem; padding:0.75rem; background:var(--black-elev); border-radius:var(--radius-sm); border:1px solid var(--border);';
  row.innerHTML = `
    <div>
      <select class="form-input ex-day" required>
        ${days.map(d => `<option value="${d}">${d}</option>`).join('')}
      </select>
    </div>
    <div>
      <input type="text" class="form-input ex-name" required placeholder="Exercise Name (e.g. Incline Bench Press)">
    </div>
    <div>
      <input type="number" class="form-input ex-sets" value="3" min="1" placeholder="Sets">
    </div>
    <div>
      <input type="number" class="form-input ex-reps" value="10" min="1" placeholder="Reps">
    </div>
    <div>
      <input type="number" class="form-input ex-rest" value="60" min="0" placeholder="Rest (s)">
    </div>
    <div>
      <button type="button" class="btn btn-secondary btn-sm" onclick="document.getElementById('${rowId}').remove()">✕</button>
    </div>
  `;
  container.appendChild(row);
};

// ==================== CLIPBOARD & CREDENTIAL UTILITIES ====================
window.copyCredential = function(elementId, btn) {
  const text = document.getElementById(elementId)?.textContent?.trim();
  if (!text) return;
  copyText(text, btn, '✓ Copied!');
};

window.copyAllCredentials = function(btn) {
  const loginId = document.getElementById('disp-login-id')?.textContent?.trim();
  const password = document.getElementById('disp-password')?.textContent?.trim();
  const memberName = document.getElementById('success-member-name')?.textContent?.trim();
  if (!loginId || !password) return;

  const fullText = `FitZone Gym — Member Login Credentials\nMember: ${memberName}\nLogin ID: ${loginId}\nPassword: ${password}\nMember Portal: http://localhost:3000/login.html?portal=member`;
  copyText(fullText, btn, '✓ Both Copied to Clipboard!');
};

window.copyTrainerCredentials = function(btn) {
  const loginId = document.getElementById('disp-trainer-login-id')?.textContent?.trim();
  const password = document.getElementById('disp-trainer-password')?.textContent?.trim();
  const trainerName = document.getElementById('success-trainer-name')?.textContent?.trim();
  if (!loginId || !password) return;

  const fullText = `FitZone Gym — Trainer Login Credentials\nTrainer: ${trainerName}\nLogin ID: ${loginId}\nPassword: ${password}\nTrainer Portal: http://localhost:3000/login.html?portal=trainer`;
  copyText(fullText, btn, '✓ Both Copied to Clipboard!');
};

function copyText(str, btn, feedbackText) {
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(str).then(() => {
      triggerCopyFeedback(btn, feedbackText);
    }).catch(() => fallbackCopyText(str, btn, feedbackText));
  } else {
    fallbackCopyText(str, btn, feedbackText);
  }
}

function fallbackCopyText(str, btn, feedbackText) {
  const ta = document.createElement('textarea');
  ta.value = str;
  ta.style.position = 'fixed';
  ta.style.left = '-9999px';
  document.body.appendChild(ta);
  ta.focus();
  ta.select();
  try {
    document.execCommand('copy');
    triggerCopyFeedback(btn, feedbackText);
  } catch (err) {
    toast('Copied to clipboard', 'success');
  }
  document.body.removeChild(ta);
}

function triggerCopyFeedback(btn, msg) {
  const origHtml = btn.innerHTML;
  btn.innerHTML = `<span>✓</span> ${msg}`;
  btn.classList.add('copied');
  toast(msg, 'success');
  setTimeout(() => {
    btn.innerHTML = origHtml;
    btn.classList.remove('copied');
  }, 2200);
}

// ==================== EVENT LISTENERS & HOOKS ====================
function setupEventListeners() {
  // Logout
  document.getElementById('btn-logout')?.addEventListener('click', () => {
    fetch(`${API}/auth/logout`, { method: 'POST', headers: authHeaders() }).catch(() => {});
    sessionStorage.clear();
    window.location.href = 'login.html';
  });

  // Admin action buttons
  document.getElementById('btn-quick-checkin')?.addEventListener('click', () => openModal('checkin-modal'));
  document.getElementById('btn-quick-checkin-alt')?.addEventListener('click', () => openModal('checkin-modal'));
  document.getElementById('btn-open-payment-modal')?.addEventListener('click', () => openModal('payment-modal'));
  document.getElementById('btn-open-member-modal')?.addEventListener('click', () => {
    document.getElementById('member-modal-title').textContent = 'Enroll New Gym Member';
    document.getElementById('member-edit-id').value = '';
    document.getElementById('member-form').reset();
    const payFields = document.getElementById('enrollment-payment-fields');
    if (payFields) payFields.style.display = '';
    openModal('member-modal');
  });
  document.getElementById('btn-add-member-alt')?.addEventListener('click', () => {
    document.getElementById('member-modal-title').textContent = 'Enroll New Gym Member';
    document.getElementById('member-edit-id').value = '';
    document.getElementById('member-form').reset();
    const payFields = document.getElementById('enrollment-payment-fields');
    if (payFields) payFields.style.display = '';
    openModal('member-modal');
  });
  document.getElementById('btn-add-payment-alt')?.addEventListener('click', () => openModal('payment-modal'));
  document.getElementById('btn-book-session')?.addEventListener('click', () => openModal('session-modal'));
  document.getElementById('btn-trainer-add-session')?.addEventListener('click', () => openModal('session-modal'));

  // Admin: Plans & Trainers Buttons
  document.getElementById('btn-add-plan')?.addEventListener('click', () => {
    document.getElementById('plan-modal-title').textContent = 'Create Membership Plan';
    document.getElementById('plan-edit-id').value = '';
    document.getElementById('plan-form').reset();
    openModal('plan-modal');
  });

  document.getElementById('btn-add-trainer')?.addEventListener('click', () => {
    document.getElementById('trainer-modal-title').textContent = 'Register New Gym Trainer';
    document.getElementById('trainer-edit-id').value = '';
    document.getElementById('trainer-form').reset();
    openModal('trainer-modal');
  });

  // Trainer: Exercise row builder
  document.getElementById('btn-add-exercise-row')?.addEventListener('click', addExerciseRow);
  if (document.getElementById('wplan-exercises-container')) {
    // Start with 3 default exercise rows
    addExerciseRow();
    addExerciseRow();
    addExerciseRow();
  }

  // Filter pills
  document.querySelectorAll('[data-member-filter]').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-member-filter]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.currentMemberFilter = btn.dataset.memberFilter;
      renderMembersTable(state.members);
    });
  });

  document.querySelectorAll('[data-ex-filter]').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-ex-filter]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.currentExFilter = btn.dataset.exFilter;
      renderWorkoutLibrary();
    });
  });

  // Form Submissions
  document.getElementById('checkin-form')?.addEventListener('submit', submitCheckIn);
  document.getElementById('member-form')?.addEventListener('submit', submitMemberForm);
  document.getElementById('payment-form')?.addEventListener('submit', submitPaymentForm);
  document.getElementById('session-form')?.addEventListener('submit', submitSessionForm);
  document.getElementById('plan-form')?.addEventListener('submit', submitPlanForm);
  document.getElementById('trainer-form')?.addEventListener('submit', submitTrainerForm);
  document.getElementById('member-profile-form')?.addEventListener('submit', submitMemberProfileForm);
  document.getElementById('member-book-session-form')?.addEventListener('submit', submitMemberBookSession);
  document.getElementById('member-add-goal-form')?.addEventListener('submit', submitMemberGoalForm);
  document.getElementById('member-renewal-request-form')?.addEventListener('submit', submitMemberRenewalRequest);
  document.getElementById('member-support-form')?.addEventListener('submit', submitMemberSupportForm);
  document.getElementById('trainer-create-plan-form')?.addEventListener('submit', submitTrainerPlanForm);
  document.getElementById('session-status-form')?.addEventListener('submit', submitSessionStatusForm);
  document.getElementById('trainer-availability-form')?.addEventListener('submit', submitTrainerAvailabilityForm);
  document.getElementById('trainer-add-exercise-form')?.addEventListener('submit', submitTrainerAddExerciseForm);
  document.getElementById('trainer-announcement-form')?.addEventListener('submit', submitTrainerAnnouncementForm);

  // Auto-fill plan price
  document.getElementById('pay-plan-select')?.addEventListener('change', e => {
    const plan = state.plans.find(p => p.id === e.target.value);
    if (plan) document.getElementById('pay-amount').value = plan.price;
  });
  document.getElementById('member-plan')?.addEventListener('change', e => {
    const plan = state.plans.find(p => p.id === e.target.value);
    if (plan) document.getElementById('member-initial-payment').value = plan.price;
  });
}

// ==================== FORM SUBMISSIONS ====================
async function submitCheckIn(e) {
  e.preventDefault();
  const memberId = document.getElementById('checkin-member-select').value;
  if (!memberId) return;
  try {
    const res = await fetch(`${API}/attendance/check-in`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({ member_id: memberId })
    });
    const data = await res.json();
    const box = document.getElementById('checkin-result-box');
    box.className = 'checkin-result-box ' + (data.access_granted ? (data.status === 'EXPIRING_SOON' ? 'access-warn' : 'access-ok') : 'access-deny');
    box.classList.remove('hidden');
    box.innerHTML = `
      <div style="font-weight:800;font-size:1rem;margin-bottom:0.3rem;">
        ${data.access_granted ? '✅' : '❌'} ${esc(data.member_name)}
      </div>
      <div>${esc(data.message)}</div>
      <div class="text-sm" style="margin-top:0.5rem;opacity:0.8;">Status: ${data.status} &nbsp;|&nbsp; Expiry: ${data.expiry_date || 'N/A'}</div>
    `;
    if (!data.access_granted) {
      toast(`Access DENIED for ${data.member_name} — expired membership!`, 'error');
    } else {
      toast(`✅ ${data.member_name} checked in successfully.`);
    }
    await loadAttendance();
    await loadDashboardStats();
    await loadAnalyticsCharts();
  } catch (err) {
    toast('Check-in failed: ' + err.message, 'error');
  }
}

async function submitMemberForm(e) {
  e.preventDefault();
  const saveBtn = document.getElementById('btn-save-member');
  if (saveBtn) { saveBtn.disabled = true; saveBtn.textContent = 'Enrolling Member…'; }

  const editId = document.getElementById('member-edit-id').value;
  const isEdit = !!editId;
  const payload = {
    full_name: document.getElementById('member-name').value.trim(),
    email: document.getElementById('member-email').value.trim(),
    phone: document.getElementById('member-phone').value.trim(),
    emergency_contact: document.getElementById('member-emergency').value.trim() || null,
    address: document.getElementById('member-address').value.trim() || null,
    current_plan_id: document.getElementById('member-plan').value || null,
    assigned_trainer_id: document.getElementById('member-trainer').value || null,
    notes: document.getElementById('member-notes').value.trim() || null,
  };

  if (!isEdit) {
    const initPay = document.getElementById('member-initial-payment').value;
    payload.initial_payment_amount = initPay ? parseFloat(initPay) : null;
    payload.initial_payment_method = document.getElementById('member-payment-method').value || null;
  }

  try {
    const url = isEdit ? `${API}/members/${editId}` : `${API}/members`;
    const method = isEdit ? 'PUT' : 'POST';
    const res = await fetch(url, { method, headers: authHeaders(), body: JSON.stringify(payload) });
    
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to register member in database.');
    }
    
    const data = await res.json();
    closeModal('member-modal');

    if (!isEdit && data._credentials) {
      document.getElementById('success-member-name').textContent = data.full_name || payload.full_name;
      document.getElementById('success-member-email').textContent = data.email || payload.email;
      document.getElementById('disp-login-id').textContent = data._credentials.login_id;
      document.getElementById('disp-password').textContent = data._credentials.temp_password;
      openModal('registration-success-modal');
    }

    toast(isEdit ? 'Member details updated.' : `Member successfully enrolled! Assigned ID: ${data._credentials?.login_id || ''}`);
    await loadMembers();
    await loadDashboardStats();
    await loadAnalyticsCharts();
    populateDropdowns();
  } catch (err) {
    let msg = err.message || 'Registration failed';
    if (msg.includes('Failed to fetch') || msg.includes('NetworkError')) {
      msg = 'Unable to connect to FastAPI backend server (http://localhost:8000). Please check if server is running.';
    }
    toast(msg, 'error');
  } finally {
    if (saveBtn) { saveBtn.disabled = false; saveBtn.textContent = 'Complete Registration'; }
  }
}

async function submitPlanForm(e) {
  e.preventDefault();
  const editId = document.getElementById('plan-edit-id').value;
  const isEdit = !!editId;
  const payload = {
    name: document.getElementById('plan-name-input').value.trim(),
    price: parseFloat(document.getElementById('plan-price-input').value),
    duration_days: parseInt(document.getElementById('plan-duration-input').value),
    description: document.getElementById('plan-desc-input').value.trim() || null,
    is_active: true
  };
  try {
    const url = isEdit ? `${API}/plans/${editId}` : `${API}/plans`;
    const method = isEdit ? 'PUT' : 'POST';
    const res = await fetch(url, { method, headers: authHeaders(), body: JSON.stringify(payload) });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'Failed to save plan'); }
    closeModal('plan-modal');
    toast(isEdit ? 'Plan updated successfully.' : 'New plan created and available for registration!');
    await loadPlans();
    populateDropdowns();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitTrainerForm(e) {
  e.preventDefault();
  const editId = document.getElementById('trainer-edit-id').value;
  const isEdit = !!editId;
  const payload = {
    full_name: document.getElementById('trainer-name-input').value.trim(),
    email: document.getElementById('trainer-email-input').value.trim(),
    phone: document.getElementById('trainer-phone-input').value.trim(),
    specialization: document.getElementById('trainer-spec-input').value.trim(),
    is_available: true
  };
  try {
    const url = isEdit ? `${API}/trainers/${editId}` : `${API}/trainers`;
    const method = isEdit ? 'PUT' : 'POST';
    const res = await fetch(url, { method, headers: authHeaders(), body: JSON.stringify(payload) });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'Failed to save trainer'); }
    const data = await res.json();
    closeModal('trainer-modal');

    if (!isEdit && data._credentials) {
      document.getElementById('success-trainer-name').textContent = data.full_name || payload.full_name;
      document.getElementById('success-trainer-email').textContent = data.email || payload.email;
      document.getElementById('disp-trainer-login-id').textContent = data._credentials.login_id;
      document.getElementById('disp-trainer-password').textContent = data._credentials.temp_password;
      openModal('trainer-success-modal');
    }

    toast(isEdit ? 'Trainer profile updated.' : `Trainer registered! Login ID: ${data._credentials?.login_id || ''}`);
    await loadTrainers();
    populateDropdowns();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitMemberProfileForm(e) {
  e.preventDefault();
  const payload = {
    phone: document.getElementById('prof-phone').value.trim(),
    emergency_contact: document.getElementById('prof-emergency').value.trim(),
    address: document.getElementById('prof-address').value.trim() || null,
    notes: document.getElementById('prof-notes').value.trim() || null
  };
  try {
    const res = await fetch(`${API}/members/${session.linkedId}/profile`, {
      method: 'PUT',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to update profile');
    toast('Profile updated successfully!');
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitMemberBookSession(e) {
  e.preventDefault();
  const payload = {
    member_id: session.linkedId,
    trainer_id: document.getElementById('book-trainer-select').value,
    session_date: document.getElementById('book-session-date').value,
    start_time: document.getElementById('book-session-start').value + ':00',
    end_time: document.getElementById('book-session-end').value + ':00',
    topic: document.getElementById('book-session-topic').value || 'Personal Training Session'
  };
  try {
    const res = await fetch(`${API}/training-sessions/book`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Collision or booking failure');
    }
    toast('Training session confirmed with trainer!');
    document.getElementById('member-book-session-form').reset();
    await loadMemberDashboard(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitMemberGoalForm(e) {
  e.preventDefault();
  const payload = {
    goal_text: document.getElementById('goal-text-input').value.trim(),
    target_date: document.getElementById('goal-target-date').value || null,
    progress_pct: parseInt(document.getElementById('goal-progress-pct').value) || 0
  };
  try {
    const res = await fetch(`${API}/members/${session.linkedId}/fitness-goals`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to add goal');
    toast('Fitness goal created!');
    document.getElementById('member-add-goal-form').reset();
    await loadMemberProgress(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitMemberRenewalRequest(e) {
  e.preventDefault();
  const payload = {
    plan_id: document.getElementById('renewal-select-plan').value,
    notes: document.getElementById('renewal-notes').value || null
  };
  try {
    const res = await fetch(`${API}/members/${session.linkedId}/renewal-request`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    toast(data.message || 'Renewal request submitted to reception!');
    document.getElementById('member-renewal-request-form').reset();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitMemberSupportForm(e) {
  e.preventDefault();
  const payload = {
    member_id: session.linkedId,
    subject: document.getElementById('ticket-subject').value.trim(),
    category: document.getElementById('ticket-category').value,
    message: document.getElementById('ticket-message').value.trim()
  };
  try {
    const res = await fetch(`${API}/support-tickets`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to submit ticket');
    toast('Support ticket submitted! Gym staff will review it shortly.');
    document.getElementById('member-support-form').reset();
    await loadMemberSupportTickets(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitTrainerPlanForm(e) {
  e.preventDefault();
  const memberId = document.getElementById('wplan-member-select').value;
  const title = document.getElementById('wplan-title').value.trim();
  const goal = document.getElementById('wplan-goal').value.trim();
  const notes = document.getElementById('wplan-notes').value.trim();

  const exercises = [];
  document.querySelectorAll('#wplan-exercises-container > div').forEach((row, idx) => {
    const day = row.querySelector('.ex-day')?.value || 'Monday';
    const name = row.querySelector('.ex-name')?.value?.trim();
    const sets = parseInt(row.querySelector('.ex-sets')?.value) || 3;
    const reps = parseInt(row.querySelector('.ex-reps')?.value) || 10;
    const rest = parseInt(row.querySelector('.ex-rest')?.value) || 60;
    if (name) {
      exercises.push({
        day_of_week: day,
        exercise_name: name,
        category: 'Custom Routine',
        sets, reps, rest_seconds: rest, order_idx: idx
      });
    }
  });

  if (!exercises.length) {
    toast('Please add at least one exercise to the routine', 'error');
    return;
  }

  const payload = {
    member_id: memberId,
    trainer_id: session.linkedId,
    title, goal, notes, exercises
  };

  try {
    const res = await fetch(`${API}/workout-plans`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to assign workout plan');
    toast('Workout routine saved & assigned to trainee!');
    activateTab('trainer-members');
    await loadTrainerMembers(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitSessionStatusForm(e) {
  e.preventDefault();
  const sessionId = document.getElementById('status-session-id').value;
  const status = document.getElementById('status-select').value;
  const notes = document.getElementById('status-notes').value.trim();
  try {
    const res = await fetch(`${API}/training-sessions/${sessionId}/status`, {
      method: 'PUT',
      headers: authHeaders(),
      body: JSON.stringify({ status, notes })
    });
    if (!res.ok) throw new Error('Failed to update session');
    closeModal('session-status-modal');
    toast('Session status updated.');
    await loadTrainerDashboard(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitTrainerAvailabilityForm(e) {
  e.preventDefault();
  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const slots = days.map(d => ({
    day_of_week: d,
    start_time: document.getElementById(`avail-start-${d}`)?.value + ':00',
    end_time: document.getElementById(`avail-end-${d}`)?.value + ':00',
    is_active: document.getElementById(`avail-active-${d}`)?.checked || false
  }));
  try {
    const res = await fetch(`${API}/trainers/${session.linkedId}/availability`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({ slots })
    });
    if (!res.ok) throw new Error('Failed to update availability');
    toast('Weekly availability updated successfully!');
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitTrainerAddExerciseForm(e) {
  e.preventDefault();
  const name = document.getElementById('lib-ex-name').value.trim();
  const category = document.getElementById('lib-ex-category').value;
  const sets = parseInt(document.getElementById('lib-ex-sets').value) || 3;
  const reps = parseInt(document.getElementById('lib-ex-reps').value) || 10;
  const instructions = document.getElementById('lib-ex-instructions').value.trim();
  try {
    const url = `${API}/trainers/${session.linkedId}/library?name=${encodeURIComponent(name)}&category=${encodeURIComponent(category)}&default_sets=${sets}&default_reps=${reps}&instructions=${encodeURIComponent(instructions)}`;
    const res = await fetch(url, { method: 'POST', headers: authHeaders() });
    if (!res.ok) throw new Error('Failed to add exercise');
    toast(`"${name}" added to exercise library!`);
    document.getElementById('trainer-add-exercise-form').reset();
    await loadTrainerLibrary(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitTrainerAnnouncementForm(e) {
  e.preventDefault();
  const payload = {
    trainer_id: session.linkedId,
    title: document.getElementById('ann-title').value.trim(),
    message: document.getElementById('ann-message').value.trim()
  };
  try {
    const res = await fetch(`${API}/trainers/${session.linkedId}/announcements`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to broadcast announcement');
    toast('Announcement broadcast to all assigned trainees!');
    document.getElementById('trainer-announcement-form').reset();
    await loadTrainerAnnouncements(session.linkedId);
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function submitPaymentForm(e) {
  e.preventDefault();
  const payload = {
    member_id: document.getElementById('pay-member-select').value,
    plan_id: document.getElementById('pay-plan-select').value,
    amount: parseFloat(document.getElementById('pay-amount').value),
    payment_method: document.getElementById('pay-method').value,
    renew_membership: document.getElementById('pay-renew-checkbox').checked,
    notes: document.getElementById('pay-notes').value || null,
    payment_type: 'Renewal'
  };
  try {
    const res = await fetch(`${API}/payments`, { method: 'POST', headers: authHeaders(), body: JSON.stringify(payload) });
    if (!res.ok) { const e = await res.json(); throw new Error(e.detail || 'Payment failed'); }
    closeModal('payment-modal');
    document.getElementById('payment-form').reset();
    toast('Payment recorded and membership renewed!');
    await loadPayments();
    await loadMembers();
    await loadDashboardStats();
    await loadAnalyticsCharts();
  } catch (err) { toast(err.message, 'error'); }
}

async function submitSessionForm(e) {
  e.preventDefault();
  const payload = {
    trainer_id: document.getElementById('session-trainer-select').value,
    member_id: document.getElementById('session-member-select').value,
    session_date: document.getElementById('session-date').value,
    start_time: document.getElementById('session-start').value + ':00',
    end_time: document.getElementById('session-end').value + ':00',
    topic: document.getElementById('session-topic').value || null,
    status: 'Scheduled'
  };
  try {
    const res = await fetch(`${API}/training-sessions`, { method: 'POST', headers: authHeaders(), body: JSON.stringify(payload) });
    if (!res.ok) { const e = await res.json(); throw new Error(e.detail || 'Booking failed'); }
    closeModal('session-modal');
    document.getElementById('session-form').reset();
    toast('Training session scheduled!');
    await loadSessions();
    await loadAnalyticsCharts();
  } catch (err) { toast(err.message, 'error'); }
}

function openRenewalForMember(memberId) {
  document.getElementById('pay-member-select').value = memberId;
  openModal('payment-modal');
}

function updateConnectionStatus(connected) {
  const badge = document.getElementById('connection-status');
  const text = document.getElementById('status-text');
  if (badge && text) {
    badge.className = 'status-badge ' + (connected ? 'online' : 'offline');
    text.textContent = connected ? 'Connected' : 'Disconnected';
  }
}

function populateDropdowns() {
  const memberDropdowns = ['checkin-member-select', 'pay-member-select', 'session-member-select'];
  const memberOptions = `<option value="">-- Choose Member --</option>` +
    state.members.map(m => `<option value="${m.id}">${esc(m.full_name)} (${esc(m.email)})</option>`).join('');
  memberDropdowns.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = memberOptions;
  });

  const planDropdowns = ['member-plan', 'pay-plan-select'];
  const planOptions = `<option value="">-- Select Plan --</option>` +
    state.plans.map(p => `<option value="${p.id}">${esc(p.name)} ($${parseFloat(p.price).toFixed(0)} / ${p.duration_days}d)</option>`).join('');
  planDropdowns.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = planOptions;
  });

  const trainerDropdowns = ['member-trainer', 'session-trainer-select', 'book-trainer-select'];
  const trainerOptions = `<option value="">-- Choose Trainer --</option>` +
    state.trainers.filter(t => t.is_available).map(t => `<option value="${t.id}">${esc(t.full_name)} — ${esc(t.specialization)}</option>`).join('');
  trainerDropdowns.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = trainerOptions;
  });
}
