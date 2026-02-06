// Simple World Map - Interactive SVG
// Highlights countries based on proxy count

const WorldMap = {
    countryData: {},

    // Country name mapping
    countryNames: {
        'jp': 'Japan',
        'us': 'United States',
        'de': 'Germany',
        'gb': 'United Kingdom',
        'fr': 'France',
        'ca': 'Canada',
        'au': 'Australia',
        'sg': 'Singapore',
        'kr': 'South Korea',
        'nl': 'Netherlands',
        'ch': 'Switzerland',
        'se': 'Sweden',
        'no': 'Norway',
        'fi': 'Finland',
        'it': 'Italy',
        'es': 'Spain',
        'br': 'Brazil',
        'in': 'India',
        'ru': 'Russia',
        'cn': 'China'
    },

    init: function () {
        this.loadCountryStats();
        this.setupTooltip();
    },

    loadCountryStats: function () {
        fetch('/api/country-stats')
            .then(response => response.json())
            .then(data => {
                this.countryData = data;
                this.highlightCountries();
            })
            .catch(err => console.error('Failed to load country stats:', err));
    },

    highlightCountries: function () {
        const svg = document.getElementById('world-map-svg');
        if (!svg) return;

        for (const [code, count] of Object.entries(this.countryData)) {
            const path = svg.querySelector(`#${code.toLowerCase()}`);
            if (path) {
                path.classList.add('has-proxies');
                path.dataset.count = count;
                path.dataset.code = code;
            }
        }
    },

    setupTooltip: function () {
        const tooltip = document.getElementById('map-tooltip');
        const svg = document.getElementById('world-map-svg');
        if (!svg || !tooltip) return;

        svg.addEventListener('mousemove', (e) => {
            const path = e.target.closest('path');
            if (path && path.dataset.code) {
                const code = path.dataset.code;
                const count = this.countryData[code] || 0;
                const name = this.countryNames[code.toLowerCase()] || code;

                tooltip.innerHTML = `<strong>${name}</strong><br>${count} proxy${count > 1 ? 's' : ''}`;
                tooltip.style.left = (e.pageX + 10) + 'px';
                tooltip.style.top = (e.pageY - 30) + 'px';
                tooltip.classList.add('show');
            } else {
                tooltip.classList.remove('show');
            }
        });

        svg.addEventListener('mouseleave', () => {
            tooltip.classList.remove('show');
        });

        svg.addEventListener('click', (e) => {
            const path = e.target.closest('path');
            if (path && path.dataset.code) {
                const code = path.dataset.code;
                const count = this.countryData[code] || 0;
                if (count > 0) {
                    const name = this.countryNames[code.toLowerCase()] || code;
                    document.getElementById('countryFilter').value = name;
                    if (typeof filterProxies === 'function') {
                        filterProxies();
                    }
                    if (typeof showToast === 'function') {
                        showToast(`Filtered: ${name} (${count} proxies)`);
                    }
                }
            }
        });
    }
};

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => WorldMap.init());
