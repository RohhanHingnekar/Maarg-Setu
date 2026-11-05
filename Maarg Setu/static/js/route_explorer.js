/**
 * MAARGSETU - Route Explorer & Stop Directory Filtering
 */

document.addEventListener('DOMContentLoaded', () => {
  const routeSearchInput = document.getElementById('searchRouteExplorerInput');
  const stopSearchInput = document.getElementById('searchStopDirectoryInput');

  // Filter bus routes cards
  if (routeSearchInput) {
    routeSearchInput.addEventListener('input', function() {
      const q = this.value.toLowerCase().trim();
      document.querySelectorAll('.route-directory-card').forEach(card => {
        const routeNum = card.getAttribute('data-route-number') || '';
        const routeName = card.getAttribute('data-route-name') || '';
        const stops = card.getAttribute('data-stops') || '';

        if (routeNum.toLowerCase().includes(q) || routeName.toLowerCase().includes(q) || stops.toLowerCase().includes(q)) {
          card.style.display = 'block';
        } else {
          card.style.display = 'none';
        }
      });
    });
  }

  // Filter bus stops list
  if (stopSearchInput) {
    stopSearchInput.addEventListener('input', function() {
      const q = this.value.toLowerCase().trim();
      document.querySelectorAll('.stop-directory-row').forEach(row => {
        const name = row.getAttribute('data-stop-name') || '';
        const area = row.getAttribute('data-stop-area') || '';

        if (name.toLowerCase().includes(q) || area.toLowerCase().includes(q)) {
          row.style.display = '';
        } else {
          row.style.display = 'none';
        }
      });
    });
  }
});
