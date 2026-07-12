export interface Lead {
  id: string;
  channel_name: string;
  channel_url: string;
  channel_id: string;
  custom_url?: string | null;
  subscriber_count: number;
  video_count: number;
  total_views: number;
  description?: string | null;
  country?: string | null;
  channel_created_at?: string | null;
  profile_image?: string | null;
  banner_image?: string | null;

  average_views: number;
  average_likes: number;
  average_comments: number;
  average_video_length_seconds: number;
  upload_frequency_per_week: number;
  videos_per_month: number;
  consistency_score: number;
  last_upload?: string | null;

  niche?: string | null;
  score: number;
  score_reasons?: string[] | null;

  business_email?: string | null;
  instagram?: string | null;
  twitter?: string | null;
  linkedin?: string | null;
  website?: string | null;
  discord?: string | null;
  tiktok?: string | null;

  bookmarked: boolean;
  created_at: string;
}

export interface LeadListResponse {
  items: Lead[];
  total: number;
  page: number;
  page_size: number;
}

export interface SearchFilters {
  niche: string;
  min_subscribers: number;
  max_subscribers: number;
  min_average_views: number;
  min_uploads_per_week: number;
  country?: string;
  language?: string;
  max_leads: number;
}

export interface ProgressEvent {
  stage: "searching" | "collecting" | "analyzing" | "scoring" | "completed" | "error";
  message: string;
  percent: number;
  leads_found: number;
}
