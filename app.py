#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Apr 23 21:23:57 2026

@author: evgeni
"""

import sqlite3
import requests
from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

DATABASE = "database.db"

# =====================================================
# DATABASE SETUP
# =====================================================

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS lookups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT,
            device_name TEXT,
            owner TEXT,
            operating_system TEXT,
            notes TEXT,
            latitude REAL,
            longitude REAL,
            country TEXT,
            region TEXT,
            city TEXT,
            isp TEXT,
            timestamp TEXT
        )
        """
    )

    conn.commit()
    conn.close()

# =====================================================
# GEOLOCATION LOOKUP
# =====================================================

def geolocate_ip(ip_address):
    url = f"http://ip-api.com/json/{ip_address}"

    response = requests.get(url, timeout=10)
    data = response.json()

    if data.get("status") != "success":
        return None

    return {
        "lat": data.get("lat"),
        "lon": data.get("lon"),
        "country": data.get("country"),
        "region": data.get("regionName"),
        "city": data.get("city"),
        "isp": data.get("isp")
    }

# =====================================================
# SAVE RESULT
# =====================================================

def save_lookup(ip_address, device_name, owner, operating_system,
                notes, geo_data):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO lookups (
            ip_address,
            device_name,
            owner,
            operating_system,
            notes,
            latitude,
            longitude,
            country,
            region,
            city,
            isp,
            timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ip_address,
            device_name,
            owner,
            operating_system,
            notes,
            geo_data["lat"],
            geo_data["lon"],
            geo_data["country"],
            geo_data["region"],
            geo_data["city"],
            geo_data["isp"],
            datetime.utcnow().isoformat()
        )
    )

    conn.commit()
    conn.close()



# =====================================================
# ROUTES
# =====================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/lookup", methods=["POST"])
def lookup():
    data = request.json

    ip_address = data.get("ip")
    device_name = data.get("device_name")
    owner = data.get("owner")
    operating_system = data.get("operating_system")
    notes = data.get("notes")
    status = data.get("status", "unknown")

    if not ip_address:
        return jsonify({"error": "IP address required"}), 400

    geo_data = geolocate_ip(ip_address)

    if not geo_data:
        return jsonify({"error": "Could not locate IP"}), 404

    save_lookup(
        ip_address,
        device_name,
        owner,
        operating_system,
        notes,
        geo_data
    )

    return jsonify({
        "ip": ip_address,
        "device_name": device_name,
        "status": status,
        "owner": owner,
        "operating_system": operating_system,
        "notes": notes,
        "latitude": geo_data["lat"],
        "longitude": geo_data["lon"],
        "country": geo_data["country"],
        "region": geo_data["region"],
        "city": geo_data["city"],
        "isp": geo_data["isp"]
    })


@app.route("/history")
def history():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM lookups ORDER BY id DESC"
    )

    rows = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return jsonify(rows)

@app.route("/devices")
def devices():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM lookups
        ORDER BY id DESC
    """)

    devices = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return jsonify(devices)

# =====================================================
# STARTUP
# =====================================================

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)