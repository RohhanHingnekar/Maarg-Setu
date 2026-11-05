/**
 * MAARGSETU - Admin Dashboard Operations & Chart.js Integration
 */

let destinationsChart = null;
let routesChart = null;

function initAdminCharts() {
  fetch('/api/admin/stats')
    .then(res => res.json())
    .then(data => {
      if (!data.success) return;

      // 1. Popular Destinations Chart
      const destCanvas = document.getElementById('destinationsChart');
      if (destCanvas && data.popular_destinations) {
        const labels = data.popular_destinations.map(d => d.destination.length > 20 ? d.destination.substring(0, 20) + '...' : d.destination);
        const counts = data.popular_destinations.map(d => d.count);

        destinationsChart = new Chart(destCanvas, {
          type: 'doughnut',
          data: {
            labels: labels,
            datasets: [{
              data: counts,
              backgroundColor: ['#2563eb', '#06b6d4', '#10b981', '#f59e0b', '#8b5cf6'],
              borderWidth: 2,
              borderColor: '#ffffff'
            }]
          },
          options: {
            responsive: true,
            plugins: {
              legend: { position: 'bottom' }
            }
          }
        });
      }

      // 2. Route Stop Distribution Chart
      const routeCanvas = document.getElementById('routeStopsChart');
      if (routeCanvas && data.route_stop_distribution) {
        const rLabels = data.route_stop_distribution.map(r => `Route ${r.route_number}`);
        const rCounts = data.route_stop_distribution.map(r => r.stop_count);

        routesChart = new Chart(routeCanvas, {
          type: 'bar',
          data: {
            labels: rLabels,
            datasets: [{
              label: 'Number of Stops',
              data: rCounts,
              backgroundColor: '#2563eb',
              borderRadius: 6
            }]
          },
          options: {
            responsive: true,
            scales: {
              y: { beginAtZero: true, ticks: { stepSize: 1 } }
            }
          }
        });
      }
    })
    .catch(err => console.error("Admin stats error:", err));
}

// -------------------------------------------------------------
// STOPS CRUD
// -------------------------------------------------------------
function saveStopForm(e) {
  e.preventDefault();
  const form = document.getElementById('addStopForm');
  const stopId = document.getElementById('editStopId').value;
  
  const payload = {
    stop_name: document.getElementById('stopNameInput').value.trim(),
    area: document.getElementById('stopAreaInput').value.trim(),
    latitude: parseFloat(document.getElementById('stopLatInput').value),
    longitude: parseFloat(document.getElementById('stopLonInput').value),
    facilities: document.getElementById('stopFacilitiesInput').value.trim()
  };

  const isEdit = !!stopId;
  const url = isEdit ? `/api/admin/stops/${stopId}` : '/api/admin/stops';
  const method = isEdit ? 'PUT' : 'POST';

  fetch(url, {
    method: method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      showToast(isEdit ? 'Stop updated successfully!' : 'Stop added successfully!', 'success');
      setTimeout(() => window.location.reload(), 700);
    } else {
      showToast(data.error || 'Failed to save stop.', 'danger');
    }
  })
  .catch(err => {
    console.error("Stop save error:", err);
    showToast('Network error while saving stop.', 'danger');
  });
}

function openEditStopModal(id, name, area, lat, lon, facilities) {
  document.getElementById('editStopId').value = id;
  document.getElementById('stopNameInput').value = name;
  document.getElementById('stopAreaInput').value = area;
  document.getElementById('stopLatInput').value = lat;
  document.getElementById('stopLonInput').value = lon;
  document.getElementById('stopFacilitiesInput').value = facilities;
  document.getElementById('stopModalTitle').textContent = 'Edit Bus Stop';

  const modal = new bootstrap.Modal(document.getElementById('stopModal'));
  modal.show();
}

function openAddStopModal() {
  document.getElementById('addStopForm').reset();
  document.getElementById('editStopId').value = '';
  document.getElementById('stopModalTitle').textContent = 'Add New Bus Stop';

  const modal = new bootstrap.Modal(document.getElementById('stopModal'));
  modal.show();
}

function deleteStop(id, name) {
  if (!confirm(`Are you sure you want to permanently delete stop "${name}"?`)) return;

  fetch(`/api/admin/stops/${id}`, { method: 'DELETE' })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        showToast('Stop deleted successfully.', 'success');
        setTimeout(() => window.location.reload(), 600);
      } else {
        showToast(data.error || 'Could not delete stop.', 'danger');
      }
    })
    .catch(err => showToast('Network error deleting stop.', 'danger'));
}

// -------------------------------------------------------------
// ROUTES CRUD
// -------------------------------------------------------------
function saveRouteForm(e) {
  e.preventDefault();
  const payload = {
    route_number: document.getElementById('routeNumberInput').value.trim(),
    route_name: document.getElementById('routeNameInput').value.trim(),
    start_stop_id: parseInt(document.getElementById('routeStartStopSelect').value),
    end_stop_id: parseInt(document.getElementById('routeEndStopSelect').value),
    estimated_duration: parseInt(document.getElementById('routeDurationInput').value),
    operating_start: document.getElementById('routeOpStartInput').value,
    operating_end: document.getElementById('routeOpEndInput').value,
    color_code: document.getElementById('routeColorInput').value
  };

  fetch('/api/admin/routes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      showToast('Route created successfully!', 'success');
      setTimeout(() => window.location.reload(), 700);
    } else {
      showToast(data.error || 'Failed to create route.', 'danger');
    }
  });
}

function deleteRoute(id, number) {
  if (!confirm(`Are you sure you want to delete Route ${number}?`)) return;

  fetch(`/api/admin/routes/${id}`, { method: 'DELETE' })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        showToast(`Route ${number} deleted.`, 'success');
        setTimeout(() => window.location.reload(), 600);
      } else {
        showToast(data.error || 'Could not delete route.', 'danger');
      }
    });
}

// -------------------------------------------------------------
// ANNOUNCEMENTS
// -------------------------------------------------------------
function saveAnnouncementForm(e) {
  e.preventDefault();
  const payload = {
    title: document.getElementById('annTitleInput').value.trim(),
    description: document.getElementById('annDescInput').value.trim(),
    route_id: document.getElementById('annRouteSelect').value || null
  };

  fetch('/api/admin/announcements', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      showToast('Announcement published successfully.', 'success');
      setTimeout(() => window.location.reload(), 700);
    } else {
      showToast(data.error || 'Failed to save announcement.', 'danger');
    }
  });
}

function deleteAnnouncement(id) {
  if (!confirm('Remove this announcement?')) return;

  fetch(`/api/admin/announcements/${id}`, { method: 'DELETE' })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        showToast('Announcement removed.', 'info');
        setTimeout(() => window.location.reload(), 600);
      }
    });
}

document.addEventListener('DOMContentLoaded', () => {
  initAdminCharts();

  const stopForm = document.getElementById('addStopForm');
  if (stopForm) stopForm.addEventListener('submit', saveStopForm);

  const routeForm = document.getElementById('addRouteForm');
  if (routeForm) routeForm.addEventListener('submit', saveRouteForm);

  const annForm = document.getElementById('addAnnouncementForm');
  if (annForm) annForm.addEventListener('submit', saveAnnouncementForm);
});
