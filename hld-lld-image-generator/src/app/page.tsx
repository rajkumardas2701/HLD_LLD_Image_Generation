'use client';

import { useState } from 'react';
import DiagramViewer from './components/DiagramViewer';

export default function Home() {
  const [topic, setTopic] = useState('');
  const [diagramType, setDiagramType] = useState('HLD');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [architectureData, setArchitectureData] = useState<any>(null);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/diagrams', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, diagramType }),
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.error) {
        throw new Error(data.error);
      }
      
      setArchitectureData(data);
    } catch (error) {
      console.error('Error generating diagram:', error);
      setError(error instanceof Error ? error.message : 'Failed to generate diagram');
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-8">
      <div className="max-w-full mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
            Architecture Diagram Generator
          </h1>
          <p className="text-slate-600 mb-6">
            Generate HLD/LLD diagrams using AI-powered architecture extraction
          </p>
          
          <div className="flex gap-4 mb-4">
            <input
              type="text"
              placeholder="Enter topic (e.g., Payment Gateway, Uber, Netflix)"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="flex-1 border border-slate-300 px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600 focus:border-transparent"
              disabled={loading}
            />
            
            <select
              value={diagramType}
              onChange={(e) => setDiagramType(e.target.value)}
              className="border border-slate-300 px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600 focus:border-transparent"
              disabled={loading}
            >
              <option value="HLD">High Level Design</option>
              <option value="LLD">Low Level Design</option>
            </select>
            
            <button
              onClick={handleGenerate}
              disabled={loading || !topic.trim()}
              className="bg-gradient-to-r from-purple-600 to-blue-600 text-white px-8 py-3 rounded-lg font-semibold disabled:opacity-50 disabled:cursor-not-allowed hover:shadow-lg transition-all duration-200 flex items-center gap-2"
            >
              {loading ? (
                <>
                  <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Generating...
                </>
              ) : (
                'Generate Diagram'
              )}
            </button>
          </div>
          
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-4">
              <strong className="font-semibold">Error:</strong> {error}
            </div>
          )}
        </div>
        
        {architectureData && (
          <div className="bg-white rounded-lg shadow-lg p-8">
            <div className="mb-4">
              <h2 className="text-2xl font-bold text-slate-800">
                {architectureData.topic} - {architectureData.diagramType}
              </h2>
              <p className="text-slate-600">
                Generated at: {new Date(architectureData.timestamp).toLocaleString()}
              </p>
            </div>
            <DiagramViewer architectureData={architectureData} />
          </div>
        )}
      </div>
    </main>
  );
}