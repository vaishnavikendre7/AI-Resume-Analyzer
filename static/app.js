/* ════════════════════════════════════════════════
   ResumeIQ — app.js
════════════════════════════════════════════════ */

// ── Navbar scroll effect ─────────────────────
window.addEventListener('scroll', () => {
  document.getElementById('mainNav')
    .classList.toggle('scrolled', window.scrollY > 40);
});

// ── Drag & Drop ──────────────────────────────
const dropZone = document.getElementById('dropZone');
let selectedFile = null;

['dragenter','dragover'].forEach(evt => {
  dropZone.addEventListener(evt, e => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
  });
});
['dragleave','drop'].forEach(evt => {
  dropZone.addEventListener(evt, e => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
  });
});
dropZone.addEventListener('drop', e => {
  const file = e.dataTransfer.files[0];
  if (file) processFile(file);
});

function handleFileSelect(event) {
  const file = event.target.files[0];
  if (file) processFile(file);
}

function processFile(file) {
  if (!file.name.toLowerCase().endsWith('.pdf')) {
    showUploadError('Only PDF files are supported. Please upload a .pdf file.');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showUploadError('File too large. Maximum size is 10MB.');
    return;
  }
  selectedFile = file;
  document.getElementById('uploadError').classList.add('d-none');
  document.getElementById('dropTitle').textContent  = 'Resume selected!';
  document.getElementById('dropSub').classList.add('d-none');
  document.getElementById('dropIcon').classList.add('d-none');
  document.getElementById('dropFileInfo').classList.remove('d-none');
  document.getElementById('fileName').textContent   = file.name;
  dropZone.classList.add('has-file');
  document.getElementById('analyzeBtn').disabled = false;
}

function removeFile(e) {
  e.stopPropagation();
  selectedFile = null;
  document.getElementById('fileInput').value = '';
  document.getElementById('dropTitle').textContent = 'Drop your resume here';
  document.getElementById('dropSub').classList.remove('d-none');
  document.getElementById('dropIcon').classList.remove('d-none');
  document.getElementById('dropFileInfo').classList.add('d-none');
  dropZone.classList.remove('has-file');
  document.getElementById('analyzeBtn').disabled = true;
  document.getElementById('uploadError').classList.add('d-none');
}

// ── Analyze Resume ───────────────────────────
async function analyzeResume() {
  if (!selectedFile) return;

  const btn        = document.getElementById('analyzeBtn');
  const btnContent = document.getElementById('btnContent');
  const btnLoader  = document.getElementById('btnLoader');

  // Loading state
  btn.disabled = true;
  btnContent.classList.add('d-none');
  btnLoader.classList.remove('d-none');
  document.getElementById('uploadError').classList.add('d-none');
  document.getElementById('resultsSection').classList.add('d-none');

  const formData = new FormData();
  formData.append('resume', selectedFile);

  try {
    const response = await fetch('/analyze', {
      method: 'POST',
      body: formData,
    });
    const data = await response.json();

    if (!response.ok) {
      showUploadError(data.error || 'Analysis failed. Please try again.');
      return;
    }

    renderResults(data);

  } catch (err) {
    showUploadError('Network error — is the Flask server running on port 5000?');
  } finally {
    btn.disabled = false;
    btnContent.classList.remove('d-none');
    btnLoader.classList.add('d-none');
  }
}

// ── Render Results ───────────────────────────
function renderResults(data) {
  const section = document.getElementById('resultsSection');
  section.classList.remove('d-none');

  // Category icons map
  const icons = {
    'Data Science'     : '🤖',
    'Web Development'  : '🌐',
    'Android'          : '📱',
    'iOS'              : '🍎',
    'DevOps'           : '⚙️',
    'Cybersecurity'    : '🔒',
    'Database'         : '🗄️',
    'Business Analyst' : '📊',
    'HR'               : '👥',
    'Marketing'        : '📣',
  };

  // ── Category ──
  document.getElementById('categoryIcon').textContent = icons[data.category] || '💼';
  document.getElementById('categoryName').textContent = data.category;
  document.getElementById('categoryTag').textContent  = data.category;
  if (data.confidence !== null && data.confidence !== undefined) {
    document.getElementById('confVal').textContent = `${data.confidence}%`;
  } else {
    document.getElementById('confWrap').style.display = 'none';
  }

  // ── ATS Score ──
  renderATSGauge(data.ats_score);
  document.getElementById('atsNum').textContent = data.ats_score;
  const verdict = data.ats_score >= 80 ? '✦ Excellent'
                : data.ats_score >= 60 ? '◈ Good — minor improvements needed'
                : data.ats_score >= 40 ? '◇ Fair — needs work'
                : '△ Needs significant improvement';
  const vColor  = data.ats_score >= 80 ? '#00ff88'
                : data.ats_score >= 60 ? '#00f0ff'
                : data.ats_score >= 40 ? '#ffb800'
                : '#ff4757';
  const verdictEl = document.getElementById('atsVerdict');
  verdictEl.textContent  = verdict;
  verdictEl.style.color  = vColor;

  // ── Stats ──
  document.getElementById('wordCount').textContent    = (data.word_count || 0).toLocaleString();
  document.getElementById('skillCount').textContent   = data.skills_found.length;
  document.getElementById('jobCount').textContent     = data.jobs.length;
  document.getElementById('missingCount').textContent = data.missing_skills.length;

  // ── ATS Breakdown ──
  renderATSBreakdown(data.ats_breakdown || {});

  // ── Skill Chart ──
  renderSkillChart(data);

  // ── Skills Found ──
  const sfEl = document.getElementById('skillsFound');
  sfEl.innerHTML = '';
  if (data.skills_found.length === 0) {
    sfEl.innerHTML = '<span style="color:var(--text-soft);font-size:.85rem">No known skills detected. Try a more detailed resume.</span>';
  } else {
    data.skills_found.forEach((s, i) => {
      const tag = document.createElement('span');
      tag.className = 'skill-tag found';
      tag.textContent = s;
      tag.style.animationDelay = `${i * 0.04}s`;
      sfEl.appendChild(tag);
    });
  }

  // ── Missing Skills ──
  const msEl = document.getElementById('missingSkills');
  msEl.innerHTML = '';
  if (data.missing_skills.length === 0) {
    msEl.innerHTML = '<span style="color:var(--green);font-size:.85rem">🎉 Great! Your resume covers the key skills for this category.</span>';
  } else {
    data.missing_skills.forEach((s, i) => {
      const tag = document.createElement('span');
      tag.className = 'skill-tag missing';
      tag.innerHTML = `<span style="opacity:.5">+</span> ${s}`;
      tag.style.animationDelay = `${i * 0.04}s`;
      msEl.appendChild(tag);
    });
  }

  // ── Job Recommendations ──
  const jobsEl = document.getElementById('jobsGrid');
  jobsEl.innerHTML = '';
  data.jobs.forEach((job, i) => {
    const col = document.createElement('div');
    col.className = 'col-lg-3 col-md-6';
    col.style.animationDelay = `${i * 0.08}s`;
    col.innerHTML = `
      <div class="job-card fade-up">
        <div class="job-title">${job.title}</div>
        <div class="job-company">${job.company}</div>
        <div class="job-location"><i class="bi bi-geo-alt-fill"></i>${job.location}</div>
        <div class="job-match-bar">
          <div class="job-match-fill" data-width="${job.match}"></div>
        </div>
        <div class="job-match-label">${job.match}% match</div>
      </div>`;
    jobsEl.appendChild(col);
  });

  // Animate job match bars after render
  setTimeout(() => {
    document.querySelectorAll('.job-match-fill').forEach(bar => {
      bar.style.width = bar.dataset.width + '%';
    });
  }, 200);

  // Scroll to results
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── ATS Gauge (Chart.js doughnut) ───────────
let atsChart = null;
function renderATSGauge(score) {
  const ctx = document.getElementById('atsGauge').getContext('2d');
  if (atsChart) atsChart.destroy();

  const color = score >= 80 ? '#00ff88'
              : score >= 60 ? '#00f0ff'
              : score >= 40 ? '#ffb800'
              : '#ff4757';

  atsChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      datasets: [{
        data: [score, 100 - score],
        backgroundColor: [color, 'rgba(255,255,255,.05)'],
        borderWidth: 0,
        borderRadius: [4, 0],
      }]
    },
    options: {
      cutout: '78%',
      rotation: -90,
      circumference: 180,
      responsive: false,
      animation: { duration: 1200, easing: 'easeInOutQuart' },
      plugins: { legend: { display: false }, tooltip: { enabled: false } }
    }
  });
}

// ── ATS Breakdown bars ───────────────────────
function renderATSBreakdown(breakdown) {
  const el = document.getElementById('atsBreakdown');
  el.innerHTML = '';
  const maxPts = { 'Skill Match': 40, 'Content Richness': 20, 'Keyword Density': 20, 'Section Structure': 20 };

  Object.entries(breakdown).forEach(([label, val]) => {
    const max = maxPts[label] || 20;
    const pct = Math.round((val / max) * 100);
    const div = document.createElement('div');
    div.className = 'ats-bar-item';
    div.innerHTML = `
      <div class="ats-bar-header">
        <span>${label}</span>
        <span>${val} / ${max} pts</span>
      </div>
      <div class="ats-bar-track">
        <div class="ats-bar-fill" data-width="${pct}"></div>
      </div>`;
    el.appendChild(div);
  });

  setTimeout(() => {
    document.querySelectorAll('.ats-bar-fill').forEach(bar => {
      bar.style.width = bar.dataset.width + '%';
    });
  }, 200);
}

// ── Skill Chart (radar/bar) ──────────────────
let skillChart = null;
function renderSkillChart(data) {
  const ctx = document.getElementById('skillChart').getContext('2d');
  if (skillChart) skillChart.destroy();

  // Top categories by skill overlap
  const SKILLS_DB = {
    'Python / ML' : ['python','machine learning','deep learning','tensorflow','scikit-learn','keras','pytorch','numpy','pandas'],
    'Web / API'   : ['html','css','javascript','react','node.js','flask','django','rest api','typescript'],
    'Data / SQL'  : ['sql','postgresql','mysql','mongodb','tableau','power bi','data visualization','spark'],
    'DevOps'      : ['docker','kubernetes','git','ci/cd','aws','azure','linux','jenkins'],
    'Mobile'      : ['android studio','kotlin','java','swift','flutter','dart','firebase'],
  };

  const labels = Object.keys(SKILLS_DB);
  const found  = data.skills_found.map(s => s.toLowerCase());
  const counts = labels.map(cat =>
    SKILLS_DB[cat].filter(s => found.includes(s)).length
  );
  const maxes  = labels.map(cat => SKILLS_DB[cat].length);

  skillChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label: 'Skills Found',
          data: counts,
          backgroundColor: 'rgba(0,240,255,.25)',
          borderColor: '#00f0ff',
          borderWidth: 1.5,
          borderRadius: 4,
        },
        {
          label: 'Total Available',
          data: maxes,
          backgroundColor: 'rgba(255,255,255,.04)',
          borderColor: 'rgba(255,255,255,.1)',
          borderWidth: 1,
          borderRadius: 4,
        }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      animation: { duration: 1000 },
      plugins: {
        legend: { labels: { color: '#8a9ab8', font: { family: 'JetBrains Mono', size: 10 }, boxWidth: 12 } },
        tooltip: {
          backgroundColor: '#141c2e',
          titleColor: '#00f0ff',
          bodyColor: '#8a9ab8',
          borderColor: 'rgba(0,240,255,.2)',
          borderWidth: 1,
        }
      },
      scales: {
        x: { ticks: { color: '#8a9ab8', font: { family: 'JetBrains Mono', size: 9 } }, grid: { color: 'rgba(255,255,255,.04)' } },
        y: { ticks: { color: '#8a9ab8', stepSize: 1, font: { family: 'JetBrains Mono', size: 9 } }, grid: { color: 'rgba(255,255,255,.04)' }, beginAtZero: true }
      }
    }
  });
}

// ── Reset ────────────────────────────────────
function resetAnalysis() {
  removeFile({ stopPropagation: () => {} });
  document.getElementById('resultsSection').classList.add('d-none');
  document.getElementById('upload').scrollIntoView({ behavior: 'smooth' });
}

// ── Helpers ──────────────────────────────────
function showUploadError(msg) {
  const el = document.getElementById('uploadError');
  document.getElementById('uploadErrorMsg').textContent = msg;
  el.classList.remove('d-none');
}

// ── Scroll reveal for feature/step cards ─────
const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry, i) => {
    if (entry.isIntersecting) {
      entry.target.style.opacity    = '1';
      entry.target.style.transform  = 'translateY(0)';
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('.feature-card, .how-step').forEach((el, i) => {
  el.style.opacity    = '0';
  el.style.transform  = 'translateY(24px)';
  el.style.transition = `opacity .5s ${i * 0.07}s ease, transform .5s ${i * 0.07}s ease`;
  revealObserver.observe(el);
});
