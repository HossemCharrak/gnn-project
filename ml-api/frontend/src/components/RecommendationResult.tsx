// Recommendation Result Component
// Displays recommendation results in a table

"use client";

import React from "react";
import { Star, TrendingUp, Clock } from "lucide-react";
import { clsx } from "clsx";
import type { RecommendationResponse } from "@/types/api";

interface RecommendationResultProps {
  result: RecommendationResponse;
}

export default function RecommendationResult({
  result,
}: RecommendationResultProps) {
  const getQualityColor = (quality: string): string => {
    switch (quality) {
      case "excellent":
        return "text-green-600 bg-green-50";
      case "good":
        return "text-blue-600 bg-blue-50";
      case "fair":
        return "text-yellow-600 bg-yellow-50";
      case "poor":
        return "text-red-600 bg-red-50";
      default:
        return "text-gray-600 bg-gray-50";
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Star className="w-8 h-8 text-yellow-500" />
          <div>
            <h2 className="text-2xl font-bold text-gray-900">
              Recommendations
            </h2>
            <p className="text-sm text-gray-600">User ID: {result.user_id}</p>
          </div>
        </div>
        <span
          className={clsx(
            "px-4 py-2 rounded-full text-sm font-semibold",
            getQualityColor(result.recommendation_quality),
          )}
        >
          {result.recommendation_quality.toUpperCase()}
        </span>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-primary-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-1">
            <TrendingUp className="w-4 h-4 text-primary-600" />
            <span className="text-sm font-medium text-primary-900">
              Total Items
            </span>
          </div>
          <p className="text-2xl font-bold text-primary-700">{result.count}</p>
        </div>

        <div className="bg-purple-50 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-1">
            <Clock className="w-4 h-4 text-purple-600" />
            <span className="text-sm font-medium text-purple-900">
              Inference Time
            </span>
          </div>
          <p className="text-2xl font-bold text-purple-700">
            {result.inference_time_ms.toFixed(2)} ms
          </p>
        </div>
      </div>

      {/* Recommendations Table */}
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Rank
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Item ID
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Score
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Confidence
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {result.recommendations.map((item, index) => (
              <tr
                key={item.item_id}
                className="hover:bg-gray-50 transition-colors"
              >
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="text-sm font-semibold text-gray-900">
                    #{index + 1}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="text-sm font-mono text-gray-900">
                    {item.item_id}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="text-sm font-medium text-gray-900">
                    {item.score.toFixed(4)}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center space-x-2">
                    <div className="flex-1">
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className={clsx(
                            "h-2 rounded-full",
                            item.confidence >= 0.7
                              ? "bg-green-500"
                              : item.confidence >= 0.5
                                ? "bg-yellow-500"
                                : "bg-red-500",
                          )}
                          style={{ width: `${item.confidence * 100}%` }}
                        />
                      </div>
                    </div>
                    <span className="text-xs text-gray-600 min-w-[3rem] text-right">
                      {(item.confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
