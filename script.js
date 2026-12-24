/* =====================================================
   SAYT.BUSINESS.TJ
   JAVASCRIPT
   ===================================================== */

/* ⚠️ ВСТАВЬ СЮДА URL СВОЕГО БОТА НА RENDER
   Например:
   const ORDER_API = "https://sayt-business-bot.onrender.com/api/order";
*/
const ORDER_API = "https://ВСТАВЬ_СВОЙ_URL_С_RENDER/api/order";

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

        if (nav) nav.classList.remove("active");
        if (menuBtn) menuBtn.textContent = "☰";

    });

});


/* =====================================================
   HEADER SCROLL
   ===================================================== */

const header = document.getElementById("header");

window.addEventListener("scroll", () => {

    if (!header) return;

    if (window.scrollY > 50) {

        header.classList.add("scrolled");

    } else {

        header.classList.remove("scrolled");

    }

});


/* =====================================================
   SCROLL REVEAL ANIMATION
   ===================================================== */

const revealElements = document.querySelectorAll(".reveal");

if ("IntersectionObserver" in window) {

    const revealObserver = new IntersectionObserver(

        (entries) => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {

                    entry.target.classList.add("visible");

                    revealObserver.unobserve(entry.target);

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

} else {

    revealElements.forEach(element => {

        element.classList.add("visible");

    });

}


/* =====================================================
   STATISTICS COUNTER
   ===================================================== */

const statNumbers = document.querySelectorAll("[data-number]");

let statsStarted = false;


function animateStats() {

    if (statsStarted) {
        return;
    }

    statsStarted = true;

    statNumbers.forEach(number => {

        const target = Number(number.dataset.number);

        let current = 0;

        const duration = 1600;

        const startTime = performance.now();


        function update(currentTime) {

            const elapsed = currentTime - startTime;

            const progress = Math.min(elapsed / duration, 1);

            const ease = 1 - Math.pow(1 - progress, 3);

            current = Math.floor(target * ease);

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

const statsSection = document.querySelector(".stats");

if (statsSection && "IntersectionObserver" in window) {

    const statsObserver = new IntersectionObserver(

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

} else {

    animateStats();

}


/* =====================================================
   BACK TO TOP BUTTON
   ===================================================== */

const topBtn = document.getElementById("topBtn");

if (topBtn) {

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

}


/* =====================================================
   BUTTON CLICK EFFECT
   ===================================================== */

const buttons = document.querySelectorAll(".btn");

buttons.forEach(button => {

    button.addEventListener("click", () => {

        button.style.transform = "scale(0.96)";

        setTimeout(() => {

            button.style.transform = "";

        }, 120);

    });

});


/* =====================================================
   MOUSE PARALLAX FOR CODE WINDOW
   ===================================================== */

const codeWindow = document.querySelector(".code-window");

if (codeWindow && window.innerWidth > 700) {

    document.addEventListener("mousemove", event => {

        const x = (window.innerWidth / 2 - event.clientX) / 70;

        const y = (window.innerHeight / 2 - event.clientY) / 70;

        codeWindow.style.transform =
            `translateY(0) rotateY(${x}deg) rotateX(${-y}deg)`;

    });

}


/* =====================================================
   FAQ
   ===================================================== */

const faqItems = document.querySelectorAll(".faq-list details");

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
   ORDER FORM -> TELEGRAM BOT
   ===================================================== */

const orderForm = document.getElementById("orderForm");
const formStatus = document.getElementById("formStatus");
const orderSubmit = document.getElementById("orderSubmit");

function setStatus(text, type) {

    if (!formStatus) return;

    formStatus.textContent = text;

    formStatus.className = "form-status " + (type || "");

}

if (orderForm) {

    orderForm.addEventListener("submit", async (e) => {

        e.preventDefault();

        const name = (document.getElementById("orderName")?.value || "").trim();
        const contact = (document.getElementById("orderContact")?.value || "").trim();
        const service = (document.getElementById("orderService")?.value || "Не указано").trim();
        const message = (document.getElementById("orderMessage")?.value || "").trim();
        const company = (orderForm.querySelector('input[name="company"]')?.value || "").trim();

        if (!name || !contact || !message) {

            setStatus("Заполни имя, контакт и сообщение.", "error");
            return;

        }

        if (!ORDER_API || ORDER_API.includes("ВСТАВЬ")) {

            setStatus("⚠️ URL бота ещё не указан в script.js (ORDER_API).", "error");
            return;

        }

        if (orderSubmit) {

            orderSubmit.disabled = true;
            orderSubmit.textContent = "Отправляю...";

        }

        setStatus("Отправляю заявку...", "loading");

        try {

            const resp = await fetch(ORDER_API, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    name,
                    contact,
                    service,
                    message,
                    company
                })

            });

            const raw = await resp.text();

            let data;

            try {

                data = JSON.parse(raw);

            } catch (err) {

                throw new Error("Сервер вернул не JSON: " + raw.slice(0, 100));

            }

            if (!resp.ok || !data.ok) {

                throw new Error(data.error || "Ошибка отправки");

            }

            setStatus("✅ Заявка отправлена! Отвечу в Telegram/Instagram в ближайшее время.", "success");

            orderForm.reset();

        } catch (err) {

            console.error(err);

            setStatus("❌ Не удалось отправить: " + err.message, "error");

        } finally {

            if (orderSubmit) {

                orderSubmit.disabled = false;
                orderSubmit.textContent = "🚀 Отправить заявку в Telegram";

            }

        }

    });

}


/* =====================================================
   INSTAGRAM TRACKING
   ===================================================== */

const instagramButtons = document.querySelectorAll('a[href*="instagram.com"]');

instagramButtons.forEach(button => {

    button.addEventListener("click", () => {

        console.log("Пользователь открыл Instagram 📸");

    });

});


/* =====================================================
   PAGE LOADED
   ===================================================== */

window.addEventListener("load", () => {

    document.body.classList.add("loaded");

    console.log("Все элементы сайта загружены ✅");

});
