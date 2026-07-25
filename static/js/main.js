(() => {
    const app = {
        init() {
            this.cacheDom();
            this.initTheme();
            this.initLoader();
            this.initScrollProgress();
            this.initBackToTop();
            this.initTypingEffect();
            this.initCounters();
            this.initSkillBars();
            this.initProjectFilter();
            this.initParticles();
            this.initCursor();
            this.initSmoothScroll();

            if (window.AOS) {
                AOS.init({ duration: 900, once: true, offset: 80 });
            }
        },

        cacheDom() {
            this.body = document.body;
            this.loader = document.getElementById('loader');
            this.progress = document.getElementById('scrollProgress');
            this.backToTop = document.getElementById('backToTop');
            this.themeToggle = document.querySelector('[data-theme-toggle]');
            this.cursor = document.getElementById('customCursor');
            this.cursorFollower = document.getElementById('cursorFollower');
            this.typingText = document.querySelector('[data-typing]');
            this.counterElements = document.querySelectorAll('[data-counter]');
            this.skillBars = document.querySelectorAll('[data-progress]');
            this.projectButtons = document.querySelectorAll('[data-filter]');
            this.projectItems = document.querySelectorAll('.project-item');
            this.canvas = document.getElementById('particlesCanvas');
        },

        initTheme() {
            const savedTheme = localStorage.getItem('portfolio-theme');
            const prefersLight = window.matchMedia('(prefers-color-scheme: light)').matches;
            const theme = savedTheme || (prefersLight ? 'light' : 'dark');
            this.applyTheme(theme);

            if (this.themeToggle) {
                this.themeToggle.addEventListener('click', () => {
                    const nextTheme = this.body.dataset.theme === 'light' ? 'dark' : 'light';
                    this.applyTheme(nextTheme);
                    localStorage.setItem('portfolio-theme', nextTheme);
                });
            }
        },

        applyTheme(theme) {
            this.body.dataset.theme = theme;
            if (this.themeToggle) {
                const icon = this.themeToggle.querySelector('i');
                if (icon) {
                    icon.className = theme === 'light' ? 'bi bi-sun' : 'bi bi-moon-stars';
                }
            }
        },

        initLoader() {
            window.addEventListener('load', () => {
                window.setTimeout(() => {
                    if (this.loader) {
                        this.loader.classList.add('is-hidden');
                    }
                }, 300);
            });
        },

        initScrollProgress() {
            const update = () => {
                const scrollTop = window.scrollY || document.documentElement.scrollTop;
                const height = document.documentElement.scrollHeight - window.innerHeight;
                const progress = height > 0 ? (scrollTop / height) * 100 : 0;
                if (this.progress) {
                    this.progress.style.width = `${progress}%`;
                }
                if (this.backToTop) {
                    this.backToTop.classList.toggle('show', scrollTop > 500);
                }
            };

            update();
            window.addEventListener('scroll', update, { passive: true });
        },

        initBackToTop() {
            if (this.backToTop) {
                this.backToTop.addEventListener('click', () => {
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                });
            }
        },

        initTypingEffect() {
            if (!this.typingText) {
                return;
            }

            const items = (this.typingText.dataset.typing || '').split('|').filter(Boolean);
            if (!items.length) {
                return;
            }

            let itemIndex = 0;
            let charIndex = 0;
            let deleting = false;

            const tick = () => {
                const current = items[itemIndex];
                const nextText = deleting ? current.slice(0, charIndex--) : current.slice(0, charIndex++);
                this.typingText.textContent = nextText;

                if (!deleting && charIndex > current.length) {
                    deleting = true;
                    window.setTimeout(tick, 1200);
                    return;
                }

                if (deleting && charIndex < 0) {
                    deleting = false;
                    itemIndex = (itemIndex + 1) % items.length;
                    charIndex = 0;
                }

                window.setTimeout(tick, deleting ? 55 : 90);
            };

            tick();
        },

        initCounters() {
            if (!this.counterElements.length) {
                return;
            }

            const animateCounter = (element) => {
                const targetText = element.textContent.trim();
                const numericMatch = targetText.match(/\d+/);
                if (!numericMatch) {
                    return;
                }

                const target = Number(numericMatch[0]);
                const suffix = targetText.replace(numericMatch[0], '');
                const duration = 1200;
                const start = performance.now();

                const step = (timestamp) => {
                    const progress = Math.min((timestamp - start) / duration, 1);
                    const value = Math.floor(progress * target);
                    element.textContent = `${value}${suffix}`;
                    if (progress < 1) {
                        requestAnimationFrame(step);
                    }
                };

                requestAnimationFrame(step);
            };

            const observer = new IntersectionObserver((entries, observerInstance) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        animateCounter(entry.target);
                        observerInstance.unobserve(entry.target);
                    }
                });
            }, { threshold: 0.6 });

            this.counterElements.forEach((element) => observer.observe(element));
        },

        initSkillBars() {
            if (!this.skillBars.length) {
                return;
            }

            const observer = new IntersectionObserver((entries, observerInstance) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) {
                        return;
                    }

                    const bar = entry.target;
                    const target = Number(bar.dataset.progress || 0);
                    bar.style.width = `${target}%`;
                    observerInstance.unobserve(bar);
                });
            }, { threshold: 0.35 });

            this.skillBars.forEach((bar) => observer.observe(bar));
        },

        initProjectFilter() {
            if (!this.projectButtons.length || !this.projectItems.length) {
                return;
            }

            this.projectButtons.forEach((button) => {
                button.addEventListener('click', () => {
                    const filter = button.dataset.filter;
                    this.projectButtons.forEach((item) => item.classList.remove('active'));
                    button.classList.add('active');

                    this.projectItems.forEach((item) => {
                        const visible = filter === 'all' || item.dataset.category === filter;
                        item.style.display = visible ? '' : 'none';
                    });
                });
            });
        },

        initParticles() {
            if (!this.canvas) {
                return;
            }

            const context = this.canvas.getContext('2d');
            const particles = [];
            const maxParticles = window.innerWidth < 768 ? 28 : 54;

            const resize = () => {
                this.canvas.width = window.innerWidth * window.devicePixelRatio;
                this.canvas.height = window.innerHeight * window.devicePixelRatio;
                context.setTransform(window.devicePixelRatio, 0, 0, window.devicePixelRatio, 0, 0);
            };

            const createParticle = () => ({
                x: Math.random() * window.innerWidth,
                y: Math.random() * window.innerHeight,
                size: 1 + Math.random() * 2.2,
                speedX: -0.12 + Math.random() * 0.24,
                speedY: -0.1 + Math.random() * 0.2,
                alpha: 0.2 + Math.random() * 0.55,
            });

            const initParticles = () => {
                particles.length = 0;
                for (let index = 0; index < maxParticles; index += 1) {
                    particles.push(createParticle());
                }
            };

            const draw = () => {
                context.clearRect(0, 0, window.innerWidth, window.innerHeight);
                particles.forEach((particle) => {
                    particle.x += particle.speedX;
                    particle.y += particle.speedY;

                    if (particle.x < -20) particle.x = window.innerWidth + 20;
                    if (particle.x > window.innerWidth + 20) particle.x = -20;
                    if (particle.y < -20) particle.y = window.innerHeight + 20;
                    if (particle.y > window.innerHeight + 20) particle.y = -20;

                    context.beginPath();
                    context.fillStyle = `rgba(76, 201, 240, ${particle.alpha})`;
                    context.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
                    context.fill();
                });

                requestAnimationFrame(draw);
            };

            resize();
            initParticles();
            draw();

            window.addEventListener('resize', () => {
                resize();
                initParticles();
            });
        },

        initCursor() {
            if (!this.cursor || !this.cursorFollower || window.matchMedia('(pointer: coarse)').matches) {
                return;
            }

            const move = (event) => {
                const { clientX, clientY } = event;
                this.cursor.style.opacity = '1';
                this.cursorFollower.style.opacity = '1';
                this.cursor.style.transform = `translate(${clientX}px, ${clientY}px)`;
                this.cursorFollower.style.transform = `translate(${clientX}px, ${clientY}px)`;
            };

            window.addEventListener('mousemove', move);
            window.addEventListener('mouseleave', () => {
                this.cursor.style.opacity = '0';
                this.cursorFollower.style.opacity = '0';
            });
        },

        initSmoothScroll() {
            const navLinks = document.querySelectorAll('.navbar a.nav-link[href*="#"]');
            const collapseEl = document.getElementById('mainNav');
            const collapseInstance = collapseEl && window.bootstrap ? bootstrap.Collapse.getOrCreateInstance(collapseEl, { toggle: false }) : null;

            navLinks.forEach((link) => {
                link.addEventListener('click', (event) => {
                    const href = link.getAttribute('href') || '';
                    const hashIndex = href.indexOf('#');
                    if (hashIndex < 0) {
                        return;
                    }

                    const targetId = href.slice(hashIndex + 1);
                    if (!targetId) {
                        return;
                    }

                    const target = document.getElementById(targetId);
                    if (!target) {
                        return;
                    }

                    event.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    history.replaceState(null, '', `#${targetId}`);

                    if (collapseInstance && collapseEl.classList.contains('show')) {
                        collapseInstance.hide();
                    }
                });
            });
        },
    };

    document.addEventListener('DOMContentLoaded', () => app.init());
})();
