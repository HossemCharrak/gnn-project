// Main Page - ML Inference Interface

"use client";

import React, { useState } from "react";
import { Brain, Users, FileUp } from "lucide-react";
import FileUpload from "@/components/FileUpload";
import PredictionResult from "@/components/PredictionResult";
import RecommendationResult from "@/components/RecommendationResult";
import LoadingSpinner from "@/components/LoadingSpinner";
import ErrorAlert from "@/components/ErrorAlert";
import { useFilePrediction, useRecommendation } from "@/hooks/useAPI";

type TabType = "file" | "recommend";

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<TabType>("recommend");
  const [userId, setUserId] = useState("");
  const [topK, setTopK] = useState("10");

  const filePrediction = useFilePrediction();
  const recommendation = useRecommendation();

  const handleFileSelect = async (file: File) => {
    try {
      await filePrediction.predict(file);
    } catch (error) {
      console.error("Prediction failed:", error);
    }
  };

  const handleRecommendation = async (e: React.FormEvent) => {
    e.preventDefault();

    const userIdNum = parseInt(userId);
    const topKNum = parseInt(topK);

    if (isNaN(userIdNum) || userIdNum < 0) {
      return;
    }

    try {
      await recommendation.recommend({
        user_id: userIdNum,
        top_k: topKNum,
        edge_index: null as any, // Would be loaded from backend
      });
    } catch (error) {
      console.error("Recommendation failed:", error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center space-x-3">
            <Brain className="w-10 h-10 text-primary-600" />
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                ML Inference API
              </h1>
              <p className="text-sm text-gray-600">
                Production-ready model serving
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Tabs */}
        <div className="mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab("recommend")}
                className={`
                  flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors
                  ${
                    activeTab === "recommend"
                      ? "border-primary-500 text-primary-600"
                      : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
                  }
                `}
              >
                <Users className="w-5 h-5" />
                <span>Recommendations</span>
              </button>

              <button
                onClick={() => setActiveTab("file")}
                className={`
                  flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors
                  ${
                    activeTab === "file"
                      ? "border-primary-500 text-primary-600"
                      : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
                  }
                `}
              >
                <FileUp className="w-5 h-5" />
                <span>File Upload</span>
              </button>
            </nav>
          </div>
        </div>

        {/* Tab Content */}
        <div className="space-y-6">
          {activeTab === "recommend" && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Input Form */}
              <div className="lg:col-span-1">
                <div className="bg-white rounded-lg shadow-md p-6 sticky top-4">
                  <h2 className="text-xl font-bold text-gray-900 mb-4">
                    Get Recommendations
                  </h2>

                  <form onSubmit={handleRecommendation} className="space-y-4">
                    <div>
                      <label
                        htmlFor="userId"
                        className="block text-sm font-medium text-gray-700 mb-1"
                      >
                        User ID
                      </label>
                      <input
                        type="number"
                        id="userId"
                        value={userId}
                        onChange={(e) => setUserId(e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500 text-gray-900"
                        placeholder="Enter user ID"
                        min="0"
                        required
                      />
                    </div>

                    <div>
                      <label
                        htmlFor="topK"
                        className="block text-sm font-medium text-gray-700 mb-1"
                      >
                        Number of Recommendations
                      </label>
                      <input
                        type="number"
                        id="topK"
                        value={topK}
                        onChange={(e) => setTopK(e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500 text-gray-900"
                        placeholder="Top K"
                        min="1"
                        max="100"
                        required
                      />
                    </div>

                    <button
                      type="submit"
                      disabled={recommendation.loading}
                      className="w-full bg-primary-600 text-white py-2 px-4 rounded-md hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
                    >
                      {recommendation.loading
                        ? "Processing..."
                        : "Get Recommendations"}
                    </button>
                  </form>

                  {recommendation.error && (
                    <div className="mt-4">
                      <ErrorAlert
                        message={recommendation.error}
                        onDismiss={recommendation.reset}
                      />
                    </div>
                  )}
                </div>
              </div>

              {/* Results */}
              <div className="lg:col-span-2">
                {recommendation.loading && (
                  <div className="bg-white rounded-lg shadow-md p-12">
                    <LoadingSpinner
                      size="lg"
                      text="Generating recommendations..."
                    />
                  </div>
                )}

                {recommendation.data && !recommendation.loading && (
                  <RecommendationResult result={recommendation.data} />
                )}

                {!recommendation.data &&
                  !recommendation.loading &&
                  !recommendation.error && (
                    <div className="bg-white rounded-lg shadow-md p-12 text-center">
                      <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                      <p className="text-gray-500">
                        Enter a user ID to get personalized recommendations
                      </p>
                    </div>
                  )}
              </div>
            </div>
          )}

          {activeTab === "file" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Upload */}
              <div>
                <div className="bg-white rounded-lg shadow-md p-6">
                  <h2 className="text-xl font-bold text-gray-900 mb-4">
                    Upload File
                  </h2>

                  <FileUpload
                    onFileSelect={handleFileSelect}
                    disabled={filePrediction.loading}
                  />

                  {filePrediction.error && (
                    <div className="mt-4">
                      <ErrorAlert
                        message={filePrediction.error}
                        onDismiss={filePrediction.reset}
                      />
                    </div>
                  )}
                </div>
              </div>

              {/* Results */}
              <div>
                {filePrediction.loading && (
                  <div className="bg-white rounded-lg shadow-md p-12">
                    <LoadingSpinner size="lg" text="Processing file..." />
                  </div>
                )}

                {filePrediction.data && !filePrediction.loading && (
                  <PredictionResult result={filePrediction.data} />
                )}

                {!filePrediction.data && !filePrediction.loading && (
                  <div className="bg-white rounded-lg shadow-md p-12 text-center">
                    <FileUp className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500">
                      Upload a file to see predictions
                    </p>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-12 border-t bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-500">
            ML Inference API - Production-ready model serving with Next.js &
            FastAPI
          </p>
        </div>
      </footer>
    </div>
  );
}
