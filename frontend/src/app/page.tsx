'use client';

import { useState } from 'react';
import CameraCapture from '@/components/CameraCapture';
import InspectionResults from '@/components/InspectionResults';
import { Scale, Loader2 } from 'lucide-react';

export default function Home() {
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCapture = async (file: File) => {
    setLoading(true);
    setError(null);
    setResults(null);
    
    try {
      const formData = new FormData();
      formData.append('image', file);

      // Using localhost:8000 for FastAPI backend
      const res = await fetch('http://localhost:8000/api/inspect', {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) throw new Error('API Error');
      const data = await res.json();
      setResults(data);
    } catch (err) {
      setError('Failed to process image. Ensure the Python FastAPI backend is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 font-sans">
      {/* App Bar */}
      <div className="bg-slate-900 text-white p-4 sticky top-0 z-10 shadow-md">
        <div className="max-w-md mx-auto flex items-center gap-3">
          <div className="bg-blue-500 p-2 rounded-lg shadow-sm shadow-blue-500/50">
            <Scale className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg leading-tight tracking-tight">PRAMANA</h1>
            <p className="text-[10px] text-blue-200 font-bold tracking-widest uppercase">EVIDENCE YOU CAN TRUST</p>
          </div>
        </div>
      </div>

      <div className="max-w-md mx-auto p-4 space-y-6 pb-20 mt-4">
        {/* Intro */}
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-100 rounded-xl p-4 shadow-sm">
          <p className="text-sm text-blue-800 font-medium">
            Automated Legal Metrology Engine. Upload or scan a package label to verify compliance.
          </p>
        </div>

        {/* Capture Module */}
        <CameraCapture onCapture={handleCapture} />

        {/* Loading State */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-12 bg-white rounded-xl shadow-sm border border-gray-100 animate-in fade-in duration-300">
            <Loader2 className="w-10 h-10 text-blue-500 animate-spin mb-4" />
            <p className="text-gray-800 font-bold">Extracting Declarations...</p>
            <p className="text-xs text-gray-500 mt-1">PaddleOCR & Deterministic Rule Engine</p>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 p-4 rounded-xl shadow-sm flex items-start gap-3">
            <div className="bg-red-100 p-2 rounded-full mt-0.5">
               <span className="text-red-600 font-bold">!</span>
            </div>
            <div>
              <h3 className="font-bold text-red-800 text-sm">Connection Failed</h3>
              <p className="text-xs text-red-700 mt-1">{error}</p>
            </div>
          </div>
        )}

        {/* Results */}
        {!loading && results && <InspectionResults results={results} />}
      </div>
    </main>
  );
}
