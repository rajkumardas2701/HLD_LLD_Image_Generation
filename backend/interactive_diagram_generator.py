# interactive_diagram_generator.py - WITH DATA FLOW VISUALIZATION (SIDE-BY-SIDE LAYOUT - FIXED)
from azure.cosmos import CosmosClient
import os
import json
from dotenv import load_dotenv

load_dotenv()

class InteractiveDiagramGenerator:
    def __init__(self):
        self.cosmos_client = CosmosClient(
            os.getenv("COSMOS_ENDPOINT"),
            os.getenv("COSMOS_KEY")
        )
        self.container = self.cosmos_client.get_database_client("DiagramsDB").get_container_client("Architectures")
    
    def generate_reactflow_html(self, architecture_doc, output_path="diagrams/interactive.html"):
        """Generate interactive diagram using React Flow (industry standard)"""
        
        arch = architecture_doc['architecture']
        topic = architecture_doc['topic']
        
        # Extract data flows if available
        data_flows = arch.get('data_flows', [])
        
        # Convert components to React Flow nodes
        nodes = []
        component_names = set()
        
        for i, comp in enumerate(arch.get('components', [])):
            color_map = {
                'database': '#4A90E2',
                'cache': '#F5A623',
                'service': '#7ED321',
                'gateway': '#BD10E0',
                'queue': "#22352F",
                'client': "#E4253B",
                'loadbalancer': '#9013FE',
                'server': '#50E3C2',
                'api': '#50E3C2'
            }
            
            component_names.add(comp['name'])
            
            nodes.append({
                'id': comp['name'],
                'data': {
                    'label': comp['name'],
                    'description': comp['description'],
                    'technology': comp.get('technology', ''),
                    'type': comp['type']
                },
                'position': {'x': (i % 4) * 320 + 50, 'y': (i // 4) * 220 + 50},
                'style': {
                    'background': color_map.get(comp['type'], '#E0E0E0'),
                    'color': 'white',
                    'border': '2px solid #333',
                    'borderRadius': '10px',
                    'padding': '20px',
                    'fontSize': '13px',
                    'fontWeight': 'bold',
                    'minWidth': '160px',
                    'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'
                }
            })
        
        # Convert relationships to React Flow edges
        edges = []
        edge_styles = {
            'calls': {'stroke': '#4A90E2', 'strokeWidth': 3, 'strokeDasharray': '5 5','animated': True, 'type': 'smoothstep'},
            'stores': {'stroke': '#F5A623', 'strokeWidth': 2, 'strokeDasharray': '5 5', 'animated': True, 'type': 'step'},
            'retrieves': {'stroke': '#7ED321', 'strokeWidth': 2, 'strokeDasharray': '5 5','animated': True, 'type': 'smoothstep'},
            'publishes': {'stroke': '#BD10E0', 'strokeWidth': 3, 'strokeDasharray': '5 5','animated': True, 'type': 'straight'},
            'subscribes': {'stroke': '#F8E71C', 'strokeWidth': 2, 'strokeDasharray': '5 5','animated': True, 'type': 'smoothstep'},
            'connects': {'stroke': '#50E3C2', 'strokeWidth': 3, 'strokeDasharray': '5 5','animated': True, 'type': 'default'},
            'invalidates': {'stroke': '#D0021B', 'strokeWidth': 2, 'strokeDasharray': '10 5', 'animated': True, 'type': 'smoothstep'},
            'replicates': {'stroke': '#9013FE', 'strokeWidth': 2, 'strokeDasharray': '3 3', 'animated': True, 'type': 'smoothstep'},
            'uploads': {'stroke': '#FF6B6B', 'strokeWidth': 2, 'strokeDasharray': '5 5','animated': True, 'type': 'smoothstep'},
            'sends': {'stroke': '#4ECDC4', 'strokeWidth': 2, 'strokeDasharray': '5 5','animated': True, 'type': 'smoothstep'},
            'updates': {'stroke': "#3C5258", 'strokeWidth': 2, 'strokeDasharray': '5 5','animated': True, 'type': 'smoothstep'},
        }
        
        available_colors = [
            '#E74C3C', '#3498DB', '#2ECC71', '#F39C12', '#9B59B6',
            '#1ABC9C', '#E67E22', '#34495E', '#16A085', '#C0392B',
            '#8E44AD', '#27AE60', '#D35400', '#2980B9', '#F1C40F'
        ]

        used_colors = {style['stroke'] for style in edge_styles.values()}

        def get_next_available_color():
            for color in available_colors:
                if color not in used_colors:
                    used_colors.add(color)
                    return color
            import random
            new_color = f"#{''.join(random.choices('0123456789ABCDEF', k=6))}"
            used_colors.add(new_color)
            return new_color

        def get_edge_style(rel_type):
            if rel_type not in edge_styles:
                print(f"    ⚠️  New edge type discovered: '{rel_type}' - assigning color")
                edge_styles[rel_type] = {
                    'stroke': get_next_available_color(),
                    'strokeWidth': 2,
                    'strokeDasharray': '5 5',
                    'animated': True,
                    'type': 'smoothstep'
                }
            return edge_styles[rel_type]

        print(f"\n  Component names in database: {sorted(list(component_names))}")
        print(f"\n  Checking relationships...")
        
        for i, rel in enumerate(arch.get('relationships', [])):
            from_comp = rel['from']
            to_comp = rel['to']
            rel_type = rel['type']
            
            print(f"    Edge {i}: '{from_comp}' → '{to_comp}' ({rel_type})")
            
            if from_comp in component_names and to_comp in component_names:
                style_config = get_edge_style(rel_type)
                
                handle_map = {
                    'calls': {'sourceHandle': 'right', 'targetHandle': 'left'},
                    'stores': {'sourceHandle': 'bottom', 'targetHandle': 'top'},
                    'retrieves': {'sourceHandle': 'top', 'targetHandle': 'bottom'},
                    'publishes': {'sourceHandle': 'right', 'targetHandle': 'left'},
                    'connects': {'sourceHandle': 'left', 'targetHandle': 'right'},
                    'uploads': {'sourceHandle': 'bottom', 'targetHandle': 'top'},
                }
                edges.append({
                    'id': f'e{i}',
                    'source': from_comp,
                    'target': to_comp,
                    'sourceHandle': handle_map.get(rel_type, {}).get('sourceHandle', 'right'),
                    'targetHandle': handle_map.get(rel_type, {}).get('targetHandle', 'left'),
                    'label': f"{rel_type}",
                    'animated': style_config.get('animated', True),
                    'type': style_config.get('type', 'smoothstep'),
                    'style': {
                        'stroke': style_config['stroke'],
                        'strokeWidth': style_config['strokeWidth'],
                        'strokeDasharray': style_config.get('strokeDasharray', '0')
                    },
                    'labelStyle': {
                        'fill': style_config['stroke'],
                        'fontWeight': 600,
                        'fontSize': 11
                    },
                    'labelBgStyle': {
                        'fill': 'white',
                        'fillOpacity': 0.9
                    }
                })
                print(f"       Created edge")
            else:
                if from_comp not in component_names:
                    print(f"      ✗ Source component '{from_comp}' NOT FOUND")
                if to_comp not in component_names:
                    print(f"      ✗ Target component '{to_comp}' NOT FOUND")
        
        print(f"\n   Created {len(nodes)} nodes and {len(edges)} edges\n")
        
        nodes_json = json.dumps(nodes, indent=2)
        edges_json = json.dumps(edges, indent=2)
        data_flows_json = json.dumps(data_flows, indent=2)
        
        # Generate HTML with side-by-side layout (FIXED ANIMATION)
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>{topic} - Interactive Architecture Diagram</title>
    <meta charset="UTF-8">
    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/reactflow@11.10.1/dist/umd/index.min.js"></script>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reactflow@11.10.1/dist/style.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f5f5;
            overflow: hidden;
        }}
        #header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 1000;
        }}
        #header h1 {{ margin: 0 0 5px 0; font-size: 22px; }}
        #header p {{ margin: 0; font-size: 13px; opacity: 0.95; }}
        
        #main-layout {{
            display: flex;
            height: calc(100vh - 90px);
            position: relative;
        }}
        
        #canvas-section {{
            flex: 1;
            position: relative;
            transition: margin-right 0.3s ease;
        }}
        #canvas-section.with-panel {{ margin-right: 420px; }}
        
        #container {{ width: 100%; height: 100%; }}
        
        #legend {{
            position: absolute;
            top: 20px;
            right: 20px;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 10;
            max-width: 250px;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            margin: 8px 0;
            font-size: 12px;
        }}
        .legend-line {{
            width: 40px;
            height: 3px;
            margin-right: 10px;
        }}
        
        #flow-panel {{
            position: fixed;
            right: 0;
            top: 90px;
            width: 420px;
            height: calc(100vh - 90px);
            background: white;
            border-left: 2px solid #e0e0e0;
            box-shadow: -4px 0 20px rgba(0,0,0,0.1);
            z-index: 100;
            display: flex;
            flex-direction: column;
            transform: translateX(100%);
            transition: transform 0.3s ease;
        }}
        #flow-panel.visible {{ transform: translateX(0); }}
        
        .flow-header {{
            padding: 20px;
            border-bottom: 2px solid #667eea;
            background: linear-gradient(135deg, #f8f9ff 0%, #fff 100%);
        }}
        .flow-header h3 {{
            margin: 0 0 5px 0;
            font-size: 18px;
            color: #333;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .flow-header p {{ margin: 0; font-size: 12px; color: #666; }}
        
        .flow-content {{
            flex: 1;
            overflow-y: auto;
            padding: 20px;
        }}
        
        .flow-controls {{
            display: flex;
            gap: 8px;
            margin-bottom: 15px;
            flex-wrap: wrap;
        }}
        .flow-btn {{
            padding: 10px 16px;
            border: none;
            border-radius: 6px;
            background: #667eea;
            color: white;
            cursor: pointer;
            font-size: 13px;
            font-weight: 600;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 6px;
            flex: 1;
            justify-content: center;
            min-width: 80px;
        }}
        .flow-btn:hover {{
            background: #5568d3;
            transform: translateY(-1px);
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        }}
        .flow-btn:disabled {{
            background: #ccc;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }}
        .flow-select {{
            width: 100%;
            padding: 10px 12px;
            border: 2px solid #667eea;
            border-radius: 6px;
            font-size: 14px;
            cursor: pointer;
            margin-bottom: 15px;
            background: white;
        }}
        .flow-step {{
            padding: 14px;
            margin: 10px 0;
            border-radius: 8px;
            background: #f8f9fa;
            border-left: 4px solid #ddd;
            font-size: 13px;
            line-height: 1.6;
            transition: all 0.3s;
            cursor: pointer;
        }}
        .flow-step:hover {{ background: #e9ecef; }}
        .flow-step.active {{
            background: #e8f4f8;
            border-left-color: #667eea;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
            transform: translateX(5px);
        }}
        .flow-step.completed {{
            background: #d4edda;
            border-left-color: #28a745;
        }}
        .flow-progress {{
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            margin-bottom: 15px;
            overflow: hidden;
        }}
        .flow-progress-bar {{
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            transition: width 0.3s ease;
            border-radius: 4px;
        }}
        
        #toggle-panel-btn {{
            position: fixed;
            right: 20px;
            top: 110px;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            background: #667eea;
            color: white;
            border: none;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
            z-index: 101;
            font-size: 20px;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        #toggle-panel-btn:hover {{
            background: #5568d3;
            transform: scale(1.1);
        }}
        #toggle-panel-btn.panel-open {{ right: 440px; }}
        
        .react-flow__edge {{
            z-index: 0 !important;
            pointer-events: all;
            transition: all 0.3s;
        }}
        .react-flow__edge.highlighted {{
            z-index: 5 !important;
        }}
        .react-flow__edge.highlighted .react-flow__edge-path {{
            stroke-width: 6 !important;
            filter: drop-shadow(0 0 8px rgba(102, 126, 234, 0.6));
        }}
        .react-flow__node {{
            cursor: pointer;
            transition: all 0.3s;
            z-index: 10 !important;
        }}
        .react-flow__node.highlighted {{
            z-index: 20 !important;
            transform: scale(1.15);
            filter: drop-shadow(0 0 16px rgba(102, 126, 234, 0.9));
        }}
        .react-flow__node:hover {{ transform: scale(1.05); }}
        .react-flow__node.highlighted:hover {{ transform: scale(1.15); }}
        .react-flow__edge-path {{
            transition: stroke-width 0.2s;
            stroke-linecap: round;
            stroke-linejoin: round;
        }}
        .react-flow__edge .react-flow__edge-path {{ z-index: 1; }}
        .react-flow__edge .react-flow__arrowhead {{ z-index: 2 !important; }}
        .react-flow__edge:hover .react-flow__edge-path {{ stroke-width: 5 !important; }}
        .react-flow__edge-text {{
            font-size: 11px;
            font-weight: 600;
        }}
        
        .info-card {{
            position: absolute;
            background: white;
            border: 2px solid #333;
            border-radius: 8px;
            padding: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            z-index: 1000;
            pointer-events: none;
            max-width: 300px;
            font-size: 12px;
            line-height: 1.5;
        }}
        .info-card h4 {{ margin: 0 0 8px 0; font-size: 14px; color: #333; }}
        .info-card p {{ margin: 4px 0; color: #666; }}
        .info-card strong {{ color: #333; }}
    </style>
</head>
<body>
    <div id="header">
        <h1>{topic} - {architecture_doc['diagramType']}</h1>
        <p>🖱️ Drag to pan • 🔍 Scroll to zoom • 🎬 Toggle Data Flow panel • 🎨 Color-coded by type</p>
    </div>
    
    <div id="main-layout">
        <div id="canvas-section" id="canvas-section">
            <div id="legend">
                <strong style="display: block; margin-bottom: 10px;">Connection Types</strong>
                <div class="legend-item"><div class="legend-line" style="background: #4A90E2;"></div><span>calls</span></div>
                <div class="legend-item"><div class="legend-line" style="background: #F5A623; background-image: repeating-linear-gradient(90deg, #F5A623, #F5A623 5px, transparent 5px, transparent 10px);"></div><span>stores</span></div>
                <div class="legend-item"><div class="legend-line" style="background: #7ED321;"></div><span>retrieves</span></div>
                <div class="legend-item"><div class="legend-line" style="background: #BD10E0;"></div><span>publishes</span></div>
                <div class="legend-item"><div class="legend-line" style="background: #50E3C2;"></div><span>connects</span></div>
                <div class="legend-item"><div class="legend-line" style="background: #FF6B6B;"></div><span>uploads</span></div>
            </div>
            <div id="container"></div>
        </div>
    </div>
    
    <button id="toggle-panel-btn" title="Toggle Data Flow Panel" style="display: {'block' if data_flows else 'none'};">
        <i class="fa-solid fa-route"></i>
    </button>
    
    <div id="flow-panel" class="{'visible' if data_flows else ''}">
        <div class="flow-header">
            <h3><i class="fa-solid fa-route"></i> Data Flow Visualization</h3>
            <p>Follow step-by-step data flow through the system</p>
        </div>
        <div class="flow-content" id="flow-content"></div>
    </div>
    
    <script>
        const nodes = {nodes_json};
        const edges = {edges_json};
        const dataFlows = {data_flows_json};
        
        console.log('=== REACT FLOW DEBUG ===');
        console.log('Total Nodes:', nodes.length);
        console.log('Total Edges:', edges.length);
        console.log('Data Flows:', dataFlows.length);
        
        const {{ default: ReactFlow, Background, Controls, MiniMap, MarkerType, Handle, Position }} = window.ReactFlow;
        
        function CustomNode({{ data }}) {{
            const iconMap = {{
                'database': 'fa-solid fa-database',
                'cache': 'fa-solid fa-bolt',
                'service': 'fa-solid fa-gears',
                'gateway': 'fa-solid fa-door-open',
                'queue': 'fa-solid fa-inbox',
                'client': 'fa-solid fa-laptop',
                'loadbalancer': 'fa-solid fa-scale-balanced',
                'server': 'fa-solid fa-server',
                'api': 'fa-solid fa-plug'
            }};
            const iconClass = iconMap[data.type] || 'fa-solid fa-cube';
            
            return React.createElement('div', {{ style: {{ padding: '12px', textAlign: 'center', cursor: 'pointer', position: 'relative' }} }},
                React.createElement(Handle, {{ type: 'source', position: Position.Top, id: 'top', style: {{ background: '#555', width: '8px', height: '8px', top: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'source', position: Position.Right, id: 'right', style: {{ background: '#555', width: '8px', height: '8px', right: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'source', position: Position.Bottom, id: 'bottom', style: {{ background: '#555', width: '8px', height: '8px', bottom: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'source', position: Position.Left, id: 'left', style: {{ background: '#555', width: '8px', height: '8px', left: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'target', position: Position.Top, id: 'top', style: {{ background: '#555', width: '8px', height: '8px', top: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'target', position: Position.Right, id: 'right', style: {{ background: '#555', width: '8px', height: '8px', right: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'target', position: Position.Bottom, id: 'bottom', style: {{ background: '#555', width: '8px', height: '8px', bottom: '-20px' }} }}),
                React.createElement(Handle, {{ type: 'target', position: Position.Left, id: 'left', style: {{ background: '#555', width: '8px', height: '8px', left: '-20px' }} }}),
                React.createElement('i', {{ className: iconClass, style: {{ fontSize: '28px', marginBottom: '8px', display: 'block' }} }}),
                React.createElement('div', {{ style: {{ fontWeight: 'bold', marginBottom: '6px', fontSize: '13px', lineHeight: '1.3' }} }}, data.label),
                React.createElement('div', {{ style: {{ fontSize: '10px', opacity: 0.9, fontStyle: 'italic', marginBottom: '4px' }} }}, '[' + data.type + ']'),
                React.createElement('div', {{ style: {{ fontSize: '9px', marginTop: '4px', opacity: 0.8, lineHeight: '1.2' }} }}, data.technology)
            );
        }}
        
        const nodeTypes = {{ custom: CustomNode }};
        
        function Flow() {{
            const [hoveredNode, setHoveredNode] = React.useState(null);
            const [hoveredEdge, setHoveredEdge] = React.useState(null);
            const [mousePos, setMousePos] = React.useState({{ x: 0, y: 0 }});
            const [selectedFlow, setSelectedFlow] = React.useState(0);
            const [currentStep, setCurrentStep] = React.useState(0);
            const [isPlaying, setIsPlaying] = React.useState(false);
            const [showFlowPanel, setShowFlowPanel] = React.useState(dataFlows.length > 0);
            const [highlightedNodes, setHighlightedNodes] = React.useState(new Set());
            const [highlightedEdges, setHighlightedEdges] = React.useState(new Set());
            
            const parseStepComponents = (stepText) => {{
                const componentNames = [];
                nodes.forEach(node => {{
                    if (stepText.toLowerCase().includes(node.data.label.toLowerCase())) {{
                        componentNames.push(node.id);
                    }}
                }});
                return componentNames;
            }};
            
            const findEdgeBetweenComponents = (comp1, comp2) => {{
                return edges.find(edge => 
                    (edge.source === comp1 && edge.target === comp2) ||
                    (edge.source === comp2 && edge.target === comp1)
                );
            }};
            
            const highlightStep = React.useCallback((stepIndex) => {{
                if (dataFlows.length === 0 || !dataFlows[selectedFlow]) return;
                const flow = dataFlows[selectedFlow];
                const step = flow.steps[stepIndex];
                if (!step) return;
                
                const components = parseStepComponents(step);
                const newHighlightedNodes = new Set(components);
                const newHighlightedEdges = new Set();
                
                for (let i = 0; i < components.length - 1; i++) {{
                    const edge = findEdgeBetweenComponents(components[i], components[i + 1]);
                    if (edge) {{ newHighlightedEdges.add(edge.id); }}
                }}
                
                setHighlightedNodes(newHighlightedNodes);
                setHighlightedEdges(newHighlightedEdges);
                
                console.log('Highlighting step', stepIndex, 'nodes:', Array.from(newHighlightedNodes), 'edges:', Array.from(newHighlightedEdges));
            }}, [selectedFlow]);
            
            React.useEffect(() => {{
                highlightStep(currentStep);
            }}, [currentStep, selectedFlow, highlightStep]);
            
            React.useEffect(() => {{
                if (isPlaying && dataFlows.length > 0) {{
                    const flow = dataFlows[selectedFlow];
                    if (currentStep < flow.steps.length - 1) {{
                        const timer = setTimeout(() => {{ setCurrentStep(currentStep + 1); }}, 2000);
                        return () => clearTimeout(timer);
                    }} else {{ setIsPlaying(false); }}
                }}
            }}, [isPlaying, currentStep, selectedFlow]);
            
            React.useEffect(() => {{
                const canvasSection = document.getElementById('canvas-section');
                const toggleBtn = document.getElementById('toggle-panel-btn');
                const panel = document.getElementById('flow-panel');
                if (showFlowPanel && dataFlows.length > 0) {{
                    canvasSection.classList.add('with-panel');
                    toggleBtn.classList.add('panel-open');
                    panel.classList.add('visible');
                }} else {{
                    canvasSection.classList.remove('with-panel');
                    toggleBtn.classList.remove('panel-open');
                    panel.classList.remove('visible');
                }}
            }}, [showFlowPanel]);
            
            const getCardPosition = () => {{
                const cardWidth = 300;
                const cardHeight = 150;
                const offset = 10;
                let left = mousePos.x - cardWidth - offset;
                let top = mousePos.y - cardHeight - offset;
                if (left + cardWidth > window.innerWidth) {{ left = mousePos.x - cardWidth - offset; }}
                if (top + cardHeight > window.innerHeight) {{ top = mousePos.y - cardHeight - offset; }}
                left = Math.max(10, Math.min(left, window.innerWidth - cardWidth - 10));
                top = Math.max(10, Math.min(top, window.innerHeight - cardHeight - 10));
                return {{ left: left + 'px', top: top + 'px' }};
            }};
            
            const processedEdges = edges.map(edge => ({{
                ...edge,
                markerEnd: {{ type: MarkerType.ArrowClosed, color: edge.style.stroke, width: 12, height: 12 }},
                style: {{ ...edge.style, strokeWidth: edge.style.strokeWidth || 2 }},
                className: highlightedEdges.has(edge.id) ? 'highlighted' : ''
            }}));
            
            const processedNodes = nodes.map(node => ({{
                ...node,
                type: 'custom',
                className: highlightedNodes.has(node.id) ? 'highlighted' : ''
            }}));
            
            const cardPos = getCardPosition();
            
            // Expose functions to window for flow panel
            window.flowState = {{
                setSelectedFlow: (val) => {{ setSelectedFlow(val); setCurrentStep(0); setIsPlaying(false); }},
                setCurrentStep,
                setIsPlaying,
                playFlow: () => {{ setIsPlaying(true); setCurrentStep(0); }},
                pauseFlow: () => setIsPlaying(false),
                resetFlow: () => {{ setIsPlaying(false); setCurrentStep(0); setHighlightedNodes(new Set()); setHighlightedEdges(new Set()); }},
                nextStep: () => {{ if (currentStep < dataFlows[selectedFlow].steps.length - 1) setCurrentStep(currentStep + 1); }},
                prevStep: () => {{ if (currentStep > 0) setCurrentStep(currentStep - 1); }},
                selectedFlow,
                currentStep,
                isPlaying
            }};
            
            return React.createElement('div', {{ style: {{ width: '100%', height: '100%', position: 'relative' }}, onMouseMove: (e) => {{
                if (hoveredNode || hoveredEdge) setMousePos({{ x: e.clientX, y: e.clientY }});
            }} }},
                React.createElement(ReactFlow, {{
                    nodes: processedNodes,
                    edges: processedEdges,
                    nodeTypes: nodeTypes,
                    onNodeMouseEnter: (e, node) => {{ setHoveredNode(node); setHoveredEdge(null); setMousePos({{ x: e.clientX, y: e.clientY }}); }},
                    onNodeMouseLeave: () => setHoveredNode(null),
                    onEdgeMouseEnter: (e, edge) => {{ setHoveredEdge(edge); setHoveredNode(null); setMousePos({{ x: e.clientX, y: e.clientY }}); }},
                    onEdgeMouseLeave: () => setHoveredEdge(null),
                    fitView: true,
                    attributionPosition: 'bottom-left',
                    minZoom: 0.2,
                    maxZoom: 2,
                    connectionRadius: 50,
                    defaultEdgeOptions: {{ style: {{ strokeWidth: 2 }}, markerEnd: {{ type: MarkerType.ArrowClosed }} }}
                }},
                    React.createElement(Background, {{ color: '#ccc', gap: 20, variant: 'dots' }}),
                    React.createElement(Controls, {{ position: 'bottom-right' }}),
                    React.createElement(MiniMap, {{ nodeColor: node => node.style.background, maskColor: 'rgba(0, 0, 0, 0.15)', position: 'bottom-left' }})
                ),
                hoveredNode && React.createElement('div', {{ className: 'info-card', style: cardPos }},
                    React.createElement('h4', {{}}, hoveredNode.data.label),
                    React.createElement('p', {{}}, React.createElement('strong', {{}}, 'Type: '), hoveredNode.data.type),
                    React.createElement('p', {{}}, React.createElement('strong', {{}}, 'Technology: '), hoveredNode.data.technology),
                    React.createElement('p', {{}}, React.createElement('strong', {{}}, 'Description: '), hoveredNode.data.description)
                ),
                hoveredEdge && React.createElement('div', {{ className: 'info-card', style: cardPos }},
                    React.createElement('h4', {{}}, hoveredEdge.label || 'Connection'),
                    React.createElement('p', {{}}, React.createElement('strong', {{}}, 'From: '), hoveredEdge.source),
                    React.createElement('p', {{}}, React.createElement('strong', {{}}, 'To: '), hoveredEdge.target),
                    React.createElement('p', {{}}, React.createElement('strong', {{}}, 'Type: '), hoveredEdge.label)
                )
            );
        }}
        
        const container = document.getElementById('container');
        const root = ReactDOM.createRoot(container);
        root.render(React.createElement(Flow));
        
        // Toggle panel function
        document.getElementById('toggle-panel-btn').onclick = function() {{
            const panel = document.getElementById('flow-panel');
            const canvasSection = document.getElementById('canvas-section');
            const toggleBtn = document.getElementById('toggle-panel-btn');
            
            panel.classList.toggle('visible');
            if (panel.classList.contains('visible')) {{
                canvasSection.classList.add('with-panel');
                toggleBtn.classList.add('panel-open');
            }} else {{
                canvasSection.classList.remove('with-panel');
                toggleBtn.classList.remove('panel-open');
            }}
        }};
        
        // Render Flow Panel
        if (dataFlows.length > 0) {{
            function FlowPanel() {{
                const [_, forceUpdate] = React.useReducer(x => x + 1, 0);
                
                React.useEffect(() => {{
                    const interval = setInterval(() => {{
                        if (window.flowState && window.flowState.isPlaying) {{
                            forceUpdate();
                        }}
                    }}, 100);
                    return () => clearInterval(interval);
                }}, []);
                
                if (!window.flowState) return null;
                
                const {{ selectedFlow, currentStep, isPlaying }} = window.flowState;
                
                return React.createElement('div', {{ style: {{ display: 'flex', flexDirection: 'column', height: '100%' }} }},
                    React.createElement('select', {{
                        className: 'flow-select',
                        value: selectedFlow,
                        onChange: (e) => window.flowState.setSelectedFlow(Number(e.target.value))
                    }},
                        dataFlows.map((flow, idx) => React.createElement('option', {{ key: idx, value: idx }}, flow.flow_name))
                    ),
                    React.createElement('div', {{ className: 'flow-progress' }},
                        React.createElement('div', {{ className: 'flow-progress-bar', style: {{ width: `${{((currentStep + 1) / dataFlows[selectedFlow].steps.length) * 100}}%` }} }})
                    ),
                    React.createElement('div', {{ className: 'flow-controls' }},
                        React.createElement('button', {{ className: 'flow-btn', onClick: window.flowState.prevStep, disabled: currentStep === 0 }},
                            React.createElement('i', {{ className: 'fa-solid fa-backward-step' }}), 'Prev'
                        ),
                        !isPlaying ? 
                            React.createElement('button', {{ className: 'flow-btn', onClick: window.flowState.playFlow }},
                                React.createElement('i', {{ className: 'fa-solid fa-play' }}), 'Play'
                            ) :
                            React.createElement('button', {{ className: 'flow-btn', onClick: window.flowState.pauseFlow }},
                                React.createElement('i', {{ className: 'fa-solid fa-pause' }}), 'Pause'
                            ),
                        React.createElement('button', {{ className: 'flow-btn', onClick: window.flowState.nextStep, disabled: currentStep === dataFlows[selectedFlow].steps.length - 1 }},
                            React.createElement('i', {{ className: 'fa-solid fa-forward-step' }}), 'Next'
                        ),
                        React.createElement('button', {{ className: 'flow-btn', onClick: window.flowState.resetFlow }},
                            React.createElement('i', {{ className: 'fa-solid fa-rotate-left' }}), 'Reset'
                        )
                    ),
                    React.createElement('div', {{ style: {{ flex: 1, overflowY: 'auto' }} }},
                        dataFlows[selectedFlow].steps.map((step, idx) =>
                            React.createElement('div', {{
                                key: idx,
                                className: `flow-step ${{idx === currentStep ? 'active' : ''}} ${{idx < currentStep ? 'completed' : ''}}`,
                                onClick: () => window.flowState.setCurrentStep(idx)
                            }},
                                React.createElement('strong', {{}}, `Step ${{idx + 1}}: `),
                                step.replace(/^Step \\d+: /, '')
                            )
                        )
                    )
                );
            }}
            
            const flowContent = document.getElementById('flow-content');
            const flowRoot = ReactDOM.createRoot(flowContent);
            flowRoot.render(React.createElement(FlowPanel));
        }}
        
        console.log(' React Flow rendered with side-by-side data flow panel');
    </script>
</body>
</html>
"""
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f" Generated interactive diagram with side-by-side layout: {output_path}")
        return output_path
    
    def generate_all_interactive(self):
        """Generate interactive diagrams for all architectures"""
        
        query = "SELECT c.id, c.topic FROM c"
        items = list(self.container.query_items(
            query=query,
            enable_cross_partition_query=True
        ))
        
        print(f"\n{'='*60}")
        print(f"Generating interactive diagrams for {len(items)} architectures")
        print(f"{'='*60}\n")
        
        results = []
        for item in items:
            doc = self.container.read_item(item=item['id'], partition_key=item['topic'])
            print(f"\nProcessing: {doc['topic']} ({doc['diagramType']})")
            
            output_path = f"diagrams/interactive_{doc['topic'].replace(' ', '_')}_{doc['diagramType']}.html"
            diagram_path = self.generate_reactflow_html(doc, output_path)
            results.append(diagram_path)
        
        print(f"\n{'='*60}")
        print(f" Generated {len(results)} interactive diagrams")
        print(f"{'='*60}")
        return results


if __name__ == "__main__":
    generator = InteractiveDiagramGenerator()
    diagrams = generator.generate_all_interactive()
    
    print("\n📂 Open these files in your browser:")
    for diagram in diagrams:
        abs_path = os.path.abspath(diagram).replace('\\', '/')
        print(f"  file:///{abs_path}")
    
    print("\n💡 Features:")
    print("  • Hover over components and edges for details")
    print("  • Click toggle button (right side) to show/hide Data Flow panel")
    print("  • Side-by-side layout: Canvas (left) + Data Flow (right)")
    print("  • Click Play to auto-animate through steps")
    print("  • Click on any step to jump directly")
    print("  • Components and edges highlight during flow playback")