'use client';

import React, { useState, useEffect } from 'react';
import ReactFlow, {
  Background,
  Controls,
  Node,
  Edge,
  MarkerType,
  useNodesState,
  useEdgesState,
  Handle,
  Position,
  BackgroundVariant,
} from 'reactflow';
import 'reactflow/dist/style.css';

interface LLDClassDiagramProps {
  architectureData: any;
}

// Custom class node (keeping the same as before)
function ClassNode({ data }: any) {
  const typeColors: Record<string, { bg: string; border: string }> = {
    class: { bg: '#dbeafe', border: '#2563eb' },
    controller: { bg: '#dbeafe', border: '#2563eb' },
    service: { bg: '#dcfce7', border: '#16a34a' },
    repository: { bg: '#f3e8ff', border: '#9333ea' },
    'domain model': { bg: '#fef3c7', border: '#ca8a04' },
    dto: { bg: '#fce7f3', border: '#db2777' },
    utility: { bg: '#f3f4f6', border: '#4b5563' },
    interface: { bg: '#dcfce7', border: '#16a34a' },
    abstract: { bg: '#f3e8ff', border: '#9333ea' },
    enum: { bg: '#fef3c7', border: '#ca8a04' },
  };

  const normalizedType = (data.type || 'class').toLowerCase();
  const colors = typeColors[normalizedType] || { bg: '#f3f4f6', border: '#4b5563' };

  return (
    <div 
      className="min-w-[500px] shadow-2xl rounded-xl"
      style={{
        backgroundColor: colors.bg,
        border: `4px solid ${colors.border}`,
      }}
    >
      <Handle type="target" position={Position.Top} className="w-5 h-5" />
      <Handle type="target" position={Position.Left} className="w-5 h-5" />
      
      <div 
        className="text-white p-4 text-center font-bold rounded-t-lg"
        style={{ backgroundColor: '#1e293b' }}
      >
        {data.type && <div className="text-base italic mb-1">«{data.type}»</div>}
        <div className="text-2xl font-bold">{data.name}</div>
      </div>

      {(data.extends || data.implements?.length > 0) && (
        <div 
          className="px-4 py-3 text-base border-b-2"
          style={{ backgroundColor: '#e2e8f0', borderColor: '#94a3b8' }}
        >
          {data.extends && <div className="font-semibold">extends: {data.extends}</div>}
          {data.implements?.length > 0 && (
            <div className="font-semibold">implements: {data.implements.join(', ')}</div>
          )}
        </div>
      )}

      {data.properties?.length > 0 && (
        <div 
          className="p-4 border-b-2"
          style={{ backgroundColor: '#ffffff', borderColor: '#94a3b8' }}
        >
          <div className="text-base font-bold text-slate-800 mb-3">Properties:</div>
          {data.properties.slice(0, 5).map((prop: any, idx: number) => {
            if (typeof prop === 'string') {
              return (
                <div key={idx} className="text-base font-mono py-1.5 leading-relaxed text-slate-900">
                  + <span className="font-bold">{prop}</span>
                </div>
              );
            } else {
              const visibility = prop.visibility === 'private' ? '- ' : prop.visibility === 'protected' ? '# ' : '+ ';
              return (
                <div key={idx} className="text-base font-mono py-1.5 leading-relaxed text-slate-900">
                  {visibility}
                  <span className="font-bold">{prop.name}</span>
                  {prop.type && <span className="text-slate-700">: {prop.type}</span>}
                </div>
              );
            }
          })}
          {data.properties.length > 5 && (
            <div className="text-sm text-slate-500 italic mt-2">
              ... {data.properties.length - 5} more properties
            </div>
          )}
        </div>
      )}

      {data.methods?.length > 0 && (
        <div 
          className="p-4 rounded-b-lg"
          style={{ backgroundColor: '#ffffff' }}
        >
          <div className="text-base font-bold text-slate-800 mb-3">Methods:</div>
          {data.methods.slice(0, 5).map((method: any, idx: number) => {
            if (typeof method === 'string') {
              return (
                <div key={idx} className="text-base font-mono py-1.5 leading-relaxed text-slate-900">
                  + <span className="font-bold">{method}</span>
                </div>
              );
            } else {
              const visibility = method.visibility === 'private' ? '- ' : method.visibility === 'protected' ? '# ' : '+ ';
              return (
                <div key={idx} className="text-base font-mono py-1.5 leading-relaxed text-slate-900">
                  {visibility}
                  <span className="font-bold">{method.name}</span>
                  <span className="text-slate-700">({method.parameters?.join(', ') || ''})</span>
                  {method.returnType && <span className="text-slate-700">: {method.returnType}</span>}
                </div>
              );
            }
          })}
          {data.methods.length > 5 && (
            <div className="text-sm text-slate-500 italic mt-2">
              ... {data.methods.length - 5} more methods
            </div>
          )}
        </div>
      )}
      
      <Handle type="source" position={Position.Bottom} className="w-5 h-5" />
      <Handle type="source" position={Position.Right} className="w-5 h-5" />
    </div>
  );
}

const nodeTypes = {
  classNode: ClassNode,
};

export default function LLDClassDiagram({ architectureData }: LLDClassDiagramProps) {
  const [activeTab, setActiveTab] = useState<'classes' | 'database' | 'api' | 'sequences' | 'patterns' | 'sources'>('classes');
  
  const classes = architectureData?.architecture?.classes || [];
  const relationships = architectureData?.architecture?.relationships || [];
  const databaseSchema = architectureData?.architecture?.database_schema || [];
  const apiEndpoints = architectureData?.architecture?.api_endpoints || [];
  const sequenceDiagrams = architectureData?.architecture?.sequence_diagrams || [];
  const designPatterns = architectureData?.architecture?.design_patterns || [];
  const sources = architectureData?.sources || [];

  // Transform classes into nodes
  const initialNodes: Node[] = classes.map((cls: any, i: number) => {
    // Convert properties from object to array format
    let properties = cls.properties || [];
    if (!Array.isArray(properties) && typeof properties === 'object') {
      properties = Object.entries(properties).map(([name, type]) => ({
        name,
        type: type as string,
        visibility: 'public'
      }));
    }

    // Convert methods from object to array format
    let methods = cls.methods || [];
    if (!Array.isArray(methods) && typeof methods === 'object') {
      methods = Object.entries(methods).map(([name, returnType]) => ({
        name,
        returnType: returnType as string,
        parameters: [],
        visibility: 'public'
      }));
    }

    return {
      id: cls.name,
      type: 'classNode',
      data: {
        name: cls.name,
        type: cls.type,
        description: cls.description,
        properties: properties,
        methods: methods,
        implements: cls.implements || [],
        extends: cls.extends,
      },
      position: { x: (i % 3) * 650 + 80, y: Math.floor(i / 3) * 700 + 80 },
    };
  });

  const getEdgeStyle = (type: string) => {
    const styles: Record<string, any> = {
      implements: { stroke: '#22c55e', strokeDasharray: '8 8', strokeWidth: 4 },
      extends: { stroke: '#3b82f6', strokeWidth: 5 },
      uses: { stroke: '#64748b', strokeDasharray: '4 4', strokeWidth: 4 },
      association: { stroke: '#64748b', strokeDasharray: '4 4', strokeWidth: 4 },
      hasmany: { stroke: '#f59e0b', strokeWidth: 4 },
      hasone: { stroke: '#8b5cf6', strokeWidth: 4 },
      aggregates: { stroke: '#ec4899', strokeDasharray: '6 6', strokeWidth: 4 },
      aggregation: { stroke: '#ec4899', strokeDasharray: '6 6', strokeWidth: 4 },
      composes: { stroke: '#dc2626', strokeWidth: 5 },
    };
    return styles[type?.toLowerCase()] || { stroke: '#999', strokeWidth: 4 };
  };

  const getEdgeLabel = (rel: any) => {
    if (rel.type && rel.cardinality) {
      return `${rel.type} (${rel.cardinality})`;
    } else if (rel.type) {
      return rel.type;
    }
    return 'uses';
  };

  const initialEdges: Edge[] = relationships.map((rel: any, i: number) => {
    const relType = rel.type?.toLowerCase() || 'uses';
    
    return {
      id: `e${i}`,
      source: rel.from,
      target: rel.to,
      label: getEdgeLabel(rel),
      type: 'smoothstep',
      animated: relType === 'uses' || relType === 'association',
      markerEnd: {
        type: relType === 'implements' || relType === 'extends' 
          ? MarkerType.ArrowClosed 
          : MarkerType.Arrow,
        color: getEdgeStyle(relType).stroke,
        width: 25,
        height: 25,
      },
      style: getEdgeStyle(relType),
      labelStyle: {
        fill: getEdgeStyle(relType).stroke,
        fontWeight: 800,
        fontSize: 16,
      },
      labelBgStyle: {
        fill: 'white',
        fillOpacity: 0.95,
      },
    };
  });

  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);

  // Update nodes and edges when architectureData changes
  useEffect(() => {
    // Transform classes into nodes
    const updatedNodes: Node[] = classes.map((cls: any, i: number) => {
      // Convert properties from object to array format
      let properties = cls.properties || [];
      if (!Array.isArray(properties) && typeof properties === 'object') {
        properties = Object.entries(properties).map(([name, type]) => ({
          name,
          type: type as string,
          visibility: 'public'
        }));
      }

      // Convert methods from object to array format
      let methods = cls.methods || [];
      if (!Array.isArray(methods) && typeof methods === 'object') {
        methods = Object.entries(methods).map(([name, returnType]) => ({
          name,
          returnType: returnType as string,
          parameters: [],
          visibility: 'public'
        }));
      }

      return {
        id: cls.name,
        type: 'classNode',
        data: {
          name: cls.name,
          type: cls.type,
          description: cls.description,
          properties: properties,
          methods: methods,
          implements: cls.implements || [],
          extends: cls.extends,
        },
        position: { x: (i % 3) * 650 + 80, y: Math.floor(i / 3) * 700 + 80 },
      };
    });

    const updatedEdges: Edge[] = relationships.map((rel: any, i: number) => {
      const relType = rel.type?.toLowerCase() || 'uses';
      
      return {
        id: `e${i}`,
        source: rel.from,
        target: rel.to,
        label: getEdgeLabel(rel),
        type: 'smoothstep',
        animated: relType === 'uses' || relType === 'association',
        markerEnd: {
          type: relType === 'implements' || relType === 'extends' 
            ? MarkerType.ArrowClosed 
            : MarkerType.Arrow,
          color: getEdgeStyle(relType).stroke,
          width: 25,
          height: 25,
        },
        style: getEdgeStyle(relType),
        labelStyle: {
          fill: getEdgeStyle(relType).stroke,
          fontWeight: 800,
          fontSize: 16,
        },
        labelBgStyle: {
          fill: 'white',
          fillOpacity: 0.95,
        },
      };
    });

    setNodes(updatedNodes);
    setEdges(updatedEdges);
  }, [architectureData, classes, relationships, setNodes, setEdges]);

  const tabs = [
    { id: 'classes', label: '🏗️ Classes', count: classes.length },
    { id: 'database', label: '🗄️ Database', count: databaseSchema.length },
    { id: 'api', label: '🔌 API Endpoints', count: apiEndpoints.length },
    { id: 'sequences', label: '🔄 Sequences', count: sequenceDiagrams.length },
    { id: 'patterns', label: '🎨 Patterns', count: designPatterns.length },
    { id: 'sources', label: '📚 Sources', count: sources.length },
  ];

  return (
    <div className="space-y-6">
      {/* Stats Panel */}
      <div className="bg-gradient-to-r from-purple-50 to-blue-50 rounded-xl p-6 border-2 border-purple-300">
        <h3 className="text-2xl font-bold text-slate-900 mb-4">📊 Low-Level Design Overview</h3>
        <div className="grid grid-cols-6 gap-4 text-base">
          <div className="text-center">
            <div className="font-bold text-purple-600 text-3xl">{classes.length}</div>
            <div className="text-slate-700 text-sm mt-1">Classes</div>
          </div>
          <div className="text-center">
            <div className="font-bold text-blue-600 text-3xl">{relationships.length}</div>
            <div className="text-slate-700 text-sm mt-1">Relationships</div>
          </div>
          <div className="text-center">
            <div className="font-bold text-green-600 text-3xl">{databaseSchema.length}</div>
            <div className="text-slate-700 text-sm mt-1">DB Tables</div>
          </div>
          <div className="text-center">
            <div className="font-bold text-orange-600 text-3xl">{apiEndpoints.length}</div>
            <div className="text-slate-700 text-sm mt-1">API Endpoints</div>
          </div>
          <div className="text-center">
            <div className="font-bold text-pink-600 text-3xl">{designPatterns.length}</div>
            <div className="text-slate-700 text-sm mt-1">Patterns</div>
          </div>
          <div className="text-center">
            <div className="font-bold text-indigo-600 text-3xl">{sources.length}</div>
            <div className="text-slate-700 text-sm mt-1">Sources</div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b-2 border-slate-300 pb-2 flex-wrap">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`px-6 py-3 rounded-t-lg font-semibold text-base transition-all ${
              activeTab === tab.id
                ? 'bg-slate-800 text-white shadow-lg'
                : 'bg-slate-200 text-slate-700 hover:bg-slate-300'
            }`}
          >
            {tab.label} <span className="ml-2 text-sm">({tab.count})</span>
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="min-h-[800px]">
        {/* Classes Tab - Same as before */}
        {activeTab === 'classes' && (
          <div className="w-full h-[1000px] border-4 border-slate-400 rounded-xl overflow-hidden bg-gray-50 relative">
            <ReactFlow 
              nodes={nodes} 
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              nodeTypes={nodeTypes}
              fitView
              attributionPosition="bottom-left"
              minZoom={0.05}
              maxZoom={1.2}
              defaultViewport={{ x: 0, y: 0, zoom: 0.5 }}
            >
              <Background color="#cbd5e1" gap={25} variant={BackgroundVariant.Dots} size={2} />
              <Controls />
            </ReactFlow>

            {/* <div className="absolute top-6 right-6 bg-white p-6 rounded-xl shadow-2xl z-10 max-w-sm border-4 border-slate-400">
              <h4 className="font-bold text-lg mb-4 text-slate-900">Class Types</h4>
              <div className="space-y-3 text-base">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-blue-100 border-4 border-blue-600 rounded"></div>
                  <span className="font-semibold">Controller</span>
                </div>
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-green-100 border-4 border-green-600 rounded"></div>
                  <span className="font-semibold">Service</span>
                </div>
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-purple-100 border-4 border-purple-600 rounded"></div>
                  <span className="font-semibold">Repository</span>
                </div>
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-yellow-100 border-4 border-yellow-600 rounded"></div>
                  <span className="font-semibold">Model</span>
                </div>
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-pink-100 border-4 border-pink-600 rounded"></div>
                  <span className="font-semibold">DTO</span>
                </div>
              </div>
            </div> */}
          </div>
        )}

        {/* Database Schema Tab - FIXED to handle both formats */}
        {activeTab === 'database' && (
          <div className="space-y-6">
            {databaseSchema.length === 0 ? (
              <div className="bg-green-50 border-4 border-green-300 rounded-xl p-12 text-center">
                <div className="text-6xl mb-4">🗄️</div>
                <h3 className="text-2xl font-bold text-slate-800 mb-3">No Database Schema Available</h3>
              </div>
            ) : (
              databaseSchema.map((table: any, idx: number) => {
                const tableName = table.table || table.table_name;
                return (
                  <div key={idx} className="bg-white border-4 border-green-600 rounded-xl p-6 shadow-xl">
                    <h3 className="text-2xl font-bold text-slate-900 mb-4 flex items-center gap-3">
                      <span className="bg-green-600 text-white px-4 py-2 rounded-lg">📊 {tableName}</span>
                    </h3>
                    
                    <div className="overflow-x-auto">
                      <table className="w-full border-collapse">
                        <thead>
                          <tr className="bg-slate-800 text-white">
                            <th className="p-4 text-left text-base font-bold border-2 border-slate-600">Column Name</th>
                            <th className="p-4 text-left text-base font-bold border-2 border-slate-600">Data Type</th>
                            <th className="p-4 text-left text-base font-bold border-2 border-slate-600">Constraints</th>
                          </tr>
                        </thead>
                        <tbody>
                          {table.columns?.map((col: any, colIdx: number) => (
                            <tr key={colIdx} className="border-b-2 border-slate-200 hover:bg-slate-50">
                              <td className="p-4 font-mono text-base font-bold border-2 border-slate-200">
                                {typeof col === 'string' ? col : col.name}
                              </td>
                              <td className="p-4 font-mono text-base text-blue-700 border-2 border-slate-200">
                                {typeof col === 'object' ? col.type : 'VARCHAR'}
                              </td>
                              <td className="p-4 font-mono text-sm text-slate-600 border-2 border-slate-200">
                                {typeof col === 'object' ? (Array.isArray(col.constraints) ? col.constraints.join(', ') : col.constraints || '') : ''}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>

                    {table.indexes && table.indexes.length > 0 && (
                      <div className="mt-4 bg-yellow-50 p-4 rounded-lg border-2 border-yellow-400">
                        <h4 className="font-bold text-base text-slate-800 mb-2">🔍 Indexes:</h4>
                        <div className="flex flex-wrap gap-2">
                          {table.indexes.map((idx: string, i: number) => (
                            <span key={i} className="bg-yellow-200 px-3 py-1 rounded-full text-sm font-mono font-semibold">
                              {idx}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>
        )}

        {/* API Endpoints Tab - FIXED to handle both formats */}
        {activeTab === 'api' && (
          <div className="space-y-4">
            {apiEndpoints.length === 0 ? (
              <div className="bg-orange-50 border-4 border-orange-300 rounded-xl p-12 text-center">
                <div className="text-6xl mb-4">🔌</div>
                <h3 className="text-2xl font-bold text-slate-800 mb-3">No API Endpoints Available</h3>
              </div>
            ) : (
              apiEndpoints.map((endpoint: any, idx: number) => {
                const methodColors: Record<string, string> = {
                  GET: 'bg-green-600',
                  POST: 'bg-blue-600',
                  PUT: 'bg-orange-600',
                  DELETE: 'bg-red-600',
                  PATCH: 'bg-purple-600',
                };

                const path = endpoint.path || endpoint.endpoint;
                const method = endpoint.method || 'GET';

                return (
                  <div key={idx} className="bg-white border-4 border-slate-300 rounded-xl p-6 shadow-xl">
                    <div className="flex items-center gap-4 mb-4 flex-wrap">
                      <span className={`${methodColors[method] || 'bg-gray-600'} text-white px-4 py-2 rounded-lg font-bold text-base`}>
                        {method}
                      </span>
                      <code className="text-xl font-mono font-bold text-slate-900">{path}</code>
                      {endpoint.authentication && endpoint.authentication !== 'none' && (
                        <span className="bg-yellow-100 text-yellow-800 px-3 py-1 rounded-full text-sm font-semibold border-2 border-yellow-400">
                          🔒 Auth Required
                        </span>
                      )}
                    </div>

                    {endpoint.description && (
                      <p className="text-base text-slate-700 mb-4">{endpoint.description}</p>
                    )}

                    <div className="grid grid-cols-2 gap-4">
                      {endpoint.requestBody && Object.keys(endpoint.requestBody).length > 0 && (
                        <div className="bg-blue-50 p-4 rounded-lg border-2 border-blue-300">
                          <h4 className="font-bold text-base text-slate-800 mb-2">📥 Request Body:</h4>
                          <pre className="text-sm font-mono bg-white p-3 rounded border border-blue-200 overflow-x-auto">
                            {JSON.stringify(endpoint.requestBody, null, 2)}
                          </pre>
                        </div>
                      )}

                      {endpoint.responseBody && Object.keys(endpoint.responseBody).length > 0 && (
                        <div className="bg-green-50 p-4 rounded-lg border-2 border-green-300">
                          <h4 className="font-bold text-base text-slate-800 mb-2">📤 Response Body:</h4>
                          <pre className="text-sm font-mono bg-white p-3 rounded border border-green-200 overflow-x-auto">
                            {JSON.stringify(endpoint.responseBody, null, 2)}
                          </pre>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })
            )}
          </div>
        )}

        {/* Sequence Diagrams Tab - FIXED to handle both formats */}
        {activeTab === 'sequences' && (
          <div className="space-y-8">
            {sequenceDiagrams.length === 0 ? (
              <div className="bg-purple-50 border-4 border-purple-300 rounded-xl p-12 text-center">
                <div className="text-6xl mb-4">🔄</div>
                <h3 className="text-2xl font-bold text-slate-800 mb-3">No Sequence Diagrams Available</h3>
              </div>
            ) : (
              sequenceDiagrams.map((seq: any, idx: number) => {
                const flowName = seq.flow_name || seq.name;
                const steps = seq.steps || [];
                
                return (
                  <div key={idx} className="bg-white border-4 border-purple-600 rounded-xl p-6 shadow-xl">
                    <h3 className="text-2xl font-bold text-slate-900 mb-6">{flowName}</h3>
                    
                    <div className="space-y-2">
                      {steps.map((step: any, stepIdx: number) => {
                        // Handle both string and object formats
                        if (typeof step === 'string') {
                          return (
                            <div key={stepIdx} className="flex items-center gap-4 p-4 bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg border-2 border-purple-200">
                              <div className="bg-purple-600 text-white w-10 h-10 rounded-full flex items-center justify-center font-bold text-base">
                                {stepIdx + 1}
                              </div>
                              <div className="flex-1">
                                <div className="text-base font-mono text-slate-900">{step}</div>
                              </div>
                            </div>
                          );
                        } else {
                          return (
                            <div key={stepIdx} className="flex items-center gap-4 p-4 bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg border-2 border-purple-200">
                              <div className="bg-purple-600 text-white w-10 h-10 rounded-full flex items-center justify-center font-bold text-base">
                                {stepIdx + 1}
                              </div>
                              <div className="flex-1">
                                <div className="flex items-center gap-3 text-base">
                                  <span className="font-bold text-purple-700">{step.actor}</span>
                                  <span className="text-2xl">→</span>
                                  <span className="font-mono text-slate-900">{step.action}</span>
                                  <span className="text-2xl">→</span>
                                  <span className="font-bold text-blue-700">{step.target}</span>
                                </div>
                              </div>
                            </div>
                          );
                        }
                      })}
                    </div>
                  </div>
                );
              })
            )}
          </div>
        )}

        {/* Design Patterns Tab - FIXED to handle both formats */}
        {activeTab === 'patterns' && (
          <div className="space-y-6">
            {designPatterns.length === 0 ? (
              <div className="bg-pink-50 border-4 border-pink-300 rounded-xl p-12 text-center">
                <div className="text-6xl mb-4">🎨</div>
                <h3 className="text-2xl font-bold text-slate-800 mb-3">No Design Patterns Available</h3>
              </div>
            ) : (
              designPatterns.map((pattern: any, idx: number) => {
                // Handle both string and object formats
                if (typeof pattern === 'string') {
                  return (
                    <div key={idx} className="bg-white border-4 border-pink-600 rounded-xl p-6 shadow-xl">
                      <div className="flex items-center gap-3">
                        <span className="text-3xl">🎨</span>
                        <p className="text-lg text-slate-900 font-semibold">{pattern}</p>
                      </div>
                    </div>
                  );
                } else {
                  return (
                    <div key={idx} className="bg-white border-4 border-pink-600 rounded-xl p-6 shadow-xl">
                      <h3 className="text-2xl font-bold text-slate-900 mb-4 flex items-center gap-3">
                        <span className="bg-pink-600 text-white px-4 py-2 rounded-lg">🎨 {pattern.pattern}</span>
                      </h3>
                      
                      <p className="text-base text-slate-700 mb-4 leading-relaxed">{pattern.usage}</p>

                      {pattern.classes && pattern.classes.length > 0 && (
                        <div className="bg-pink-50 p-4 rounded-lg border-2 border-pink-300">
                          <h4 className="font-bold text-base text-slate-800 mb-3">Classes using this pattern:</h4>
                          <div className="flex flex-wrap gap-2">
                            {pattern.classes.map((cls: string, i: number) => (
                              <span key={i} className="bg-pink-200 px-4 py-2 rounded-lg text-base font-mono font-semibold">
                                {cls}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  );
                }
              })
            )}
          </div>
        )}

        {/* NEW: Sources Tab */}
        {activeTab === 'sources' && (
          <div className="space-y-4">
            {sources.length === 0 ? (
              <div className="bg-indigo-50 border-4 border-indigo-300 rounded-xl p-12 text-center">
                <div className="text-6xl mb-4">📚</div>
                <h3 className="text-2xl font-bold text-slate-800 mb-3">No Sources Available</h3>
              </div>
            ) : (
              <div className="bg-white border-4 border-indigo-600 rounded-xl p-6 shadow-xl">
                <h3 className="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-3">
                  <span className="text-3xl">📚</span>
                  Scraped Sources ({sources.length})
                </h3>
                
                <div className="space-y-4">
                  {sources.map((source: any, idx: number) => (
                    <div key={idx} className="bg-gradient-to-r from-indigo-50 to-purple-50 p-5 rounded-lg border-2 border-indigo-300 hover:border-indigo-500 transition-all">
                      <div className="flex items-start gap-4">
                        <div className="bg-indigo-600 text-white w-10 h-10 rounded-full flex items-center justify-center font-bold text-lg flex-shrink-0">
                          {idx + 1}
                        </div>
                        <div className="flex-1">
                          <h4 className="text-lg font-bold text-slate-900 mb-2">{source.title}</h4>
                          <a 
                            href={source.url} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="text-base text-blue-600 hover:text-blue-800 underline font-mono break-all"
                          >
                            {source.url}
                          </a>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}