import React, { useState } from 'react';
import './App.css';

// Types for API responses
interface Medication {
  drug_name: string;
  dosage?: string;
  confidence_score: number;
}

interface Alert {
  alert_type: string;
  severity: string;
  message: string;
  recommendation?: string;
  confidence_score: number;
}

interface AnalysisResult {
  prescription_id: string;
  risk_level: string;
  risk_score: number;
  confidence: number;
  medications: Medication[];
  alerts: Alert[];
  recommendations: string[];
  processing_time_ms: number;
  timestamp: string;
}

function App() {
  const [prescriptionText, setPrescriptionText] = useState('');
  const [patientAge, setPatientAge] = useState('');
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyzePrescription = async () => {
    if (!prescriptionText.trim()) {
      setError('Please enter prescription text');
      return;
    }

    setLoading(true);
    setError(null);
    setAnalysis(null);

    try {
      const response = await fetch('http://localhost:8003/api/v1/prescriptions/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          prescription_text: prescriptionText,
          patient_age: patientAge ? parseInt(patientAge) : null,
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const result = await response.json();
      setAnalysis(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel) {
      case 'CRITICAL': return 'bg-gradient-to-r from-red-600 to-red-700 text-white shadow-red-500/25';
      case 'HIGH': return 'bg-gradient-to-r from-orange-600 to-orange-700 text-white shadow-orange-500/25';
      case 'MEDIUM': return 'bg-gradient-to-r from-yellow-600 to-yellow-700 text-white shadow-yellow-500/25';
      case 'LOW': return 'bg-gradient-to-r from-green-600 to-green-700 text-white shadow-green-500/25';
      default: return 'bg-gradient-to-r from-gray-600 to-gray-700 text-white shadow-gray-500/25';
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'CRITICAL': return 'bg-red-900/20 border-red-500/30 text-red-300';
      case 'HIGH': return 'bg-orange-900/20 border-orange-500/30 text-orange-300';
      case 'MEDIUM': return 'bg-yellow-900/20 border-yellow-500/30 text-yellow-300';
      default: return 'bg-gray-900/20 border-gray-500/30 text-gray-300';
    }
  };

  const getRiskIcon = (riskLevel: string) => {
    switch (riskLevel) {
      case 'CRITICAL': return '🚨';
      case 'HIGH': return '⚠️';
      case 'MEDIUM': return '⚡';
      case 'LOW': return '✅';
      default: return '❓';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
      {/* Background Pattern */}
      <div className="absolute inset-0 opacity-10 pointer-events-none">
        <div className="absolute inset-0" style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%239C92AC' fill-opacity='0.4'%3E%3Ccircle cx='30' cy='30' r='4'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
          backgroundRepeat: 'repeat'
        }}></div>
      </div>
      
      <div className="relative z-10 p-8">
        <div className="max-w-6xl mx-auto">
          {/* Header */}
          <div className="text-center mb-12">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl shadow-lg mb-6">
              <img 
                src="/stethoscope.png" 
                alt="Medical Stethoscope" 
                className="w-12 h-12 object-contain"
              />
            </div>
            <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent mb-4">
              Medical Prescription AI
            </h1>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto">
              Advanced AI-powered prescription safety analysis using real medical datasets
            </p>

            <div className="flex items-center justify-center mt-4 space-x-6 text-sm text-gray-500">
              <div className="flex items-center">
                PGNO 293 
              </div>
            </div>
          </div>
          
          {/* Input Form */}
          <div className="bg-gray-800/50 backdrop-blur-sm rounded-3xl shadow-2xl border border-gray-700/50 p-8 mb-8">
            <div className="flex items-center mb-6">
              <div className="w-8 h-8 bg-gradient-to-r from-cyan-500 to-blue-500 rounded-lg flex items-center justify-center mr-3">
                <span className="text-white text-lg">📝</span>
              </div>
              <h2 className="text-2xl font-bold text-white">
                Prescription Safety Analysis
              </h2>
            </div>
            
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-3">
                  Prescription Details *
                </label>
                <textarea
                  rows={4}
                  value={prescriptionText}
                  onChange={(e) => setPrescriptionText(e.target.value)}
                  className="w-full px-4 py-4 bg-gray-900/50 border border-gray-600/50 rounded-2xl text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-transparent transition-all duration-200 resize-none"
                  placeholder="Enter prescription details (e.g., 'Patient 72-year-old with atrial fibrillation. Warfarin 10mg daily and Aspirin 325mg daily.')"
                />
              </div>
              
              <div>
                <label className="block text-sm font-semibold text-gray-300 mb-3">
                  Patient Age (optional)
                </label>
                <input
                  type="number"
                  value={patientAge}
                  onChange={(e) => setPatientAge(e.target.value)}
                  className="w-full px-4 py-4 bg-gray-900/50 border border-gray-600/50 rounded-2xl text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-transparent transition-all duration-200"
                  placeholder="e.g., 65"
                  min="0"
                  max="150"
                />
              </div>
              
              <button
                type="button"
                onClick={analyzePrescription}
                disabled={loading || !prescriptionText.trim()}
                className={`w-full py-4 px-6 rounded-2xl font-bold text-lg transition-all duration-200 transform hover:scale-[1.02] ${
                  loading || !prescriptionText.trim()
                    ? 'bg-gray-600 cursor-not-allowed opacity-50'
                    : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-lg hover:shadow-blue-500/25'
                } text-white`}
              >
                {loading ? (
                  <div className="flex items-center justify-center">
                    <div className="w-6 h-6 border-2 border-white/30 border-t-white rounded-full animate-spin mr-3"></div>
                    Analyzing...
                  </div>
                ) : (
                  <div className="flex items-center justify-center">
                    <span className="mr-2">🔍</span>
                    Analyze Prescription
                  </div>
                )}
              </button>
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-900/20 backdrop-blur-sm border border-red-500/30 text-red-300 px-6 py-4 rounded-2xl mb-8 flex items-center">
              <span className="mr-3 text-xl">❌</span>
              <div>
                <strong>Error:</strong> {error}
              </div>
            </div>
          )}

          {/* Analysis Results */}
          {analysis && (
            <div className="bg-gray-800/50 backdrop-blur-sm rounded-3xl shadow-2xl border border-gray-700/50 p-8 mb-8">
              <div className="flex items-center mb-6">
                <div className="w-8 h-8 bg-gradient-to-r from-green-500 to-emerald-500 rounded-lg flex items-center justify-center mr-3">
                  <span className="text-white text-lg">📊</span>
                </div>
                <h2 className="text-2xl font-bold text-white">Analysis Results</h2>
              </div>
              
              {/* Risk Level */}
              <div className="mb-8">
                <div className={`inline-flex items-center px-6 py-4 rounded-2xl font-bold text-xl shadow-xl ${getRiskColor(analysis.risk_level)}`}>
                  <span className="mr-3 text-2xl">{getRiskIcon(analysis.risk_level)}</span>
                  Risk Level: {analysis.risk_level}
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
                  <div className="bg-gray-900/30 rounded-xl p-4 border border-gray-600/30">
                    <div className="text-sm text-gray-400 mb-1">Risk Score</div>
                    <div className="text-2xl font-bold text-white">{(analysis.risk_score * 100).toFixed(1)}%</div>
                  </div>
                  <div className="bg-gray-900/30 rounded-xl p-4 border border-gray-600/30">
                    <div className="text-sm text-gray-400 mb-1">Confidence</div>
                    <div className="text-2xl font-bold text-white">{(analysis.confidence * 100).toFixed(1)}%</div>
                  </div>
                  <div className="bg-gray-900/30 rounded-xl p-4 border border-gray-600/30">
                    <div className="text-sm text-gray-400 mb-1">Processing Time</div>
                    <div className="text-2xl font-bold text-white">{analysis.processing_time_ms}ms</div>
                  </div>
                </div>
              </div>

              {/* Detected Medications */}
              {analysis.medications.length > 0 && (
                <div className="mb-8">
                  <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                    <span className="mr-2">💊</span>
                    Detected Medications
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {analysis.medications.map((med, index) => (
                      <div key={index} className="bg-gradient-to-r from-blue-900/20 to-cyan-900/20 backdrop-blur-sm p-5 rounded-2xl border border-blue-500/20">
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="font-bold text-white text-lg capitalize">{med.drug_name}</div>
                            {med.dosage && <div className="text-blue-300 text-sm">{med.dosage}</div>}
                          </div>
                          <div className="text-right">
                            <div className="text-xs text-gray-400">Confidence</div>
                            <div className="text-sm font-bold text-cyan-300">{(med.confidence_score * 100).toFixed(0)}%</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Alerts */}
              {analysis.alerts.length > 0 && (
                <div className="mb-8">
                  <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                    <span className="mr-2">🚨</span>
                    Safety Alerts
                  </h3>
                  <div className="space-y-4">
                    {analysis.alerts.map((alert, index) => (
                      <div key={index} className={`p-6 rounded-2xl border backdrop-blur-sm ${getSeverityColor(alert.severity)}`}>
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center mb-2">
                              <span className="px-3 py-1 rounded-full text-xs font-bold bg-current/20 mr-3">
                                {alert.severity}
                              </span>
                              <div className="font-bold">{alert.message}</div>
                            </div>
                            {alert.recommendation && (
                              <div className="text-sm opacity-80 mt-2">
                                <strong>Recommendation:</strong> {alert.recommendation}
                              </div>
                            )}
                          </div>
                          <div className="text-right ml-4">
                            <div className="text-xs opacity-60">Confidence</div>
                            <div className="text-sm font-bold">{(alert.confidence_score * 100).toFixed(0)}%</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Recommendations */}
              {analysis.recommendations.length > 0 && (
                <div className="mb-6">
                  <h3 className="text-xl font-bold text-white mb-4 flex items-center">
                    <span className="mr-2">💡</span>
                    Clinical Recommendations
                  </h3>
                  <div className="space-y-3">
                    {analysis.recommendations.map((rec, index) => (
                      <div key={index} className="flex items-start bg-gradient-to-r from-emerald-900/20 to-green-900/20 p-4 rounded-xl border border-green-500/20">
                        <div className="w-6 h-6 bg-gradient-to-r from-emerald-500 to-green-500 rounded-full flex items-center justify-center mr-3 mt-0.5 flex-shrink-0">
                          <span className="text-white text-xs">✓</span>
                        </div>
                        <span className="text-green-300">{rec}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Analysis Metadata */}
              <div className="text-xs text-gray-500 pt-6 border-t border-gray-700/50 grid grid-cols-1 md:grid-cols-2 gap-2">
                <div>Analysis ID: <span className="font-mono">{analysis.prescription_id}</span></div>
                <div className="md:text-right">Timestamp: {new Date(analysis.timestamp).toLocaleString()}</div>
              </div>
            </div>
          )}

          {/* Footer */}
          <div className="text-center text-gray-500 text-sm">
            <div className="bg-gray-800/30 backdrop-blur-sm rounded-2xl p-6 border border-gray-700/30">
              <div className="flex items-center justify-center mb-3">
                <span className="mr-2">⚠️</span>
                <span className="font-semibold">Educational Use Only</span>
              </div>
              <p>
                This system is for educational and research purposes only. 
                Always consult qualified healthcare professionals for medical decisions.
              </p>
              <div className="mt-4 text-xs text-gray-600">
                Built with RandomForest ML (95.4% accuracy) + Clinical Rules • 
                Processing 83,200+ drug interactions from real medical datasets
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;