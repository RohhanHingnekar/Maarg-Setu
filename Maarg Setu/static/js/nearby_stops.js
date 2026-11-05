/**
 * MAARGSETU - Nearby Bus Stops & Geolocation Map
 */

let nearbyMap = null;
let nearbyMarkers = [];
let userLocationCircle = null;
let currentCenter = [30.9010, 75.8450]; // Ludhiana Default

function initNearbyMap() {
  const mapEl = document.getElementById('nearbyMap');
  if (!mapEl) return;

  nearbyMap = L.map('nearbyMap', {
    zoomControl: true
  }).setView(currentCenter, 13);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors | MAARGSETU'
  }).addTo(nearbyMap);

  // Load all initial stops
  loadStopsNearby(currentCenter[0], currentCenter[1], 8.0);
}

function clearNearbyMarkers() {
  if (!nearbyMap) return;
  nearbyMarkers.forEach(m => nearbyMap.removeLayer(m));
  nearbyMarkers = [];
}

function loadStopsNearby(lat, lon, radiusKm = 5.0) {
  const listContainer = document.getElementById('nearbyStopsList');
  if (listContainer) {
    listContainer.innerHTML = `
      <div class="text-center py-5">
        <div class="spinner-border text-primary" role="status"></div>
        <p class="text-muted mt-2">Finding bus stops within ${radiusKm} km...</p>
      </div>
    `;
  }

  fetch(`/api/stops/nearby?lat=${lat}&lon=${lon}&radius_km=${radiusKm}`)
    .then(res => res.json())
    .then(data => {
      clearNearbyMarkers();

      if (userLocationCircle) {
        nearbyMap.removeLayer(userLocationCircle);
      }

      // Draw Radius Circle
      userLocationCircle = L.circle([lat, lon], {
        radius: radiusKm * 1000,
        color: '#0284c7',
        fillColor: '#38bdf8',
        fillOpacity: 0.1,
        weight: 1.5,
        dashArray: '4, 4'
      }).addTo(nearbyMap);

      // Draw user position marker
      const userMarker = L.divIcon({
        className: 'pulse-location-marker',
        iconSize: [18, 18],
        iconAnchor: [9, 9]
      });
      const uMarker = L.marker([lat, lon], { icon: userMarker })
        .bindPopup("<strong>Your Selected Search Center</strong>")
        .addTo(nearbyMap);
      nearbyMarkers.push(uMarker);

      if (!data.success || data.stops.length === 0) {
        if (listContainer) {
          listContainer.innerHTML = `
            <div class="alert alert-info rounded-4 text-center p-4">
              <i class="bi bi-info-circle fs-2 text-primary mb-2 d-block"></i>
              <h6>No stops found within ${radiusKm} km.</h6>
              <p class="small text-muted mb-0">Try expanding the search radius or selecting a different city area.</p>
            </div>
          `;
        }
        nearbyMap.setView([lat, lon], 12);
        return;
      }

      renderNearbyStopsList(data.stops);
      plotNearbyMarkers(data.stops);
    })
    .catch(err => {
      console.error("Nearby load error:", err);
      if (listContainer) {
        listContainer.innerHTML = `<div class="alert alert-danger">Error loading stops.</div>`;
      }
    });
}

function plotNearbyMarkers(stops) {
  const bounds = [];
  stops.forEach(st => {
    bounds.push([st.latitude, st.longitude]);

    const stopIcon = L.divIcon({
      className: 'custom-map-pin pin-stop',
      html: '<i class="bi bi-bus-front-fill"></i>',
      iconSize: [26, 26],
      iconAnchor: [13, 13]
    });

    const marker = L.marker([st.latitude, st.longitude], { icon: stopIcon });
    
    // Build routes badges
    const routesHtml = (st.serving_routes || []).map(r => `
      <span class="badge" style="background-color: ${r.color_code || '#2563eb'}; font-size: 10px; margin-right: 2px;">
        ${r.route_number}
      </span>
    `).join('') || '<span class="text-muted small">Local transit</span>';

    marker.bindPopup(`
      <div style="font-family: inherit; min-width: 190px;">
        <strong style="color: #0f172a; font-size: 14px;">${st.stop_name}</strong>
        <div style="color: #64748b; font-size: 12px; margin-bottom: 4px;">${st.area} (${st.distance_km} km away)</div>
        <div style="margin-bottom: 6px;">${routesHtml}</div>
        <a href="/find-routes?from=${encodeURIComponent(st.stop_name)}" class="btn btn-sm btn-primary w-100" style="font-size: 11px; padding: 3px;">
          Plan Journey From Here
        </a>
      </div>
    `);

    marker.addTo(nearbyMap);
    nearbyMarkers.push(marker);
  });

  if (bounds.length > 0) {
    nearbyMap.fitBounds(bounds, { padding: [40, 40] });
  }
}

function renderNearbyStopsList(stops) {
  const container = document.getElementById('nearbyStopsList');
  if (!container) return;

  let html = `
    <div class="mb-3 d-flex justify-content-between align-items-center">
      <h6 class="fw-bold mb-0">${stops.length} Bus Stops Found Nearby</h6>
      <small class="text-muted">Sorted by proximity</small>
    </div>
  `;

  stops.forEach(st => {
    const facilities = (st.facilities || '').split(',').map(f => f.trim()).filter(Boolean);
    const routes = st.serving_routes || [];

    html += `
      <div class="custom-card mb-3 p-3 stop-item-card" onclick="focusOnStop(${st.latitude}, ${st.longitude}, '${escapeHtml(st.stop_name)}')">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <div>
            <h6 class="fw-bold text-navy mb-0">${st.stop_name}</h6>
            <div class="small text-muted"><i class="bi bi-geo-alt"></i> ${st.area}</div>
          </div>
          <span class="badge bg-primary-subtle text-primary fw-bold px-2 py-1">
            ${st.distance_km} km
          </span>
        </div>

        <div class="mb-2">
          <span class="small text-muted me-1">Passing Routes:</span>
          ${routes.length > 0 ? routes.map(r => `
            <span class="badge text-white me-1" style="background-color: ${r.color_code || '#2563eb'};">
              ${r.route_number}
            </span>
          `).join('') : '<span class="small text-muted">No scheduled routes</span>'}
        </div>

        ${facilities.length > 0 ? `
          <div class="d-flex flex-wrap gap-1 mb-2">
            ${facilities.map(f => `
              <span class="badge bg-light text-secondary border small" style="font-size: 10px;">
                ${f.includes('Wheelchair') ? '<i class="bi bi-person-wheelchair text-success me-1"></i>' : ''}
                ${f}
              </span>
            `).join('')}
          </div>
        ` : ''}

        <div class="d-flex justify-content-between align-items-center pt-2 border-top">
          <button class="btn btn-xs btn-outline-secondary" onclick="event.stopPropagation(); focusOnStop(${st.latitude}, ${st.longitude})">
            <i class="bi bi-pin-map"></i> View on Map
          </button>
          <a href="/find-routes?from=${encodeURIComponent(st.stop_name)}" class="btn btn-xs btn-primary" onclick="event.stopPropagation();">
            Plan Journey <i class="bi bi-arrow-right"></i>
          </a>
        </div>
      </div>
    `;
  });

  container.innerHTML = html;
}

function focusOnStop(lat, lon, name = '') {
  if (nearbyMap) {
    nearbyMap.setView([lat, lon], 16, { animate: true });
    // Open popup for corresponding marker
    nearbyMarkers.forEach(m => {
      if (m.getLatLng && Math.abs(m.getLatLng().lat - lat) < 0.0001 && Math.abs(m.getLatLng().lng - lon) < 0.0001) {
        m.openPopup();
      }
    });
  }
}

function escapeHtml(str) {
  return str.replace(/'/g, "\\'");
}

// Event Bindings
document.addEventListener('DOMContentLoaded', () => {
  initNearbyMap();

  // Geolocation trigger button
  const geoBtn = document.getElementById('btnDetectNearbyGPS');
  if (geoBtn) {
    geoBtn.addEventListener('click', () => {
      showToast('Requesting GPS location from browser...', 'info');
      getCurrentUserLocation(
        (pos) => {
          currentCenter = [pos.latitude, pos.longitude];
          showToast('GPS coordinates acquired! Refreshing stops...', 'success');
          const radiusInput = document.getElementById('nearbyRadiusSelect');
          const radius = radiusInput ? parseFloat(radiusInput.value) : 5.0;
          loadStopsNearby(pos.latitude, pos.longitude, radius);
        },
        (err) => {
          showToast(`${err} Using manual area selection instead.`, 'warning');
        }
      );
    });
  }

  // Radius change selector
  const radiusSelect = document.getElementById('nearbyRadiusSelect');
  if (radiusSelect) {
    radiusSelect.addEventListener('change', function() {
      loadStopsNearby(currentCenter[0], currentCenter[1], parseFloat(this.value));
    });
  }

  // Area fallback filter
  const areaSelect = document.getElementById('nearbyAreaFilter');
  if (areaSelect) {
    areaSelect.addEventListener('change', function() {
      const area = this.value;
      if (!area) return;

      // Find first stop matching this area
      fetch(`/api/stops?area=${encodeURIComponent(area)}`)
        .then(res => res.json())
        .then(data => {
          if (data.success && data.stops.length > 0) {
            const first = data.stops[0];
            currentCenter = [first.latitude, first.longitude];
            const radius = radiusSelect ? parseFloat(radiusSelect.value) : 5.0;
            loadStopsNearby(first.latitude, first.longitude, radius);
            showToast(`Centered map on ${area}`, 'info');
          }
        });
    });
  }
});
