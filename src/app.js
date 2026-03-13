(function () {
    "use strict";

    var cfg = window.__PULSE_CONFIG__ || {};

    // --- Clock ---
    function updateClock() {
        var el = document.getElementById("clock");
        if (el) el.textContent = new Date().toLocaleTimeString();
    }
    setInterval(updateClock, 1000);
    updateClock();

    // --- Animated counters ---
    function animateCounters() {
        document.querySelectorAll(".card-value").forEach(function (el) {
            var target = parseFloat(el.dataset.target);
            var decimals = parseInt(el.dataset.decimals || "0", 10);
            var prefix = el.dataset.prefix || "";
            var suffix = el.dataset.suffix || "";
            var duration = 1200;
            var start = performance.now();

            function tick(now) {
                var elapsed = now - start;
                var progress = Math.min(elapsed / duration, 1);
                var ease = 1 - Math.pow(1 - progress, 3);
                var current = target * ease;

                if (decimals > 0) {
                    el.textContent = prefix + current.toFixed(decimals) + suffix;
                } else {
                    el.textContent = prefix + Math.floor(current).toLocaleString() + suffix;
                }

                if (progress < 1) requestAnimationFrame(tick);
            }
            requestAnimationFrame(tick);
        });
    }
    animateCounters();

    // --- SVG chart ---
    function drawChart() {
        var svg = document.getElementById("chart");
        if (!svg) return;

        var visitors = [320, 480, 390, 520, 610, 540, 680];
        var conversions = [12, 18, 14, 22, 28, 24, 32];
        var days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
        var w = 700, h = 200, pad = 30;
        var maxV = Math.max.apply(null, visitors) * 1.15;
        var barW = (w - pad * 2) / days.length;

        var html = "";

        // Grid lines
        for (var g = 0; g < 4; g++) {
            var gy = pad + ((h - pad * 2) / 3) * g;
            html += '<line x1="' + pad + '" y1="' + gy + '" x2="' + (w - pad) + '" y2="' + gy + '" stroke="#2a2d3a" stroke-width="1"/>';
        }

        // Bars and labels
        for (var i = 0; i < days.length; i++) {
            var x = pad + i * barW + barW * 0.15;
            var bw = barW * 0.35;
            var vh = (visitors[i] / maxV) * (h - pad * 2);
            var ch = (conversions[i] / maxV) * (h - pad * 2) * 10;
            var vy = h - pad - vh;
            var cy = h - pad - ch;

            html += '<rect x="' + x + '" y="' + vy + '" width="' + bw + '" height="' + vh + '" rx="3" fill="#6366f1" opacity="0.85"/>';
            html += '<rect x="' + (x + bw + 2) + '" y="' + cy + '" width="' + bw + '" height="' + ch + '" rx="3" fill="#22d3ee" opacity="0.7"/>';
            html += '<text x="' + (x + bw) + '" y="' + (h - 8) + '" text-anchor="middle" fill="#8b8fa3" font-size="11">' + days[i] + '</text>';
        }

        svg.innerHTML = html;
    }
    drawChart();

    // --- Activity feed ---
    function renderActivity() {
        var list = document.getElementById("activity-list");
        if (!list) return;

        var items = [
            { text: "New signup from alex@acme.co", color: "#34d399", time: "2m ago" },
            { text: "Payment received — $49.00", color: "#6366f1", time: "8m ago" },
            { text: "Dashboard API limit at 80%", color: "#f59e0b", time: "14m ago" },
            { text: "Deployment succeeded (v1.3.2)", color: "#34d399", time: "31m ago" },
            { text: "SSL certificate renewed", color: "#22d3ee", time: "1h ago" },
        ];

        var html = "";
        for (var j = 0; j < items.length; j++) {
            html += '<div class="activity-item">';
            html += '<span class="activity-dot" style="background:' + items[j].color + '"></span>';
            html += '<span>' + items[j].text + '</span>';
            html += '<span class="activity-time">' + items[j].time + '</span>';
            html += '</div>';
        }
        list.innerHTML = html;
    }
    renderActivity();
})();
