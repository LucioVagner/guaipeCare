const button = document.getElementById("abrir-mapa");
button.addEventListener("click", () => {
    if (!window.L) {
        button.textContent = "Mapa indisponível; consulte os registros abaixo.";
        return;
    }
    const points = JSON.parse(document.getElementById("pontos").textContent);
    const container = document.getElementById("mapa");
    container.hidden = false;
    const map = L.map(container);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a>",
        maxZoom: 19
    }).addTo(map);
    const markers = points.map(p => {
        const marker = L.marker([p.latitude, p.longitude]).addTo(map);
        const label = document.createElement("span");
        label.textContent = p.horario;
        marker.bindPopup(label);
        return marker;
    });
    map.fitBounds(L.featureGroup(markers).getBounds(), {padding: [20, 20], maxZoom: 15});
    button.disabled = true;
});
