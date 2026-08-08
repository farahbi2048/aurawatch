import { useCallback, useEffect, useMemo, useState } from "react";
import { StationList } from "./components/StationList";
import { StationMap } from "./components/StationMap";
import { StatusBadge } from "./components/StatusBadge";
import { TrendChart } from "./components/TrendChart";
import { demoReadings, demoStations } from "./data/demoStations";
import { api } from "./lib/api";
import { distanceKm, nearestStation } from "./lib/geo";
import type { ConnectionState, DataMode, Observation, StationSummary } from "./types";

function qualityClass(category: string) {
  return `quality-${category.toLowerCase().replaceAll(" ", "-")}`;
}

export default function App() {
  const [stations, setStations] = useState<StationSummary[]>(demoStations);
  const [selectedCode, setSelectedCode] = useState("HT");
  const [connection, setConnection] = useState<ConnectionState>("connecting");
  const [mode, setMode] = useState<DataMode>("demo");
  const [readings, setReadings] = useState<Observation[]>(() => demoReadings(demoStations[27]));
  const [message, setMessage] = useState("Demo loaded instantly. Waking the live service in the background.");
  const [liveLoading, setLiveLoading] = useState(false);

  const selected = useMemo(
    () => stations.find((station) => station.code === selectedCode) ?? stations[0],
    [selectedCode, stations],
  );

  const connect = useCallback(async () => {
    try {
      await api.health();
      const remoteStations = await api.stations();
      setStations(remoteStations);
      setConnection("ready");
      setMode(remoteStations.some((station) => station.data_mode === "live") ? "live" : "demo");
      setMessage("Backend connected. Demo mode remains clearly separated from live EPA observations.");
    } catch {
      setConnection("offline");
      setMessage("Live service is sleeping or unavailable. The complete interactive demo remains active.");
    }
  }, []);

  useEffect(() => {
    void connect();
  }, [connect]);

  useEffect(() => {
    if (!selected) return;
    if (connection !== "ready") {
      setReadings(demoReadings(selected));
      return;
    }
    api
      .readings(selected.code)
      .then((response) => setReadings(response.readings))
      .catch(() => setReadings(demoReadings(selected)));
  }, [connection, selected]);

  async function loadLiveData() {
    setLiveLoading(true);
    setMessage("Requesting the latest indicative BLANkET observations from EPA Tasmania…");
    try {
      await api.ingestLive();
      const remoteStations = await api.stations();
      setStations(remoteStations);
      setMode("live");
      setConnection("ready");
      setMessage("Live EPA observations loaded. Health categories are calculated from available stored samples.");
    } catch {
      setMessage("EPA refresh was unavailable. No problem—the labelled demonstration remains usable.");
    } finally {
      setLiveLoading(false);
    }
  }

  async function triggerDemo() {
    const targetCode = selected?.code ?? "HT";
    if (connection === "ready") {
      try {
        await api.injectAnomaly(targetCode);
        const remoteStations = await api.stations();
        setStations(remoteStations.map((station) => ({ ...station, data_mode: "demo" })));
      } catch {
        // Fall through to the deterministic client-side demonstration.
      }
    }
    setMode("demo");
    setStations((current) =>
      current.map((station) =>
        station.code === targetCode
          ? {
              ...station,
              rolling_hour_pm25: 49.3,
              health_category: "Poor",
              anomaly_score: 8.2,
              is_anomalous: true,
              alert_active: true,
              trend: "rising",
              data_mode: "demo",
              latest_observation: {
                observed_at: new Date().toISOString(),
                pm25: 67,
                pm10: 73,
                is_demo: 1,
                source: "AuraWatch simulated anomaly injection",
              },
            }
          : station,
      ),
    );
    setMessage(`Simulated three-reading PM2.5 event activated at ${selected?.name}. This is not live data.`);
  }

  function useMyLocation() {
    if (!navigator.geolocation) {
      setMessage("This browser does not support location services.");
      return;
    }
    setMessage("Requesting location permission…");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        const nearest = nearestStation(stations, coords.latitude, coords.longitude);
        const distance = distanceKm(coords.latitude, coords.longitude, nearest.latitude, nearest.longitude);
        setSelectedCode(nearest.code);
        setMessage(`${nearest.name} is the nearest station, approximately ${distance.toFixed(1)} km away.`);
      },
      () => setMessage("Location permission was not granted. You can still select any station."),
      { enableHighAccuracy: false, timeout: 8000 },
    );
  }

  if (!selected) return null;
  const latest = selected.latest_observation;

  return (
    <div className="app-shell">
      <header className="site-header">
        <a href="#top" className="brand" aria-label="AuraWatch home">
          <span className="brand-mark"><i /><i /><i /></span>
          <span>AuraWatch</span>
        </a>
        <nav>
          <a href="#network">Network</a>
          <a href="#intelligence">Intelligence</a>
          <a href="#about">About</a>
        </nav>
        <StatusBadge connection={connection} mode={mode} />
      </header>

      <main id="top">
        <section className="hero">
          <div className="hero-copy">
            <p className="eyebrow">Tasmania breathes here</p>
            <h1>Air quality,<br /><em>made understandable.</em></h1>
            <p className="hero-text">
              AuraWatch turns Tasmania's indicative monitoring data into clear health context and
              pattern-aware environmental intelligence.
            </p>
            <div className="hero-actions">
              <button className="button button-primary" onClick={useMyLocation}>Find my nearest station</button>
              <button className="button button-quiet" onClick={triggerDemo}>Simulate an event</button>
            </div>
          </div>
          <div className={`hero-reading ${selected.alert_active ? "hero-alert" : ""}`}>
            <div className="reading-topline">
              <span>{selected.name}</span>
              <span className={`quality-pill ${qualityClass(selected.health_category)}`}>
                {selected.health_category}
              </span>
            </div>
            <div className="reading-value">
              <strong>{latest?.pm25?.toFixed(0) ?? "—"}</strong>
              <span>µg/m³<br /><small>PM2.5</small></span>
            </div>
            <div className="reading-meta">
              <span><small>Pattern</small>{selected.is_anomalous ? "Unusual" : "Expected"}</span>
              <span><small>Trend</small>{selected.trend}</span>
              <span><small>Source</small>Not determined</span>
            </div>
          </div>
        </section>

        <div className="system-message">
          <span className={`message-icon ${mode === "live" ? "message-live" : ""}`} />
          <p>{message}</p>
          <button onClick={loadLiveData} disabled={liveLoading || connection !== "ready"}>
            {liveLoading ? "Refreshing…" : "Load live EPA data"}
          </button>
        </div>

        <section className="network-grid" id="network">
          <div className="panel map-panel">
            <div className="section-heading">
              <div><p className="eyebrow">Statewide view</p><h2>Monitoring network</h2></div>
              <div className="legend"><span className="legend-good">Normal</span><span className="legend-alert">Alert</span></div>
            </div>
            <StationMap stations={stations} selectedCode={selected.code} onSelect={(station) => setSelectedCode(station.code)} />
          </div>

          <aside className="panel stations-panel">
            <div className="section-heading"><div><p className="eyebrow">All stations</p><h2>Current picture</h2></div></div>
            <StationList stations={stations} selectedCode={selected.code} onSelect={(station) => setSelectedCode(station.code)} />
          </aside>
        </section>

        <section className="intelligence-grid" id="intelligence">
          <div className="panel trend-panel">
            <div className="section-heading">
              <div><p className="eyebrow">Last 24 hours</p><h2>{selected.name} PM2.5 trend</h2></div>
              <span className="unit-label">µg/m³</span>
            </div>
            <TrendChart readings={readings} />
          </div>
          <div className={`panel insight-panel ${selected.alert_active ? "insight-alert" : ""}`}>
            <p className="eyebrow">AuraWatch insight</p>
            <h2>{selected.alert_active ? "A sustained event is developing." : "Conditions match the recent pattern."}</h2>
            <p>
              {selected.alert_active
                ? "Three consecutive elevated demonstration readings triggered the persistence rule. Source has not been determined."
                : "No persistent elevated event is visible in the selected data. Monitoring continues as new observations arrive."}
            </p>
            <div className="score-row"><span>Anomaly score</span><strong>{selected.anomaly_score?.toFixed(1) ?? "—"}</strong></div>
            <div className="score-row"><span>Rolling-hour PM2.5</span><strong>{selected.rolling_hour_pm25?.toFixed(1) ?? "—"}</strong></div>
          </div>
        </section>

        <section className="responsible-use" id="about">
          <div><p className="eyebrow">Responsible by design</p><h2>Intelligence, not accusation.</h2></div>
          <p>
            AuraWatch is a portfolio prototype using indicative monitoring information. It does not identify pollution sources,
            determine regulatory breaches, replace EPA investigation, or provide emergency advice. Live observations are attributed
            to EPA Tasmania under CC BY-SA 4.0; simulated information is always labelled.
          </p>
        </section>
      </main>

      <footer>
        <span>AuraWatch · University of Tasmania portfolio prototype</span>
        <span>Data attribution: EPA Tasmania BLANkET</span>
      </footer>
    </div>
  );
}

