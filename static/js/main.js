const searchInput = document.querySelector('.search-form input');
if (searchInput) {
  let timer;
  searchInput.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const q = searchInput.value.trim();
      if (q.length < 2) return;
      const res  = await fetch(`/api/produtos?q=${encodeURIComponent(q)}`);
      const data = await res.json();
      console.log('Sugestões:', data.map(p => p.name));
    }, 300);
  });
}

document.querySelectorAll('.cart-remove').forEach(btn => {
  btn.addEventListener('click', e => {
    if (!confirm('Remover este artigo do cesto?')) e.preventDefault();
  });
});

const observer = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.style.opacity = '1';
      e.target.style.transform = 'translateY(0)';
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('.product-card, .cat-card').forEach(card => {
  card.style.opacity = '0';
  card.style.transform = 'translateY(16px)';
  card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
  observer.observe(card);
});

// Slider do hero
let currentSlide = 0;
const slides = document.querySelectorAll('.hero-slide');
const dots = document.querySelectorAll('.hero-dot');

function goSlide(n) {
  slides[currentSlide].classList.remove('active');
  dots[currentSlide].classList.remove('active');
  currentSlide = n;
  slides[currentSlide].classList.add('active');
  dots[currentSlide].classList.add('active');
}

if (slides.length > 0) {
  setInterval(() => {
    goSlide((currentSlide + 1) % slides.length);
  }, 4000);
}
