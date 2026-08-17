"use client";

import * as React from "react";
import { MapContainer, TileLayer, Marker, useMap } from "react-leaflet";
import MarkerClusterGroup from "react-leaflet-cluster";
import "leaflet/dist/leaflet.css";
import "leaflet.markercluster/dist/MarkerCluster.css";
import "leaflet.markercluster/dist/MarkerCluster.Default.css";
import { buildCategoryDivIcon } from "@/lib/map-icons";
import { AnimatedRoute } from "@/components/map/animated-route";
import type { Building } from "@/types";

const CAMPUS_CENTER: [number, number] = [12.9716, 77.5946];

function FlyToBuilding({ building }: { building: Building | null }) {
  const map = useMap();
  React.useEffect(() => {
    if (building) {
      map.flyTo([building.latitude, building.longitude], 18, { duration: 0.6 });
    }
  }, [building, map]);
  return null;
}

interface CampusMapProps {
  buildings: Building[];
  selectedBuilding: Building | null;
  onSelectBuilding: (building: Building) => void;
  routeCoordinates?: [number, number][];
}

export default function CampusMap({
  buildings,
  selectedBuilding,
  onSelectBuilding,
  routeCoordinates,
}: CampusMapProps) {
  return (
    <MapContainer
      center={CAMPUS_CENTER}
      zoom={17}
      minZoom={15}
      maxZoom={19}
      className="h-full w-full"
      zoomControl={true}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <FlyToBuilding building={selectedBuilding} />
      {routeCoordinates && routeCoordinates.length > 1 && (
        <AnimatedRoute coordinates={routeCoordinates} />
      )}
      <MarkerClusterGroup chunkedLoading maxClusterRadius={50} disableClusteringAtZoom={18}>
        {buildings.map((building) => (
          <Marker
            key={building.id}
            position={[building.latitude, building.longitude]}
            icon={buildCategoryDivIcon(building.category, selectedBuilding?.id === building.id)}
            eventHandlers={{ click: () => onSelectBuilding(building) }}
          />
        ))}
      </MarkerClusterGroup>
    </MapContainer>
  );
}
