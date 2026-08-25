'use client';

import { CheckCircle2, XCircle, AlertTriangle, ShieldCheck } from 'lucide-react';

export default function InspectionResults({ results }: { results: any }) {
  if (!results) return null;

  const getStatusIcon = (isCompliant: boolean) => 
    isCompliant ? <CheckCircle2 className="text-green-500 w-6 h-6" /> : <XCircle className="text-red-500 w-6 h-6" />;

  const getStatusColor = (isCompliant: boolean) =>
    isCompliant ? "bg-green-50 border-green-200" : "bg-red-50 border-red-200";

  return (
    <div className="w-full space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="bg-slate-800 p-4 flex items-center gap-3">
          <ShieldCheck className="text-emerald-400 w-6 h-6" />
          <h2 className="text-lg font-bold text-white">Statutory Rules Evaluation</h2>
        </div>
        
        <div className="p-4 space-y-4">
          <div className={`p-4 rounded-lg border flex items-center justify-between ${getStatusColor(results.rule_6_compliant)}`}>
            <div>
              <p className="font-bold text-gray-800">Rule 6: Mandatory Declarations</p>
              <p className="text-sm text-gray-600 mt-1">Checks for MRP, Qty, Mfd, PKD, Consumer Care</p>
            </div>
            {getStatusIcon(results.rule_6_compliant)}
          </div>

          <div className={`p-4 rounded-lg border flex items-center justify-between ${getStatusColor(results.rule_13_compliant)}`}>
            <div>
              <p className="font-bold text-gray-800">Rule 13: Statutory Units</p>
              <p className="text-sm text-gray-600 mt-1">Checking for illegal units (e.g. gm, ltr)</p>
            </div>
            {getStatusIcon(results.rule_13_compliant)}
          </div>

          <div className={`p-4 rounded-lg border flex items-center justify-between ${getStatusColor(results.rule_5_compliant)}`}>
            <div>
              <p className="font-bold text-gray-800">Rule 5: USP Calculation</p>
              <p className="text-sm text-gray-600 mt-1">Cross-checking USP = MRP / Qty</p>
            </div>
            {getStatusIcon(results.rule_5_compliant)}
          </div>

          <div className={`p-4 rounded-lg border flex items-center justify-between ${getStatusColor(results.rule_7_compliant)}`}>
            <div>
              <p className="font-bold text-gray-800">Rule 7: Font Size Analysis</p>
              <p className="text-sm text-gray-600 mt-1">Legibility check: Font height must be {'>'}= 1.0mm</p>
            </div>
            {getStatusIcon(results.rule_7_compliant)}
          </div>
        </div>
      </div>

      {results.feedback?.length > 0 && (
        <div className="bg-orange-50 border border-orange-200 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-3">
            <AlertTriangle className="text-orange-600 w-5 h-5" />
            <h3 className="font-bold text-orange-800">Violations Detected</h3>
          </div>
          <ul className="list-disc pl-5 space-y-1">
            {results.feedback.map((f: string, i: number) => (
              <li key={i} className="text-sm text-orange-700">{f}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="bg-gray-100 p-3 border-b border-gray-200">
          <h3 className="font-bold text-gray-700">Extracted Evidence</h3>
        </div>
        <div className="p-4 grid grid-cols-2 gap-4">
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">MRP</p>
            <p className="text-lg font-bold text-gray-900 mt-1">{results.mrp?.raw_value || 'N/A'}</p>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">Net Quantity</p>
            <p className="text-lg font-bold text-gray-900 mt-1">{results.net_quantity?.raw_value || 'N/A'}</p>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 col-span-2">
            <p className="text-xs text-gray-500 uppercase font-bold">Unit Sale Price (USP)</p>
            <p className="text-lg font-bold text-gray-900 mt-1">{results.unit_sale_price?.raw_value || 'N/A'}</p>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 col-span-2">
            <p className="text-xs text-gray-500 uppercase font-bold">Manufacturer / Packer</p>
            <p className="text-sm font-semibold text-gray-900 mt-1">{results.manufacturer?.raw_value || 'N/A'}</p>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">Month of Packing</p>
            <p className="text-sm font-semibold text-gray-900 mt-1">{results.month_of_packing?.raw_value || 'N/A'}</p>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">Consumer Care</p>
            <p className="text-sm font-semibold text-gray-900 mt-1 truncate" title={results.consumer_care?.raw_value || ''}>
              {results.consumer_care?.raw_value || 'N/A'}
            </p>
          </div>
        </div>
      </div>

    </div>
  );
}
