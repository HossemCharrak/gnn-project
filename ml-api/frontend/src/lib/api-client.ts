// API Client
// Type-safe HTTP client for ML API

import axios, { AxiosInstance, AxiosError } from "axios";
import type {
  PredictionResponse,
  RecommendationRequest,
  RecommendationResponse,
  BatchPredictionRequest,
  BatchPredictionResponse,
  HealthStatus,
  DetailedHealthResponse,
  ErrorResponse,
} from "@/types/api";

class APIClient {
  private client: AxiosInstance;

  constructor(baseURL?: string) {
    this.client = axios.create({
      baseURL:
        baseURL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
      headers: {
        "Content-Type": "application/json",
      },
      timeout: 30000, // 30 seconds
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error("[API] Request error:", error);
        return Promise.reject(error);
      },
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => {
        console.log(`[API] Response:`, response.status, response.statusText);
        return response;
      },
      (error: AxiosError<ErrorResponse>) => {
        if (error.response) {
          const errorData = error.response.data;
          console.error("[API] Error response:", errorData);
          throw new APIError(
            errorData.message || "An error occurred",
            error.response.status,
            errorData.error,
            errorData.details,
          );
        } else if (error.request) {
          console.error("[API] No response received:", error.request);
          throw new APIError("No response from server", 0, "NetworkError");
        } else {
          console.error("[API] Error:", error.message);
          throw new APIError(error.message, 0, "UnknownError");
        }
      },
    );
  }

  // Health endpoints
  async health(): Promise<HealthStatus> {
    const response = await this.client.get<HealthStatus>("/health");
    return response.data;
  }

  async healthDetailed(): Promise<DetailedHealthResponse> {
    const response =
      await this.client.get<DetailedHealthResponse>("/health/detailed");
    return response.data;
  }

  // Prediction endpoints
  async predictFromFile(file: File): Promise<PredictionResponse> {
    const formData = new FormData();
    formData.append("file", file);

    const response = await this.client.post<PredictionResponse>(
      "/api/v1/predict/file",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      },
    );

    return response.data;
  }

  async recommend(
    request: RecommendationRequest,
  ): Promise<RecommendationResponse> {
    const response = await this.client.post<RecommendationResponse>(
      "/api/v1/predict/recommend",
      request,
    );
    return response.data;
  }

  async batchRecommend(
    request: BatchPredictionRequest,
  ): Promise<BatchPredictionResponse> {
    const response = await this.client.post<BatchPredictionResponse>(
      "/api/v1/predict/recommend/batch",
      request,
    );
    return response.data;
  }
}

// Custom error class
export class APIError extends Error {
  constructor(
    message: string,
    public statusCode: number,
    public errorType?: string,
    public details?: any,
  ) {
    super(message);
    this.name = "APIError";
  }
}

// Export singleton instance
export const apiClient = new APIClient();
