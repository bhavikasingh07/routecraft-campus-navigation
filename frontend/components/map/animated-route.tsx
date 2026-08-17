"use client";

import * as React from "react";
import { Polyline, Marker, useMap } from "react-leaflet";
import L from "leaflet";

const dotIcon = L.divIcon({
  html: `<div style="width:10px;height:10px;border-radius:9999px;background:#6366F1;border:2px solid white;box-shadow:0 1px 3px rgba(0,0,0,0.45)"></div>`,
  className: "",
  iconSize: [10, 10],
  iconAnchor: [5, 5],
});

function pinIcon(color: string) {
  return L.divIcon({
    html: `<div style="width:22px;height:22px;border-radius:9999px;background:color-mix(in oklch, ${color} 22%, transparent);display:flex;align-items:center;justify-content:center"><div style="width:10px;height:10px;border-radius:9999px;background:${color};border:2px solid white"></div></div>`,
    className: "",
    iconSize: [22, 22],
    iconAnchor: [11, 11],
  });
}

const startIcon = pinIcon("var(--primary)");
const endIcon = pinIcon("var(--success)");

function pointAtDistance(
  coords: [number, number][],
  segLengths: number[],
  distance: number,
): [number, number] {
  let remaining = distance;
  for (let i = 0; i < segLengths.length; i++) {
    if (remaining <= segLengths[i]) {
      const t = segLengths[i] === 0 ? 0 : remaining / segLengths[i];
      const [lat1, lng1] = coords[i];
      const [lat2, lng2] = coords[i + 1];
      return [lat1 + (lat2 - lat1) * t, lng1 + (lng2 - lng1) * t];
    }
    remaining -= segLengths[i];
  }
  return coords[coords.length - 1];
}

interface AnimatedRouteProps {
  coordinates: [number, number][];
}

export function AnimatedRoute({ coordinates }: AnimatedRouteProps) {
  const map = useMap();
  const [dotPos, setDotPos] = React.useState<[number, number] | null>(null);

  const { total, segLengths } = React.useMemo(() => {
    let sum = 0;
    const lengths: number[] = [];
    for (let i = 0; i < coordinates.length - 1; i++) {
      const d = map.distance(coordinates[i], coordinates[i + 1]);
      lengths.push(d);
      sum += d;
    }
    return { total: sum, segLengths: lengths };
  }, [coordinates, map]);

  React.useEffect(() => {
    if (coordinates.length < 2 || total === 0) return;
    const durationMs = Math.max(3000, Math.min(14000, total * 20));
    let start: number | null = null;
    let frame = 0;

    function step(timestamp: number) {
      if (start === null) start = timestamp;
      const elapsed = (timestamp - start) % durationMs;
      const progress = elapsed / durationMs;
      setDotPos(pointAtDistance(coordinates, segLengths, progress * total));
      frame = requestAnimationFrame(step);
    }
    frame = requestAnimationFrame(step);
    return () => cancelAnimationFrame(frame);
  }, [coordinates, segLengths, total]);

  React.useEffect(() => {
    if (coordinates.length === 0) return;
    const bounds = L.latLngBounds(coordinates);
    map.flyToBounds(bounds, { padding: [64, 64], duration: 0.6 });
  }, [coordinates, map]);

  if (coordinates.length < 2) return null;

  return (
    <>
      <Polyline
        positions={coordinates}
        pathOptions={{ color: "#6366F1", weight: 4, opacity: 0.35 }}
      />
      <Polyline
        positions={coordinates}
        pathOptions={{
          color: "#6366F1",
          weight: 4,
          opacity: 0.95,
          dashArray: "1 10",
          className: "routecraft-route-dash",
        }}
      />
      <Marker position={coordinates[0]} icon={startIcon} />
      <Marker position={coordinates[coordinates.length - 1]} icon={endIcon} />
      {dotPos && <Marker position={dotPos} icon={dotIcon} />}
    </>
  );
}
