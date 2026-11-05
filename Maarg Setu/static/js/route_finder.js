/**
 * MAARGSETU - Smart Route Finder & Leaflet Map Integration
 */

let routeMap = null;
let currentMapLayers = [];
let cachedStops = [];
let activeRouteData = null;

// Initialize Leaflet Map
function initRouteMap() {
  const mapElement = document.getElementById('routeMap');
  if (!mapElement) return;

  const defaultCenter = [30.9010, 75.8450]; // Ludhiana Center
  routeMap = L.map('routeMap', {
    zoomControl: true,
    scrollWheelZoom: true
  }).setView(defaultCenter, 13);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | MAARGSETU'
  }).addTo(routeMap);

  // Load all stops to plot initial light markers
  fetch('/api/stops')
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        cachedStops = data.stops;
        setupAutocomplete('sourceInput', 'sourceDropdown');
        setupAutocomplete('destinationInput', 'destinationDropdown');
        plotInitialStops(data.stops);
      }
    })
    .catch(err => console.error("Error loading stops:", err));
}

function clearMapLayers() {
  if (!routeMap) return;
  currentMapLayers.forEach(layer => routeMap.removeLayer(layer));
  currentMapLayers = [];
}

function plotInitialStops(stops) {
  stops.forEach(st => {
    const marker = L.circleMarker([st.latitude, st.longitude], {
      radius: 6,
      fillColor: '#3b82f6',
      color: '#ffffff',
      weight: 2,
      opacity: 0.9,
      fillOpacity: 0.8
    });

    marker.bindPopup(`
      <div style="font-family: inherit; min-width: 180px;">
        <strong style="color: #0f172a; font-size: 14px;">${st.stop_name}</strong>
        <div style="color: #64748b; font-size: 12px; margin-bottom: 4px;">Area: ${st.area}</div>
        <div style="font-size: 11px; background: #eff6ff; padding: 4px 6px; border-radius: 4px; color: #1e40af;">
          ${st.facilities || 'Standard Shelter'}
        </div>
        <div class="mt-2 d-flex gap-1">
          <button class="btn btn-xs btn-outline-primary" style="font-size: 11px; padding: 2px 6px;" onclick="selectStopAs('source', '${st.stop_name}')">Set as Start</button>
          <button class="btn btn-xs btn-outline-danger" style="font-size: 11px; padding: 2px 6px;" onclick="selectStopAs('destination', '${st.stop_name}')">Set as Destination</button>
        </div>
      </div>
    `);
    marker.addTo(routeMap);
    currentMapLayers.push(marker);
  });
}

function selectStopAs(target, stopName) {
  if (target === 'source') {
    const input = document.getElementById('sourceInput');
    if (input) input.value = stopName;
  } else {
    const input = document.getElementById('destinationInput');
    if (input) input.value = stopName;
  }
}

// -------------------------------------------------------------
// AUTOCOMPLETE SETUP
// -------------------------------------------------------------
function setupAutocomplete(inputId, dropdownId) {
  const input = document.getElementById(inputId);
  const dropdown = document.getElementById(dropdownId);
  if (!input || !dropdown) return;

  input.addEventListener('input', function() {
    const query = this.value.trim().toLowerCase();
    dropdown.innerHTML = '';

    if (query.length < 1) {
      dropdown.style.display = 'none';
      return;
    }

    const matches = cachedStops.filter(s => 
      s.stop_name.toLowerCase().includes(query) || 
      s.area.toLowerCase().includes(query)
    ).slice(0, 7);

    if (matches.length === 0) {
      dropdown.style.display = 'none';
      return;
    }

    matches.forEach(item => {
      const div = document.createElement('div');
      div.className = 'autocomplete-item';
      div.innerHTML = `
        <i class="bi bi-geo-alt text-primary"></i>
        <div>
          <div class="stop-name">${item.stop_name}</div>
          <div class="stop-area">${item.area}</div>
        </div>
      `;
      div.addEventListener('click', () => {
        input.value = item.stop_name;
        dropdown.style.display = 'none';
      });
      dropdown.appendChild(div);
    });

    dropdown.style.display = 'block';
  });

  document.addEventListener('click', function(e) {
    if (!input.contains(e.target) && !dropdown.contains(e.target)) {
      dropdown.style.display = 'none';
    }
  });
}

// -------------------------------------------------------------
// SEARCH ROUTES API CALL & RENDERING
// -------------------------------------------------------------
function searchRoutes() {
  const sourceInput = document.getElementById('sourceInput');
  const destinationInput = document.getElementById('destinationInput');
  const departureInput = document.getElementById('departureTimeInput');
  const preferenceInput = document.getElementById('preferenceSelect');
  const resultsContainer = document.getElementById('routeResultsContainer');

  if (!sourceInput || !destinationInput) return;

  const source = sourceInput.value.trim();
  const destination = destinationInput.value.trim();
  const departureTime = departureInput ? departureInput.value : '08:30';
  const preference = preferenceInput ? preferenceInput.value : 'recommended';

  if (!source || !destination) {
    showToast('Please specify both Starting Location and Destination.', 'warning');
    return;
  }

  // Show loading UI
  if (resultsContainer) {
    resultsContainer.innerHTML = `
      <div class="text-center py-5">
        <div class="spinner-border text-primary" role="status" style="width: 3rem; height: 3rem;">
          <span class="visually-hidden">Loading...</span>
        </div>
        <h5 class="mt-3 text-navy">Finding Optimal Transit Routes...</h5>
        <p class="text-muted">Evaluating direct lines, transfer hubs, and frequencies in Ludhiana network</p>
      </div>
    `;
  }

  fetch('/api/search-routes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      source: source,
      destination: destination,
      departure_time: departureTime,
      preference: preference
    })
  })
  .then(res => res.json())
  .then(data => {
    if (!data.success) {
      if (resultsContainer) {
        resultsContainer.innerHTML = `
          <div class="alert alert-warning border-0 shadow-sm rounded-4 p-4 text-center">
            <i class="bi bi-exclamation-triangle-fill fs-1 text-warning mb-2 d-block"></i>
            <h5 class="fw-bold">No Routes Found</h5>
            <p class="mb-2">${data.message || 'We could not connect the selected stops in the sample network.'}</p>
            <small class="text-muted">Tip: Try selecting from suggested stops like 'Ludhiana Junction Railway Station', 'Clock Tower', or 'Aarti Chowk'.</small>
          </div>
        `;
      }
      return;
    }

    renderRouteResults(data);
  })
  .catch(err => {
    console.error("Search error:", err);
    if (resultsContainer) {
      resultsContainer.innerHTML = `
        <div class="alert alert-danger rounded-4 p-4 text-center">
          <h5>Error Fetching Routes</h5>
          <p>Please check your connection and try again.</p>
        </div>
      `;
    }
  });
}

function renderRouteResults(data) {
  const container = document.getElementById('routeResultsContainer');
  if (!container) return;

  const routes = data.routes;
  if (!routes || routes.length === 0) {
    container.innerHTML = `<div class="alert alert-info">No candidate routes found.</div>`;
    return;
  }

  let html = `
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h5 class="fw-bold mb-0">
        Found ${routes.length} Journey Option${routes.length > 1 ? 's' : ''}
      </h5>
      <span class="badge bg-light text-dark border">
        ${data.source.name} ➔ ${data.destination.name}
      </span>
    </div>
  `;

  routes.forEach((route, index) => {
    const isFirst = index === 0;
    const badgeClass = route.badge_class || 'bg-primary';
    const categoryTitle = route.category_title || 'Option ' + (index + 1);

    html += `
      <div class="route-option-card ${isFirst ? 'active-route' : ''}" id="routeCard_${index}" onclick="selectRouteOption(${index})">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <span class="badge ${badgeClass} route-badge">
            <i class="bi bi-stars me-1"></i>${categoryTitle}
          </span>
          <span class="fw-bold text-success fs-5">₹${route.total_fare}</span>
        </div>

        <h6 class="fw-bold text-navy mb-1">${route.route_summary}</h6>
        <div class="text-muted small mb-3">${route.reason || ''}</div>

        <div class="d-flex flex-wrap gap-2 mb-3">
          <span class="metric-pill">
            <i class="bi bi-clock-fill text-primary"></i> ~${route.total_duration} mins
          </span>
          <span class="metric-pill">
            <i class="bi bi-arrow-left-right text-warning"></i> ${route.transfer_text}
          </span>
          <span class="metric-pill">
            <i class="bi bi-geo-alt-fill text-danger"></i> ${route.total_stops} stops (${route.total_distance} km)
          </span>
          ${route.accessible ? `
            <span class="metric-pill text-success bg-success-subtle">
              <i class="bi bi-person-wheelchair"></i> Wheelchair Accessible
            </span>
          ` : ''}
        </div>

        <div class="d-flex justify-content-between align-items-center pt-2 border-top">
          <span class="small text-muted">
            <i class="bi bi-calendar3 me-1"></i> Next Bus: <strong>${route.first_departure}</strong>
          </span>
          <div class="d-flex gap-2">
            <button class="btn btn-sm btn-outline-secondary" onclick="event.stopPropagation(); saveFavouriteRoute('${route.primary_route_number}')">
              <i class="bi bi-bookmark-plus"></i> Save
            </button>
            <button class="btn btn-sm btn-primary" onclick="event.stopPropagation(); selectRouteOption(${index})">
              Details <i class="bi bi-chevron-right ms-1"></i>
            </button>
          </div>
        </div>

        <!-- Hidden Step-by-Step Instructions block (shown when active) -->
        <div class="route-instructions-block mt-3 pt-3 border-top ${isFirst ? '' : 'd-none'}" id="instructions_${index}">
          <h6 class="fw-bold small text-uppercase text-muted mb-2">Journey Directions:</h6>
          <div class="timeline-stepper">
            ${route.instructions.map(inst => `
              <div class="timeline-step ${inst.type}">
                <div class="timeline-step-icon">
                  <i class="bi bi-${inst.icon || 'circle-fill'}"></i>
                </div>
                <div class="timeline-step-content">
                  <div class="fw-bold text-navy small">${inst.title}</div>
                  <div class="text-muted small">${inst.detail}</div>
                  ${inst.intermediate_stops && inst.intermediate_stops.length > 0 ? `
                    <div class="mt-1">
                      <span class="badge bg-light text-muted border small" style="cursor: pointer;" onclick="this.nextElementSibling.classList.toggle('d-none')">
                        View ${inst.intermediate_stops.length} intermediate stops <i class="bi bi-caret-down-fill"></i>
                      </span>
                      <ul class="d-none small text-muted ps-3 mt-1 mb-0">
                        ${inst.intermediate_stops.map(s => `<li>${s}</li>`).join('')}
                      </ul>
                    </div>
                  ` : ''}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  });

  container.innerHTML = html;

  // Cache current route options and plot the first one on the map
  window.lastSearchResults = routes;
  selectRouteOption(0);
}

function selectRouteOption(index) {
  if (!window.lastSearchResults || !window.lastSearchResults[index]) return;

  const selectedRoute = window.lastSearchResults[index];
  activeRouteData = selectedRoute;

  // Toggle active card CSS
  document.querySelectorAll('.route-option-card').forEach((card, i) => {
    if (i === index) {
      card.classList.add('active-route');
    } else {
      card.classList.remove('active-route');
    }
  });

  // Toggle instructions block
  document.querySelectorAll('.route-instructions-block').forEach((block, i) => {
    if (i === index) {
      block.classList.remove('d-none');
    } else {
      block.classList.add('d-none');
    }
  });

  // Render on Leaflet Map
  drawRouteOnMap(selectedRoute);
}

function drawRouteOnMap(route) {
  if (!routeMap) return;
  clearMapLayers();

  const coords = route.coordinates;
  if (!coords || coords.length === 0) return;

  // Draw Polylines for each leg with its route color
  route.legs.forEach(leg => {
    const legCoords = leg.stops.map(s => [s.lat, s.lon]);
    const polyline = L.polyline(legCoords, {
      color: leg.color_code || '#2563eb',
      weight: 6,
      opacity: 0.85,
      lineCap: 'round',
      lineJoin: 'round',
      dashArray: null
    }).addTo(routeMap);

    polyline.bindTooltip(`Route ${leg.route_number}: ${leg.route_name}`, { sticky: true });
    currentMapLayers.push(polyline);
  });

  // 1. Source Marker (Green Pin)
  const sourceStop = route.source_stop;
  const sourceIcon = L.divIcon({
    className: 'custom-map-pin pin-source',
    html: '<i class="bi bi-geo-alt-fill"></i>',
    iconSize: [32, 32],
    iconAnchor: [16, 16]
  });
  const sourceMarker = L.marker([sourceStop.lat, sourceStop.lon], { icon: sourceIcon })
    .bindPopup(`<strong>Origin: ${sourceStop.name}</strong><br><small>${sourceStop.area}</small>`)
    .addTo(routeMap);
  currentMapLayers.push(sourceMarker);

  // 2. Destination Marker (Red Pin)
  const destStop = route.destination_stop;
  const destIcon = L.divIcon({
    className: 'custom-map-pin pin-dest',
    html: '<i class="bi bi-flag-fill"></i>',
    iconSize: [32, 32],
    iconAnchor: [16, 16]
  });
  const destMarker = L.marker([destStop.lat, destStop.lon], { icon: destIcon })
    .bindPopup(`<strong>Destination: ${destStop.name}</strong><br><small>${destStop.area}</small>`)
    .addTo(routeMap);
  currentMapLayers.push(destMarker);

  // 3. Transfer Stop Markers (Amber Badge)
  if (route.transfer_stops && route.transfer_stops.length > 0) {
    route.transfer_stops.forEach(tStop => {
      const transferIcon = L.divIcon({
        className: 'custom-map-pin pin-transfer',
        html: '<i class="bi bi-arrow-left-right"></i>',
        iconSize: [30, 30],
        iconAnchor: [15, 15]
      });
      const tMarker = L.marker([tStop.lat, tStop.lon], { icon: transferIcon })
        .bindPopup(`<strong>Interchange: ${tStop.name}</strong><br><small>Transfer buses here</small>`)
        .addTo(routeMap);
      currentMapLayers.push(tMarker);
    });
  }

  // 4. Intermediate Stops (small dots)
  route.stops.forEach((st, idx) => {
    // Skip if it's the start, dest, or transfer stop to keep map clean
    const isSpecial = (idx === 0) || (idx === route.stops.length - 1);
    if (!isSpecial) {
      const dot = L.circleMarker([st.lat, st.lon], {
        radius: 4,
        fillColor: '#ffffff',
        color: '#2563eb',
        weight: 2,
        fillOpacity: 1
      }).bindPopup(`<strong>${st.name}</strong><br><small>${st.area}</small>`);
      dot.addTo(routeMap);
      currentMapLayers.push(dot);
    }
  });

  // Fit bounds to fit the route with smooth animation
  const bounds = L.latLngBounds(coords);
  routeMap.fitBounds(bounds, { padding: [50, 50], maxZoom: 15 });
}

// -------------------------------------------------------------
// SAVE FAVOURITE
// -------------------------------------------------------------
function saveFavouriteRoute(routeNumber) {
  fetch('/api/routes')
    .then(res => res.json())
    .then(data => {
      const targetRoute = data.routes.find(r => r.route_number === routeNumber);
      if (!targetRoute) {
        showToast('Route could not be identified.', 'danger');
        return;
      }

      fetch('/api/favourites', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ route_id: targetRoute.id })
      })
      .then(res => {
        if (res.status === 401) {
          showToast('Please log in to save favourite routes.', 'warning');
          return;
        }
        return res.json();
      })
      .then(result => {
        if (result && result.message) {
          showToast(result.message, 'success');
        }
      })
      .catch(err => console.error("Favourite error:", err));
    });
}

// -------------------------------------------------------------
// SWAP & CURRENT LOCATION UTILS
// -------------------------------------------------------------
function swapLocations() {
  const src = document.getElementById('sourceInput');
  const dst = document.getElementById('destinationInput');
  if (src && dst) {
    const temp = src.value;
    src.value = dst.value;
    dst.value = temp;
    showToast('Locations swapped', 'info');
  }
}

function useCurrentLocationForSource() {
  showToast('Detecting current GPS location...', 'info');
  getCurrentUserLocation(
    (coords) => {
      // Find closest bus stop in cachedStops
      if (!cachedStops || cachedStops.length === 0) {
        const src = document.getElementById('sourceInput');
        if (src) src.value = `Current Location (${coords.latitude.toFixed(4)}, ${coords.longitude.toFixed(4)})`;
        return;
      }

      let closestStop = cachedStops[0];
      let minDistance = 999999;

      cachedStops.forEach(st => {
        const d = Math.hypot(st.latitude - coords.latitude, st.longitude - coords.longitude);
        if (d < minDistance) {
          minDistance = d;
          closestStop = st;
        }
      });

      const src = document.getElementById('sourceInput');
      if (src) {
        src.value = closestStop.stop_name;
        showToast(`Located nearest stop: ${closestStop.stop_name}`, 'success');
      }

      // Add a pulse user location marker on the map
      if (routeMap) {
        const userLocIcon = L.divIcon({
          className: 'pulse-location-marker',
          iconSize: [18, 18],
          iconAnchor: [9, 9]
        });
        L.marker([coords.latitude, coords.longitude], { icon: userLocIcon })
          .bindPopup("<strong>You are here</strong>")
          .addTo(routeMap);
        routeMap.setView([coords.latitude, coords.longitude], 14);
      }
    },
    (errMsg) => {
      showToast(errMsg, 'warning');
    }
  );
}

// Event Bindings
document.addEventListener('DOMContentLoaded', () => {
  initRouteMap();

  const swapBtn = document.getElementById('btnSwapLocations');
  if (swapBtn) swapBtn.addEventListener('click', swapLocations);

  const locBtn = document.getElementById('btnUseLocation');
  if (locBtn) locBtn.addEventListener('click', useCurrentLocationForSource);

  const searchForm = document.getElementById('routeSearchForm');
  if (searchForm) {
    searchForm.addEventListener('submit', (e) => {
      e.preventDefault();
      searchRoutes();
    });
  }

  // If URL params exist, trigger automatic search
  const urlParams = new URLSearchParams(window.location.search);
  const fromParam = urlParams.get('from');
  const toParam = urlParams.get('to');
  if (fromParam && toParam) {
    setTimeout(() => {
      searchRoutes();
    }, 400);
  }
});
