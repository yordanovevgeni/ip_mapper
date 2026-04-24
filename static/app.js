const map = L.map('map').setView([20, 0], 2);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);


/*
Store all markers here
*/
const markers = {};


async function lookupIP() {

    const payload = {
        ip: document.getElementById('ip').value,
        device_name: document.getElementById('device_name').value,
        owner: document.getElementById('owner').value,
        operating_system: document.getElementById('operating_system').value,
        notes: document.getElementById('notes').value,
        status: document.getElementById('status').value
    };

    const response = await fetch('/lookup', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });

    const data = await response.json();

    if (data.error) {
        alert(data.error);
        return;
    }

    const lat = data.latitude;
    const lon = data.longitude;


    /*
    Create NEW marker every time
    */
    const status = data.status || 'unknown';

    let markerColor = 'yellow';

    if (status === 'trusted') {
        markerColor = 'green';
    }
    else if (status === 'suspicious') {
        markerColor = 'red';
    }
    else if (status === 'unknown') {
        markerColor = 'yellow';
    }


    /*
    Custom colored marker
    */
    const customIcon = L.divIcon({
        className: '',
        html: `
            <div style="
                background:${markerColor};
                width:20px;
                height:20px;
                border-radius:50%;
                border:2px solid white;
                box-shadow:0 0 5px black;
            "></div>
        `,
        iconSize: [20, 20]
    });


    const marker = L.marker([lat, lon], {
        icon: customIcon
    }).addTo(map);


    /*
    Save marker in array
    */
    markers.push(marker);


    /*
    Popup
    */
    marker.bindPopup(`
        <b>${data.device_name || 'Unknown Device'}</b><br>
        IP: ${data.ip}<br>
        ${data.city}, ${data.region}<br>
        ${data.country}<br>
        ISP: ${data.isp}<br>
        Owner: ${data.owner || 'N/A'}<br>
        OS: ${data.operating_system || 'N/A'}
    `);


    /*
    Move map to latest marker
    */
    map.setView([lat, lon], 10);


    /*
    Show results in sidebar
    */
    document.getElementById('result').innerHTML = `
        <h3>Location Result</h3>
        <p><b>IP:</b> ${data.ip}</p>
        <p><b>Country:</b> ${data.country}</p>
        <p><b>Region:</b> ${data.region}</p>
        <p><b>City:</b> ${data.city}</p>
        <p><b>ISP:</b> ${data.isp}</p>
        <p><b>Total Markers:</b> ${markers.length}</p>
    `;
}

async function refreshDevices() {

    const response = await fetch('/devices');

    const devices = await response.json();


    devices.forEach(device => {

        const lat = device.latitude;
        const lon = device.longitude;

        const ip = device.ip_address;


        /*
        Skip invalid coordinates
        */
        if (!lat || !lon) {
            return;
        }


        /*
        If marker already exists,
        update it instead of creating new one
        */
        if (markers[ip]) {

            markers[ip].setLatLng([lat, lon]);

        } else {

            /*
            Create new marker
            */
            const marker = L.marker([lat, lon]).addTo(map);

            marker.bindPopup(`
                <b>${device.device_name || 'Unknown Device'}</b><br>
                IP: ${device.ip_address}<br>
                ${device.city}, ${device.region}<br>
                ${device.country}<br>
                ISP: ${device.isp}
            `);

            markers[ip] = marker;
        }

    });

}

/*
Refresh every 5 seconds
*/
setInterval(refreshDevices, 5000);


/*
Initial load
*/
refreshDevices();