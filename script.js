/* =====================================================
   SAYT.BUSINESS.TJ
   JAVASCRIPT
   ===================================================== */

console.log("SAYT.BUSINESS.TJ запущен 🚀");


/* =====================================================
   MOBILE MENU
   ===================================================== */

const menuBtn = document.getElementById("menuBtn");
const nav = document.getElementById("nav");

if (menuBtn && nav) {

    menuBtn.addEventListener("click", () => {

        nav.classList.toggle("active");

        if (nav.classList.contains("active")) {
            menuBtn.textContent = "✕";
        } else {
            menuBtn.textContent = "☰";
        }

    });

}


/* =====================================================
   CLOSE MOBILE MENU
   ===================================================== */

const navLinks = document.querySelectorAll(".nav a");

navLinks.forEach(link => {

    link.addEventListener("click", () => {

        nav.classList.remove("active");

        menuBtn.textContent = "☰";

    });

});


/* =====================================================
   HEADER SCROLL
   ===================================================== */

const header = document.getElementById("header");

window.addEventListener("scroll", () => {

    if (window.scrollY > 50) {

        header.classList.add("scrolled");

    } else {

        header.classList.remove("scrolled");

    }

});


/* =====================================================
   SCROLL REVEAL ANIMATION
   ===================================================== */

const revealElements =
    document.querySelectorAll(".reveal");

const revealObserver =
    new IntersectionObserver(

        (entries) => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {

                    entry.target.classList.add("visible");

                    revealObserver.unobserve(
                        entry.target
                    );

                }

            });

        },

        {
            threshold: 0.12
        }

    );


revealElements.forEach(element => {

    revealObserver.observe(element);

});


/* =====================================================
   STATISTICS COUNTER
   ===================================================== */

const statNumbers =
    document.querySelectorAll("[data-number]");

let statsStarted = false;


function animateStats() {

    if (statsStarted) {
        return;
    }

    statsStarted = true;

    statNumbers.forEach(number => {

        const target =
            Number(number.dataset.number);

        let current = 0;

        const duration = 1600;

        const startTime =
            performance.now();


        function update(currentTime) {

            const elapsed =
                currentTime - startTime;

            const progress =
                Math.min(
                    elapsed / duration,
                    1
                );

            const ease =
                1 - Math.pow(
                    1 - progress,
                    3
                );

            current =
                Math.floor(
                    target * ease
                );

            number.textContent = current;

            if (progress < 1) {

                requestAnimationFrame(update);

            } else {

                number.textContent = target;

            }

        }

        requestAnimationFrame(update);

    });

}


/* =====================================================
   STATS OBSERVER
   ===================================================== */

const statsSection =
    document.querySelector(".stats");

if (statsSection) {

    const statsObserver =
        new IntersectionObserver(

            entries => {

                if (entries[0].isIntersecting) {

                    animateStats();

                    statsObserver.disconnect();

                }

            },

            {
                threshold: 0.3
            }

        );

    statsObserver.observe(statsSection);

}


/* =====================================================
   BACK TO TOP BUTTON
   ===================================================== */

const topBtn =
    document.getElementById("topBtn");

window.addEventListener("scroll", () => {

    if (window.scrollY > 500) {

        topBtn.classList.add("show");

    } else {

        topBtn.classList.remove("show");

    }

});


topBtn.addEventListener("click", () => {

    window.scrollTo({

        top: 0,

        behavior: "smooth"

    });

});


/* =====================================================
   BUTTON CLICK EFFECT
   ===================================================== */

const buttons =
    document.querySelectorAll(".btn");

buttons.forEach(button => {

    button.addEventListener("click", () => {

        button.style.transform =
            "scale(0.96)";

        setTimeout(() => {

            button.style.transform = "";

        }, 120);

    });

});


/* =====================================================
   MOUSE PARALLAX FOR CODE WINDOW
   ===================================================== */

const codeWindow =
    document.querySelector(".code-window");

if (codeWindow && window.innerWidth > 700) {

    document.addEventListener(
        "mousemove",
        event => {

            const x =
                (window.innerWidth / 2 -
                    event.clientX) / 70;

            const y =
                (window.innerHeight / 2 -
                    event.clientY) / 70;

            codeWindow.style.transform =
                `translateY(0)
                 rotateY(${x}deg)
                 rotateX(${-y}deg)`;

        }
    );

}


/* =====================================================
   FAQ
   ===================================================== */

const faqItems =
    document.querySelectorAll(".faq-list details");

faqItems.forEach(item => {

    item.addEventListener("toggle", () => {

        if (item.open) {

            faqItems.forEach(other => {

                if (other !== item) {

                    other.removeAttribute("open");

                }

            });

        }

    });

});


/* =====================================================
   INSTAGRAM TRACKING
   ===================================================== */

const instagramButtons =
    document.querySelectorAll(
        'a[href*="instagram.com"]'
    );

instagramButtons.forEach(button => {

    button.addEventListener("click", () => {

        console.log(
            "Пользователь открыл Instagram 📸"
        );

    });

});


/* =====================================================
   CURRENT YEAR
   ===================================================== */

const copyright =
    document.querySelector(".copyright");

if (copyright) {

    copyright.textContent =
        `© ${new Date().getFullYear()} SAYT.BUSINESS.TJ`;

}


/* =====================================================
   PAGE LOADED
   ===================================================== */

window.addEventListener("load", () => {

    document.body.classList.add("loaded");

    console.log(
        "Все элементы сайта загружены ✅"
    );

});
