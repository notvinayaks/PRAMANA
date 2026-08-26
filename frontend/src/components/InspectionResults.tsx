'use client';

import { useState } from 'react';
import { CheckCircle2, XCircle, AlertTriangle, ShieldCheck, Edit3, Save, X } from 'lucide-react';

export default function InspectionResults({ 
  results, 
  onUpdate 
}: { 
  results: any,
  onUpdate?: (updatedResults: any) => void
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [editForm, setEditForm] = useState({
    mrp: results?.mrp?.raw_value || '',
    net_quantity: results?.net_quantity?.raw_value || '',
    unit_sale_price: results?.unit_sale_price?.raw_value || '',
    manufacturer: results?.manufacturer?.raw_value || '',
    month_of_packing: results?.month_of_packing?.raw_value || '',
    consumer_care: results?.consumer_care?.raw_value || '',
  });
  const [isSaving, setIsSaving] = useState(false);

  if (!results) return null;

  const getStatusIcon = (isCompliant: boolean) => 
    isCompliant ? <CheckCircle2 className="text-green-500 w-6 h-6" /> : <XCircle className="text-red-500 w-6 h-6" />;

  const getStatusColor = (isCompliant: boolean) =>
    isCompliant ? "bg-green-50 border-green-200" : "bg-red-50 border-red-200";

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const token = localStorage.getItem("token");
      const res = await fetch(`http://127.0.0.1:8000/api/inspections/${results.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(editForm)
      });
      if (res.ok) {
        const data = await res.json();
        setIsEditing(false);
        if (onUpdate) onUpdate(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="w-full space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="bg-slate-800 p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <ShieldCheck className="text-emerald-400 w-6 h-6" />
            <h2 className="text-lg font-bold text-white">Statutory Rules Evaluation</h2>
          </div>
          <span className={`px-3 py-1 rounded-full text-xs font-bold ${results.is_compliant ? 'bg-green-500 text-white' : 'bg-red-500 text-white'}`}>
            {results.is_compliant ? 'COMPLIANT' : 'NON-COMPLIANT'}
          </span>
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
        <div className="bg-gray-100 p-3 border-b border-gray-200 flex justify-between items-center">
          <h3 className="font-bold text-gray-700">Extracted Evidence</h3>
          {!isEditing ? (
            <button onClick={() => setIsEditing(true)} className="flex items-center gap-1 text-sm text-blue-600 hover:text-blue-800 font-medium">
              <Edit3 className="w-4 h-4" /> Edit
            </button>
          ) : (
            <div className="flex gap-2">
              <button onClick={() => setIsEditing(false)} className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 font-medium">
                <X className="w-4 h-4" /> Cancel
              </button>
              <button onClick={handleSave} disabled={isSaving} className="flex items-center gap-1 text-sm text-white bg-blue-600 px-3 py-1 rounded-md hover:bg-blue-700 font-medium disabled:opacity-50">
                <Save className="w-4 h-4" /> {isSaving ? 'Saving...' : 'Save & Recalculate'}
              </button>
            </div>
          )}
        </div>
        
        <div className="p-4 grid grid-cols-2 gap-4">
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">MRP</p>
            {isEditing ? (
              <input type="text" className="w-full mt-1 border p-1 rounded" value={editForm.mrp} onChange={(e) => setEditForm({...editForm, mrp: e.target.value})} />
            ) : (
              <p className="text-lg font-bold text-gray-900 mt-1">{results.mrp?.raw_value || 'N/A'}</p>
            )}
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">Net Quantity</p>
            {isEditing ? (
              <input type="text" className="w-full mt-1 border p-1 rounded" value={editForm.net_quantity} onChange={(e) => setEditForm({...editForm, net_quantity: e.target.value})} />
            ) : (
              <p className="text-lg font-bold text-gray-900 mt-1">{results.net_quantity?.raw_value || 'N/A'}</p>
            )}
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 col-span-2">
            <p className="text-xs text-gray-500 uppercase font-bold">Unit Sale Price (USP)</p>
            {isEditing ? (
              <input type="text" className="w-full mt-1 border p-1 rounded" value={editForm.unit_sale_price} onChange={(e) => setEditForm({...editForm, unit_sale_price: e.target.value})} />
            ) : (
              <p className="text-lg font-bold text-gray-900 mt-1">{results.unit_sale_price?.raw_value || 'N/A'}</p>
            )}
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 col-span-2">
            <p className="text-xs text-gray-500 uppercase font-bold">Manufacturer / Packer</p>
            {isEditing ? (
              <textarea className="w-full mt-1 border p-1 rounded" rows={2} value={editForm.manufacturer} onChange={(e) => setEditForm({...editForm, manufacturer: e.target.value})} />
            ) : (
              <p className="text-sm font-semibold text-gray-900 mt-1">{results.manufacturer?.raw_value || 'N/A'}</p>
            )}
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">Month of Packing</p>
            {isEditing ? (
              <input type="text" className="w-full mt-1 border p-1 rounded" value={editForm.month_of_packing} onChange={(e) => setEditForm({...editForm, month_of_packing: e.target.value})} />
            ) : (
              <p className="text-sm font-semibold text-gray-900 mt-1">{results.month_of_packing?.raw_value || 'N/A'}</p>
            )}
          </div>
          <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
            <p className="text-xs text-gray-500 uppercase font-bold">Consumer Care</p>
            {isEditing ? (
              <textarea className="w-full mt-1 border p-1 rounded" rows={2} value={editForm.consumer_care} onChange={(e) => setEditForm({...editForm, consumer_care: e.target.value})} />
            ) : (
              <p className="text-sm font-semibold text-gray-900 mt-1 truncate" title={results.consumer_care?.raw_value || ''}>
                {results.consumer_care?.raw_value || 'N/A'}
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
