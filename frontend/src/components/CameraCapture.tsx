'use client';

import { useState, useRef } from 'react';
import { Camera, Upload, Image as ImageIcon } from 'lucide-react';

export default function CameraCapture({ onCapture, isLoading }: { onCapture: (file: File) => void, isLoading?: boolean }) {
  const [preview, setPreview] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setPreview(URL.createObjectURL(file));
      onCapture(file);
    }
  };

  return (
    <div className="w-full bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex flex-col items-center">
      <h2 className="text-xl font-bold mb-4 text-gray-800">Scan Package</h2>
      
      {isLoading ? (
        <div className="w-full max-w-sm h-64 border-2 border-gray-200 rounded-xl flex flex-col items-center justify-center bg-gray-50">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mb-3"></div>
          <p className="text-gray-600 font-medium">Scanning Package...</p>
          <p className="text-sm text-gray-400 mt-1">Analyzing rules and extracting evidence</p>
        </div>
      ) : preview ? (
        <div className="relative w-full max-w-sm rounded-lg overflow-hidden border border-gray-200">
          <img src={preview} alt="Captured preview" className="w-full h-auto object-cover" />
          <button 
            onClick={() => setPreview(null)}
            className="absolute top-2 right-2 bg-red-500 text-white rounded-full p-2 text-xs hover:bg-red-600 transition"
          >
            Retake
          </button>
        </div>
      ) : (
        <div 
          onClick={() => fileInputRef.current?.click()}
          className="w-full max-w-sm h-64 border-2 border-dashed border-blue-300 rounded-xl flex flex-col items-center justify-center cursor-pointer hover:bg-blue-50 transition bg-blue-50/50"
        >
          <Camera className="w-12 h-12 text-blue-500 mb-2" />
          <p className="text-blue-700 font-medium">Tap to capture or upload</p>
          <p className="text-sm text-blue-500/70 mt-1">Rule 6(10) E-Commerce / Physical</p>
        </div>
      )}
      
      <input 
        type="file" 
        accept="image/*" 
        className="hidden" 
        ref={fileInputRef}
        onChange={handleFileChange}
      />
    </div>
  );
}
