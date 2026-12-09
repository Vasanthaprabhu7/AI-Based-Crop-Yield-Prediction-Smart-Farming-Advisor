import React, { useEffect, useRef } from 'react';
import L from 'leaflet';

export default function DistrictLeafletMap({ points = [] }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) return;
    if (!mapRef.current) {
      mapRef.current = L.map(containerRef.current).setView([20.5937, 78.9629], 5);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
      }).addTo(mapRef.current);
    }

    const map = mapRef.current;
    const markersLayer = L.layerGroup().addTo(map);
    points.forEach((pt) => {
      const marker = L.circleMarker([pt.latitude, pt.longitude], {
        radius: Math.min(18, Math.max(7, Math.sqrt(pt.avg_yield_t_ha) * 2.5)),
        color: '#1b5e20',
        fillColor: '#43a047',
        fillOpacity: 0.72,
        weight: 2,
      });
      marker.bindPopup(
        `<strong>${pt.district}, ${pt.state}</strong><br/>` +
          `Avg Yield: ${pt.avg_yield_t_ha} t/ha<br/>` +
          `Top Crop: ${pt.top_crop}<br/>` +
          `Avg Rainfall: ${pt.avg_rainfall_mm} mm`
      );
      marker.addTo(markersLayer);
    });

    return () => {
      markersLayer.remove();
    };
  }, [points]);

  return <div ref={containerRef} style={{ height: 360, width: '100%' }} />;
}
