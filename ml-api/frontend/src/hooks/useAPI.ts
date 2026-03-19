// Custom Hooks for API Integration

"use client";

import { useState, useCallback } from "react";
import { apiClient, APIError } from "@/lib/api-client";
import type {
  PredictionResponse,
  RecommendationRequest,
  RecommendationResponse,
  BatchPredictionRequest,
  BatchPredictionResponse,
} from "@/types/api";

interface UseAPIState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

// Hook for file prediction
export function useFilePrediction() {
  const [state, setState] = useState<UseAPIState<PredictionResponse>>({
    data: null,
    loading: false,
    error: null,
  });

  const predict = useCallback(async (file: File) => {
    setState({ data: null, loading: true, error: null });

    try {
      const result = await apiClient.predictFromFile(file);
      setState({ data: result, loading: false, error: null });
      return result;
    } catch (error) {
      const errorMessage =
        error instanceof APIError
          ? error.message
          : "An unexpected error occurred";
      setState({ data: null, loading: false, error: errorMessage });
      throw error;
    }
  }, []);

  const reset = useCallback(() => {
    setState({ data: null, loading: false, error: null });
  }, []);

  return { ...state, predict, reset };
}

// Hook for recommendations
export function useRecommendation() {
  const [state, setState] = useState<UseAPIState<RecommendationResponse>>({
    data: null,
    loading: false,
    error: null,
  });

  const recommend = useCallback(async (request: RecommendationRequest) => {
    setState({ data: null, loading: true, error: null });

    try {
      const result = await apiClient.recommend(request);
      setState({ data: result, loading: false, error: null });
      return result;
    } catch (error) {
      const errorMessage =
        error instanceof APIError
          ? error.message
          : "An unexpected error occurred";
      setState({ data: null, loading: false, error: errorMessage });
      throw error;
    }
  }, []);

  const reset = useCallback(() => {
    setState({ data: null, loading: false, error: null });
  }, []);

  return { ...state, recommend, reset };
}

// Hook for batch recommendations
export function useBatchRecommendation() {
  const [state, setState] = useState<UseAPIState<BatchPredictionResponse>>({
    data: null,
    loading: false,
    error: null,
  });

  const recommendBatch = useCallback(
    async (request: BatchPredictionRequest) => {
      setState({ data: null, loading: true, error: null });

      try {
        const result = await apiClient.batchRecommend(request);
        setState({ data: result, loading: false, error: null });
        return result;
      } catch (error) {
        const errorMessage =
          error instanceof APIError
            ? error.message
            : "An unexpected error occurred";
        setState({ data: null, loading: false, error: errorMessage });
        throw error;
      }
    },
    [],
  );

  const reset = useCallback(() => {
    setState({ data: null, loading: false, error: null });
  }, []);

  return { ...state, recommendBatch, reset };
}

// Hook for health check
export function useHealth() {
  const [state, setState] = useState<UseAPIState<any>>({
    data: null,
    loading: false,
    error: null,
  });

  const checkHealth = useCallback(async (detailed: boolean = false) => {
    setState({ data: null, loading: true, error: null });

    try {
      const result = detailed
        ? await apiClient.healthDetailed()
        : await apiClient.health();
      setState({ data: result, loading: false, error: null });
      return result;
    } catch (error) {
      const errorMessage =
        error instanceof APIError
          ? error.message
          : "An unexpected error occurred";
      setState({ data: null, loading: false, error: errorMessage });
      throw error;
    }
  }, []);

  return { ...state, checkHealth };
}
