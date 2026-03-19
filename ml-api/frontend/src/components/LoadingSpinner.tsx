// Loading Spinner Component

"use client";

import React from "react";
import { clsx } from "clsx";

interface LoadingSpinnerProps {
  size?: "sm" | "md" | "lg";
  className?: string;
  text?: string;
}

export default function LoadingSpinner({
  size = "md",
  className,
  text,
}: LoadingSpinnerProps) {
  const sizeClasses = {
    sm: "w-4 h-4 border-2",
    md: "w-8 h-8 border-3",
    lg: "w-12 h-12 border-4",
  };

  return (
    <div
      className={clsx(
        "flex flex-col items-center justify-center space-y-3",
        className,
      )}
    >
      <div
        className={clsx(
          sizeClasses[size],
          "border-gray-300 border-t-primary-600 rounded-full animate-spin",
        )}
      />
      {text && <p className="text-sm text-gray-600">{text}</p>}
    </div>
  );
}
