"use client";

import { useState, useEffect } from "react";
import CameraCapture from "@/components/CameraCapture";
import InspectionResults from "@/components/InspectionResults";
import { useRouter } from "next/navigation";

export default function Home() {
  const [inspectionData, setInspectionData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  useEffect(() => {
    if (!localStorage.getItem("token")) {
      router.push("/login");
    }
  }, [router]);

  const handleCapture = async (file: File) => {
    setLoading(true);
    setError(null);
    setInspectionData(null);
    
    try {
      const token = localStorage.getItem("token");
      if (!token) {
        router.push("/login");
        return;
      }

      const formData = new FormData();
      formData.append("image", file);

      const res = await fetch("http://127.0.0.1:8000/api/inspect", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      });

      if (res.status === 401) {
        localStorage.removeItem("token");
        router.push("/login");
        return;
      }

      if (!res.ok) {
        throw new Error("Failed to process image. Ensure the Python FastAPI backend is running on port 8000.");
      }

      const data = await res.json();
      setInspectionData(data);
    } catch (err: any) {
      setError(err.message || "An unknown error occurred");
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = (id: string) => {
    const token = localStorage.getItem("token");
    fetch(`http://127.0.0.1:8000/api/inspections/${id}/pdf`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then((res) => res.blob())
      .then((blob) => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `compliance_report_${id.substring(0, 8)}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
      });
  };

  return (
    <main className="min-h-screen bg-gray-50 pb-12">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-md mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-xl leading-none">P</span>
            </div>
            <h1 className="text-xl font-bold text-gray-900 tracking-tight">PRAMANA</h1>
          </div>
          <button onClick={() => router.push("/dashboard")} className="text-sm font-medium text-blue-600 hover:text-blue-800">
            Dashboard &rarr;
          </button>
        </div>
      </header>

      <div className="max-w-md mx-auto px-4 mt-6 space-y-6">
        
        {/* Intro Card */}
        {!inspectionData && !loading && (
          <div className="bg-white p-5 rounded-xl shadow-sm border border-gray-100">
            <h2 className="text-lg font-semibold text-gray-900">New Inspection</h2>
            <p className="text-sm text-gray-500 mt-1">
              Capture or upload a clear photo of the packaged commodity label to verify Legal Metrology compliance.
            </p>
          </div>
        )}

        {/* Scanner Component */}
        <CameraCapture onCapture={handleCapture} isLoading={loading} />

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-100 rounded-xl p-4 flex items-start space-x-3">
            <div className="flex-shrink-0 w-5 h-5 rounded-full bg-red-100 flex items-center justify-center mt-0.5">
              <span className="text-red-600 font-bold text-xs">!</span>
            </div>
            <div>
              <h3 className="text-sm font-semibold text-red-800">Connection Failed</h3>
              <p className="text-sm text-red-600 mt-1">{error}</p>
            </div>
          </div>
        )}

        {/* Results Component */}
        {inspectionData && (
          <div className="space-y-4">
            <InspectionResults results={inspectionData} onUpdate={setInspectionData} />
            <button
              onClick={() => downloadPDF(inspectionData.id)}
              className="w-full bg-white border border-gray-300 text-gray-700 font-medium py-3 rounded-xl shadow-sm hover:bg-gray-50 transition-colors flex justify-center items-center space-x-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path></svg>
              <span>Download Official Report (PDF)</span>
            </button>
            <button
              onClick={() => setInspectionData(null)}
              className="w-full bg-gray-100 text-gray-600 font-medium py-3 rounded-xl hover:bg-gray-200 transition-colors"
            >
              Scan Another Package
            </button>
          </div>
        )}
      </div>
    </main>
  );
}
