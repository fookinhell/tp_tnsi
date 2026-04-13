/* ============================================================
   Slides navigation – Produire du code en entreprise
   ============================================================
   Charge les slides depuis des fichiers séparés (content/),
   puis gère la navigation clavier / clic / tactile.
   Fonctionne aussi en mode "inline" (fichier buildé).
   ============================================================ */

const SLIDE_FILES = [
  'content/01-title.html',
  'content/02-le-probleme.html',
  'content/03-spaghetti.html',
  'content/04-panorama.html',
  'content/05-monolithe-couches.html',
  'content/06-microservices.html',
  'content/07-hexagonale-concept.html',
  'content/08-hexagonale-chatbot.html',
  'content/09-solid.html',
  'content/10-tdd.html',
  'content/11-anatomie-test.html',
  'content/12-ia-coder.html',
  'content/13-cadrer-ia.html',
  'content/14-recap.html',
];

let slides = [];
let current = 0;

// ---- Chargement ----

async function init() {
  const container = document.getElementById('slides-container');

  // Mode inline : les slides sont deja dans le DOM (fichier builde)
  let existing = container.querySelectorAll('.slide');

  if (existing.length === 0) {
    // Mode dev : on fetch chaque fichier
    for (const file of SLIDE_FILES) {
      try {
        const res  = await fetch(file);
        const html = await res.text();
        container.insertAdjacentHTML('beforeend', html);
      } catch (err) {
        console.error('Impossible de charger ' + file, err);
      }
    }
  }

  slides = Array.from(container.querySelectorAll('.slide'));

  if (slides.length > 0) {
    slides[0].classList.add('active');
  }

  hljs.highlightAll();
  updateProgress();
  setupNavigation();
}

// ---- Navigation ----

function showSlide(index) {
  if (index < 0 || index >= slides.length) return;
  slides[current].classList.remove('active');
  current = index;
  slides[current].classList.add('active');
  updateProgress();
}

function updateProgress() {
  const bar     = document.getElementById('progress-bar');
  const counter = document.getElementById('slide-counter');
  const pct     = ((current + 1) / slides.length) * 100;

  if (bar)     bar.style.width    = pct + '%';
  if (counter) counter.textContent = (current + 1) + ' / ' + slides.length;
}

function setupNavigation() {
  // Clavier
  document.addEventListener('keydown', function (e) {
    switch (e.key) {
      case 'ArrowRight':
      case ' ':
        e.preventDefault();
        showSlide(current + 1);
        break;
      case 'ArrowLeft':
        e.preventDefault();
        showSlide(current - 1);
        break;
      case 'Home':
        e.preventDefault();
        showSlide(0);
        break;
      case 'End':
        e.preventDefault();
        showSlide(slides.length - 1);
        break;
    }
  });

  // Clic : moitie droite = suivant, moitie gauche = precedent
  document.addEventListener('click', function (e) {
    if (e.target.closest('a, button, pre, code')) return;
    if (e.clientX > window.innerWidth / 2) {
      showSlide(current + 1);
    } else {
      showSlide(current - 1);
    }
  });

  // Tactile (swipe)
  let touchStartX = 0;
  document.addEventListener('touchstart', function (e) {
    touchStartX = e.changedTouches[0].clientX;
  });
  document.addEventListener('touchend', function (e) {
    const diff = touchStartX - e.changedTouches[0].clientX;
    if (Math.abs(diff) > 50) {
      if (diff > 0) showSlide(current + 1);
      else          showSlide(current - 1);
    }
  });
}

// ---- Lancement ----
init();
