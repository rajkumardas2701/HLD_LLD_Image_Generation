'use client';

import React, { useEffect, useState, useCallback } from 'react';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  Node,
  Edge,
  MarkerType,
  useNodesState,
  useEdgesState,
  Handle,
  Position,
  BackgroundVariant,
  NodeMouseHandler,
  EdgeMouseHandler,
} from 'reactflow';
import 'reactflow/dist/style.css';

interface HLDDiagramViewerProps {
  architectureData: any;
}

// Custom Node Component
function CustomNode({ data }: any) {
  const iconMap: Record<string, string> = {
    database: '🗄️',
    cache: '⚡',
    service: '⚙️',
    gateway: '🚪',
    queue: '📥',
    client: '💻',
    loadbalancer: '⚖️',
    server: '🖥️',
    api: '🔌',
  };
  
  const icon = iconMap[data.type] || '📦';
  
  return (
    <div className="px-4 py-3 border-2 border-slate-800 rounded-lg bg-white shadow-lg">
      <Handle type="target" position={Position.Top} className="w-3 h-3" id="top" />
      <Handle type="target" position={Position.Left} className="w-3 h-3" id="left" />
      <Handle type="target" position={Position.Bottom} className="w-3 h-3" id="bottom" />
      <Handle type="target" position={Position.Right} className="w-3 h-3" id="right" />
      
      <div className="text-center">
        <div className="text-3xl mb-2">{icon}</div>
        <div className="font-bold text-sm">{data.label}</div>
        <div className="text-xs text-slate-600 italic">[{data.type}]</div>
        {data.technology && (
          <div className="text-xs text-slate-500 mt-1">{data.technology}</div>
        )}
      </div>
      
      <Handle type="source" position={Position.Bottom} className="w-3 h-3" id="bottom" />
      <Handle type="source" position={Position.Right} className="w-3 h-3" id="right" />
      <Handle type="source" position={Position.Top} className="w-3 h-3" id="top" />
      <Handle type="source" position={Position.Left} className="w-3 h-3" id="left" />
    </div>
  );
}

const nodeTypes = {
  custom: CustomNode,
};

export default function HLDDiagramViewer({ architectureData }: HLDDiagramViewerProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [highlightedNodes, setHighlightedNodes] = useState<Set<string>>(new Set());
  const [highlightedEdges, setHighlightedEdges] = useState<Set<string>>(new Set());
  const [showFlowPanel, setShowFlowPanel] = useState(false);
  const [selectedFlow, setSelectedFlow] = useState(0);
  const [currentStep, setCurrentStep] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [showInfo, setShowInfo] = useState(false);
  
  // Hover state
  const [hoveredNode, setHoveredNode] = useState<Node | null>(null);
  const [hoveredEdge, setHoveredEdge] = useState<Edge | null>(null);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });

  const dataFlows = architectureData?.architecture?.data_flows || [];
  const keyFeatures = architectureData?.architecture?.key_features || [];
  const scalabilityConsiderations = architectureData?.architecture?.scalability_considerations || [];
  const technologies = architectureData?.architecture?.technologies || [];
  const sources = architectureData?.sources || [];

  useEffect(() => {
    if (architectureData?.architecture) {
      const { components, relationships } = architectureData.architecture;
      
      // Create nodes
      const flowNodes: Node[] = components.map((comp: any, i: number) => ({
        id: comp.name,
        type: 'custom',
        data: { 
          label: comp.name,
          description: comp.description,
          technology: comp.technology,
          type: comp.type
        },
        position: { 
          x: (i % 4) * 320 + 50, 
          y: Math.floor(i / 4) * 220 + 50 
        },
      }));
      
      // Create edges
      const flowEdges: Edge[] = relationships.map((rel: any, i: number) => ({
        id: `e${i}`,
        source: rel.from,
        target: rel.to,
        sourceHandle: getHandleForType(rel.type).source,
        targetHandle: getHandleForType(rel.type).target,
        label: rel.type,
        animated: true,
        type: 'smoothstep',
        data: {
          description: rel.description,
          protocol: rel.protocol,
        },
        markerEnd: { 
          type: MarkerType.ArrowClosed,
          color: getColorForEdgeType(rel.type),
        },
        style: { 
          strokeWidth: 2,
          stroke: getColorForEdgeType(rel.type),
        },
        labelStyle: {
          fill: getColorForEdgeType(rel.type),
          fontWeight: 600,
          fontSize: 11,
        },
        labelBgStyle: {
          fill: 'white',
          fillOpacity: 0.9,
        },
      }));
      
      setNodes(flowNodes);
      setEdges(flowEdges);
    }
  }, [architectureData, setNodes, setEdges]);

  const getHandleForType = (type: string) => {
    const handleMap: Record<string, { source: string; target: string }> = {
      calls: { source: 'right', target: 'left' },
      stores: { source: 'bottom', target: 'top' },
      retrieves: { source: 'top', target: 'bottom' },
      publishes: { source: 'right', target: 'left' },
      connects: { source: 'left', target: 'right' },
      uploads: { source: 'bottom', target: 'top' },
      routes: { source: 'bottom', target: 'top' },
    };
    return handleMap[type] || { source: 'right', target: 'left' };
  };

  const getColorForEdgeType = (type: string) => {
    const colorMap: Record<string, string> = {
      calls: '#4A90E2',
      stores: '#F5A623',
      retrieves: '#7ED321',
      publishes: '#BD10E0',
      subscribes: '#F8E71C',
      connects: '#50E3C2',
      uploads: '#FF6B6B',
      sends: '#4ECDC4',
      updates: '#3C5258',
      routes: '#9B59B6',
    };
    return colorMap[type] || '#999';
  };

  const parseStepComponents = useCallback((stepText: string) => {
    const componentNames: string[] = [];
    nodes.forEach(node => {
      if (stepText.toLowerCase().includes(node.data.label.toLowerCase())) {
        componentNames.push(node.id);
      }
    });
    return componentNames;
  }, [nodes]);

  const findEdgeBetweenComponents = useCallback((comp1: string, comp2: string) => {
    return edges.find(edge => 
      (edge.source === comp1 && edge.target === comp2) ||
      (edge.source === comp2 && edge.target === comp1)
    );
  }, [edges]);

  const highlightStep = useCallback((stepIndex: number) => {
    if (dataFlows.length === 0 || !dataFlows[selectedFlow]) return;
    const flow = dataFlows[selectedFlow];
    const step = flow.steps[stepIndex];
    if (!step) return;

    const components = parseStepComponents(step);
    const newHighlightedNodes = new Set(components);
    const newHighlightedEdges = new Set<string>();

    for (let i = 0; i < components.length - 1; i++) {
      const edge = findEdgeBetweenComponents(components[i], components[i + 1]);
      if (edge) {
        newHighlightedEdges.add(edge.id);
      }
    }

    setHighlightedNodes(newHighlightedNodes);
    setHighlightedEdges(newHighlightedEdges);
  }, [selectedFlow, dataFlows, parseStepComponents, findEdgeBetweenComponents]);

  useEffect(() => {
    highlightStep(currentStep);
  }, [currentStep, selectedFlow, highlightStep]);

  useEffect(() => {
    if (isPlaying && dataFlows.length > 0) {
      const flow = dataFlows[selectedFlow];
      if (currentStep < flow.steps.length - 1) {
        const timer = setTimeout(() => {
          setCurrentStep(currentStep + 1);
        }, 2000);
        return () => clearTimeout(timer);
      } else {
        setIsPlaying(false);
      }
    }
  }, [isPlaying, currentStep, selectedFlow, dataFlows]);

  const processedNodes = nodes.map(node => ({
    ...node,
    className: highlightedNodes.has(node.id) 
      ? 'scale-110 drop-shadow-2xl transition-all duration-300' 
      : 'transition-all duration-300',
  }));

  const processedEdges = edges.map(edge => ({
    ...edge,
    style: {
      ...edge.style,
      strokeWidth: highlightedEdges.has(edge.id) ? 5 : 2,
      filter: highlightedEdges.has(edge.id) ? 'drop-shadow(0 0 8px rgba(102, 126, 234, 0.6))' : 'none',
    },
    className: highlightedEdges.has(edge.id) ? 'transition-all duration-300' : '',
  }));

  const playFlow = () => {
    setIsPlaying(true);
    setCurrentStep(0);
  };

  const resetFlow = () => {
    setIsPlaying(false);
    setCurrentStep(0);
    setHighlightedNodes(new Set());
    setHighlightedEdges(new Set());
  };

  // Hover handlers
  const handleNodeMouseEnter: NodeMouseHandler = useCallback((event, node) => {
    setHoveredNode(node);
    setHoveredEdge(null);
    setMousePos({ x: event.clientX, y: event.clientY });
  }, []);

  const handleNodeMouseLeave: NodeMouseHandler = useCallback(() => {
    setHoveredNode(null);
  }, []);

  const handleEdgeMouseEnter: EdgeMouseHandler = useCallback((event, edge) => {
    setHoveredEdge(edge);
    setHoveredNode(null);
    setMousePos({ x: event.clientX, y: event.clientY });
  }, []);

  const handleEdgeMouseLeave: EdgeMouseHandler = useCallback(() => {
    setHoveredEdge(null);
  }, []);

  const handleMouseMove = useCallback((event: React.MouseEvent) => {
    if (hoveredNode || hoveredEdge) {
      setMousePos({ x: event.clientX, y: event.clientY });
    }
  }, [hoveredNode, hoveredEdge]);

  // Calculate tooltip position
  const getTooltipPosition = () => {
    const offset = 15;
    let left = mousePos.x + offset;
    let top = mousePos.y + offset;

    // Keep tooltip within viewport
    const maxWidth = 350;
    const maxHeight = 200;

    if (left + maxWidth > window.innerWidth) {
      left = mousePos.x - maxWidth - offset;
    }
    if (top + maxHeight > window.innerHeight) {
      top = mousePos.y - maxHeight - offset;
    }

    return { left: `${left}px`, top: `${top}px` };
  };

  return (
    <div className="space-y-4">
      {/* Info Panel */}
      <div className="bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg p-4 border border-purple-200">
        <button
          onClick={() => setShowInfo(!showInfo)}
          className="flex items-center justify-between w-full text-left"
        >
          <h3 className="text-lg font-semibold text-slate-800 flex items-center gap-2">
            📊 Architecture Information
          </h3>
          <span className="text-2xl">{showInfo ? '−' : '+'}</span>
        </button>
        
        {showInfo && (
          <div className="mt-4 space-y-4">
            {/* Key Features */}
            {keyFeatures.length > 0 && (
              <div>
                <h4 className="font-semibold text-slate-700 mb-2">🎯 Key Features</h4>
                <ul className="list-disc list-inside space-y-1 text-sm text-slate-600">
                  {keyFeatures.map((feature: string, idx: number) => (
                    <li key={idx}>{feature}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Technologies */}
            {technologies.length > 0 && (
              <div>
                <h4 className="font-semibold text-slate-700 mb-2">🛠️ Technologies</h4>
                <div className="flex flex-wrap gap-2">
                  {technologies.map((tech: string, idx: number) => (
                    <span
                      key={idx}
                      className="bg-blue-100 text-blue-800 text-xs font-medium px-3 py-1 rounded-full"
                    >
                      {tech}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Scalability Considerations */}
            {scalabilityConsiderations.length > 0 && (
              <div>
                <h4 className="font-semibold text-slate-700 mb-2">⚡ Scalability Considerations</h4>
                <ul className="list-disc list-inside space-y-1 text-sm text-slate-600">
                  {scalabilityConsiderations.map((consideration: string, idx: number) => (
                    <li key={idx}>{consideration}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Sources */}
            {sources.length > 0 && (
              <div>
                <h4 className="font-semibold text-slate-700 mb-2">📚 Sources</h4>
                <ul className="space-y-2 text-sm">
                  {sources.map((source: any, idx: number) => (
                    <li key={idx}>
                      <a
                        href={source.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:text-blue-800 hover:underline"
                      >
                        {source.title}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Main Diagram Area */}
      <div className="flex gap-4">
        {/* Canvas */}
        <div className={`flex-1 transition-all duration-300 ${showFlowPanel && dataFlows.length > 0 ? 'mr-0' : ''}`}>
          <div 
            className="w-full h-[900px] border border-slate-200 rounded-lg overflow-hidden bg-white relative"
            onMouseMove={handleMouseMove}
          >
            <ReactFlow
              nodes={processedNodes}
              edges={processedEdges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              nodeTypes={nodeTypes}
              onNodeMouseEnter={handleNodeMouseEnter}
              onNodeMouseLeave={handleNodeMouseLeave}
              onEdgeMouseEnter={handleEdgeMouseEnter}
              onEdgeMouseLeave={handleEdgeMouseLeave}
              fitView
              attributionPosition="bottom-left"
              minZoom={0.2}
              maxZoom={2}
            >
              <Background color="#e2e8f0" gap={20} variant={BackgroundVariant.Dots} />
              <Controls />
            </ReactFlow>

            {/* Hover Tooltip for Node */}
            {hoveredNode && (
              <div
                className="fixed bg-white border-2 border-slate-800 rounded-lg p-3 shadow-xl z-[1000] pointer-events-none max-w-sm"
                style={getTooltipPosition()}
              >
                <h4 className="font-bold text-sm mb-2 text-slate-900">{hoveredNode.data.label}</h4>
                <p className="text-xs text-slate-600 mb-1">
                  <strong>Type:</strong> {hoveredNode.data.type}
                </p>
                {hoveredNode.data.technology && (
                  <p className="text-xs text-slate-600 mb-1">
                    <strong>Technology:</strong> {hoveredNode.data.technology}
                  </p>
                )}
                <p className="text-xs text-slate-600">
                  <strong>Description:</strong> {hoveredNode.data.description}
                </p>
              </div>
            )}

            {/* Hover Tooltip for Edge */}
            {hoveredEdge && (
              <div
                className="fixed bg-white border-2 border-slate-800 rounded-lg p-3 shadow-xl z-[1000] pointer-events-none max-w-sm"
                style={getTooltipPosition()}
              >
                <h4 className="font-bold text-sm mb-2 text-slate-900">
                  {hoveredEdge.label || 'Connection'}
                </h4>
                <p className="text-xs text-slate-600 mb-1">
                  <strong>From:</strong> {hoveredEdge.source}
                </p>
                <p className="text-xs text-slate-600 mb-1">
                  <strong>To:</strong> {hoveredEdge.target}
                </p>
                <p className="text-xs text-slate-600 mb-1">
                  <strong>Type:</strong> {hoveredEdge.label}
                </p>
                {hoveredEdge.data?.protocol && (
                  <p className="text-xs text-slate-600 mb-1">
                    <strong>Protocol:</strong> {hoveredEdge.data.protocol}
                  </p>
                )}
                {hoveredEdge.data?.description && (
                  <p className="text-xs text-slate-600">
                    <strong>Description:</strong> {hoveredEdge.data.description}
                  </p>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Data Flow Panel */}
        {dataFlows.length > 0 && showFlowPanel && (
          <div className="w-96 bg-white border border-slate-200 rounded-lg shadow-lg flex flex-col">
            <div className="p-4 border-b bg-gradient-to-r from-purple-50 to-blue-50">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                🎬 Data Flow Visualization
              </h3>
              <p className="text-xs text-slate-600 mt-1">Follow step-by-step data flow</p>
            </div>

            <div className="p-4 flex-1 overflow-y-auto">
              {/* Flow Selector */}
              <select
                className="w-full p-2 border-2 border-purple-500 rounded-lg mb-4 text-sm"
                value={selectedFlow}
                onChange={(e) => {
                  setSelectedFlow(Number(e.target.value));
                  setCurrentStep(0);
                  setIsPlaying(false);
                }}
              >
                {dataFlows.map((flow: any, idx: number) => (
                  <option key={idx} value={idx}>{flow.flow_name}</option>
                ))}
              </select>

              {/* Progress Bar */}
              <div className="h-2 bg-slate-200 rounded-full mb-4 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-purple-600 to-blue-600 transition-all duration-300"
                  style={{ width: `${((currentStep + 1) / dataFlows[selectedFlow].steps.length) * 100}%` }}
                ></div>
              </div>

              {/* Controls */}
              <div className="flex gap-2 mb-4 flex-wrap">
                <button
                  onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
                  disabled={currentStep === 0}
                  className="flex-1 px-3 py-2 bg-purple-600 text-white rounded-lg disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-purple-700 text-sm font-semibold"
                >
                  ← Prev
                </button>
                {!isPlaying ? (
                  <button
                    onClick={playFlow}
                    className="flex-1 px-3 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm font-semibold"
                  >
                    ▶ Play
                  </button>
                ) : (
                  <button
                    onClick={() => setIsPlaying(false)}
                    className="flex-1 px-3 py-2 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700 text-sm font-semibold"
                  >
                    ⏸ Pause
                  </button>
                )}
                <button
                  onClick={() => setCurrentStep(Math.min(dataFlows[selectedFlow].steps.length - 1, currentStep + 1))}
                  disabled={currentStep === dataFlows[selectedFlow].steps.length - 1}
                  className="flex-1 px-3 py-2 bg-purple-600 text-white rounded-lg disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-purple-700 text-sm font-semibold"
                >
                  Next →
                </button>
                <button
                  onClick={resetFlow}
                  className="flex-1 px-3 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-700 text-sm font-semibold"
                >
                  ↻ Reset
                </button>
              </div>

              {/* Steps */}
              <div className="space-y-2">
                {dataFlows[selectedFlow].steps.map((step: string, idx: number) => (
                  <div
                    key={idx}
                    onClick={() => setCurrentStep(idx)}
                    className={`p-3 rounded-lg cursor-pointer transition-all duration-300 text-sm ${
                      idx === currentStep
                        ? 'bg-blue-100 border-l-4 border-purple-600 shadow-md transform translate-x-1'
                        : idx < currentStep
                        ? 'bg-green-50 border-l-4 border-green-600'
                        : 'bg-slate-50 border-l-4 border-slate-300'
                    }`}
                  >
                    <strong>Step {idx + 1}: </strong>
                    {step.replace(/^Step \d+: /, '')}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Toggle Flow Panel Button */}
      {dataFlows.length > 0 && (
        <button
          onClick={() => setShowFlowPanel(!showFlowPanel)}
          className="fixed right-6 bottom-6 w-14 h-14 bg-purple-600 text-white rounded-full shadow-lg hover:bg-purple-700 hover:scale-110 transition-all duration-300 flex items-center justify-center text-2xl z-50"
        >
          {showFlowPanel ? '→' : '🎬'}
        </button>
      )}
    </div>
  );
}