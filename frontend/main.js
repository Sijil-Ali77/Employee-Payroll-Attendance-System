const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) {
    e.target.classList.add('show');
    if (e.target.dataset.count) count(e.target);
    io.unobserve(e.target);
  }
}), { threshold: .2 });

document.querySelectorAll('.reveal').forEach(el => io.observe(el));

function count(el) {
  const end = +el.dataset.count;
  let n = 0;
  const t = setInterval(() => {
    n += Math.ceil(end / 60);
    if (n >= end) { n = end; clearInterval(t); }
    el.textContent = n + (el.dataset.suffix || '');
  }, 25);
}

const moon = document.querySelector('.moon'),
      title = document.querySelector('.hero-title');
if (moon) document.addEventListener('mousemove', e => {
  const x = (e.clientX / innerWidth - .5),
        y = (e.clientY / innerHeight - .5);
  moon.style.transform = `translate(${x * -40}px,${y * -30}px)`;
  title.style.transform = `translate(${x * 20}px,${y * 10}px)`;
});

const form = document.getElementById('inquiryForm');
if (form) form.addEventListener('submit', e => {
  e.preventDefault();
  form.classList.add('was-validated');
  if (form.checkValidity()) {
    form.classList.add('d-none');
    document.getElementById('thanks').classList.remove('d-none');
  }
});
