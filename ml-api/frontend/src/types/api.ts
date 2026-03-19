// API Types
// TypeScript interfaces for API requests and responses

export interface PredictionRequest {
  user_id?: number;
  top_k?: number;
  metadata?: Record<string, any>;
}

export interface RecommendationRequest {
  user_id: number;
  top_k?: number;
  edge_index?: number[][];
}

export interface BatchPredictionRequest {
  user_ids: number[];
  top_k?: number;
}

export interface RecommendationItem {
  item_id: number;
  score: number;
  confidence: number;
}

export interface PredictionResponse {
  prediction: any;
  confidence: number;
  confidence_level: string;
  inference_time_ms: number;
  metadata?: Record<string, any>;
}

export interface RecommendationResponse {
  user_id: number;
  recommendations: RecommendationItem[];
  count: number;
  recommendation_quality: string;
  inference_time_ms: number;
}

export interface BatchPredictionResponse {
  results: RecommendationResponse[];
  total_count: number;
  total_inference_time_ms: number;
}

export interface HealthStatus {
  status: string;
  timestamp: string;
  version: string;
  uptime_seconds: number;
}

export interface ModelHealthStatus {
  loaded: boolean;
  device: string;
  model_path?: string;
  load_time_seconds?: number;
}

export interface SystemHealthStatus {
  cpu_percent: number;
  memory_percent: number;
  disk_percent?: number;
}

export interface DetailedHealthResponse {
  status: string;
  timestamp: string;
  version: string;
  uptime_seconds: number;
  model: ModelHealthStatus;
  system?: SystemHealthStatus;
}

export interface ErrorResponse {
  error: string;
  message: string;
  details?: any;
  request_id?: string;
}
