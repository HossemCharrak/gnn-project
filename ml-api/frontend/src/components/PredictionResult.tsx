// Prediction Result Component
// Displays prediction results with confidence visualization

"use client";

import React from "react";
import { CheckCircle, AlertCircle, TrendingUp } from "lucide-react";
import { clsx } from "clsx";
import type { PredictionResponse } from "@/types/api";

interface PredictionResultProps {
  result: PredictionResponse;
}

export default function PredictionResult({ result }: PredictionResultProps) {
  const getConfidenceColor = (level: string): string => {
    switch (level) {
      case "very_high":
        return "text-green-600 bg-green-50";
      case "high":
        return "text-blue-600 bg-blue-50";
      case "medium":
        return "text-yellow-600 bg-yellow-50";
      case "low":
        return "text-orange-600 bg-orange-50";
      case "very_low":
        return "text-red-600 bg-red-50";
      default:
        return "text-gray-600 bg-gray-50";
    }
  };

  const confidencePercentage = Math.round(result.confidence * 100);

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center space-x-3">
        <CheckCircle className="w-8 h-8 text-green-500" />
        <h2 className="text-2xl font-bold text-gray-900">Prediction Result</h2>
      </div>

      {/* Confidence */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">
            Confidence Level
          </span>
          <span
            className={clsx(
              "px-3 py-1 rounded-full text-sm font-semibold",
              getConfidenceColor(result.confidence_level),
            )}
          >
            {result.confidence_level.replace("_", " ").toUpperCase()}
          </span>
        </div>

        {/* Progress bar */}
        <div className="w-full bg-gray-200 rounded-full h-3">
          <div
            className={clsx(
              "h-3 rounded-full transition-all duration-500",
              result.confidence >= 0.7
                ? "bg-green-500"
                : result.confidence >= 0.5
                  ? "bg-yellow-500"
                  : "bg-red-500",
            )}
            style={{ width: `${confidencePercentage}%` }}
          />
        </div>

        <p className="text-right text-sm text-gray-600">
          {confidencePercentage}%
        </p>
      </div>

      {/* Prediction */}
      <div className="bg-gray-50 rounded-lg p-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-2">Prediction</h3>
        <div className="text-lg font-mono text-gray-900">
          {typeof result.prediction === "object" ? (
            <pre className="whitespace-pre-wrap break-words">
              {JSON.stringify(result.prediction, null, 2)}
            </pre>
          ) : (
            <span>{String(result.prediction)}</span>
          )}
        </div>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-primary-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-1">
            <TrendingUp className="w-4 h-4 text-primary-600" />
            <span className="text-sm font-medium text-primary-900">
              Confidence
            </span>
          </div>
          <p className="text-2xl font-bold text-primary-700">
            {result.confidence.toFixed(4)}
          </p>
        </div>

        <div className="bg-purple-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-1">
            <AlertCircle className="w-4 h-4 text-purple-600" />
            <span className="text-sm font-medium text-purple-900">
              Inference Time
            </span>
          </div>
          <p className="text-2xl font-bold text-purple-700">
            {result.inference_time_ms.toFixed(2)} ms
          </p>
        </div>
      </div>

      {/* Metadata */}
      {result.metadata && Object.keys(result.metadata).length > 0 && (
        <div className="border-t pt-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-2">Metadata</h3>
          <div className="text-sm text-gray-600 font-mono">
            <pre className="whitespace-pre-wrap break-words">
              {JSON.stringify(result.metadata, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
