export type UserRole = "student" | "faculty" | "admin";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  department: string | null;
  profile_image_url: string | null;
  is_active: boolean;
}

export type BuildingCategory =
  | "academic"
  | "lab"
  | "library"
  | "cafeteria"
  | "auditorium"
  | "hostel"
  | "parking"
  | "sports";

export interface Building {
  id: number;
  name: string;
  category: BuildingCategory;
  description: string | null;
  hours: string | null;
  latitude: number;
  longitude: number;
  facilities: string[];
  image_urls: string[];
}

export interface Classroom {
  id: number;
  building_id: number;
  room_number: string;
  floor: number | null;
  capacity: number;
  equipment: string[];
}

export interface EventItem {
  id: number;
  title: string;
  description: string | null;
  start_time: string;
  end_time: string;
  building_id: number | null;
  venue_name: string | null;
  department: string | null;
  capacity: number | null;
  image_url: string | null;
  organizer_id: number;
  organizer_name: string;
  registered_count: number;
}

export type ResourceCategory =
  | "faculty_office"
  | "lab"
  | "library"
  | "cafeteria"
  | "medical"
  | "sports"
  | "other";

export interface Resource {
  id: number;
  name: string;
  category: ResourceCategory;
  building_id: number | null;
  description: string | null;
  contact_info: string | null;
}

export type BookingStatus = "confirmed" | "cancelled";

export interface Booking {
  id: number;
  classroom_id: number;
  user_id: number;
  start_time: string;
  end_time: string;
  purpose: string | null;
  status: BookingStatus;
}

export type ItemType = "lost" | "found";
export type ItemStatus = "open" | "resolved";

export interface LostFoundItem {
  id: number;
  reporter_id: number;
  item_type: ItemType;
  title: string;
  description: string | null;
  category: string;
  image_url: string | null;
  location_description: string | null;
  latitude: number | null;
  longitude: number | null;
  event_date: string;
  status: ItemStatus;
}

export interface RoutePathResponse {
  path_node_ids: number[];
  path_coordinates: [number, number][];
  total_distance_meters: number;
  estimated_time_minutes: number;
}
