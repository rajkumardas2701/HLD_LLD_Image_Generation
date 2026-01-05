'use client';

import React from 'react';
import HLDDiagramViewer from './HLDDiagramViewer';
import LLDClassDiagram from './LLDClassDiagram';

interface DiagramViewerProps {
  architectureData: any;
}

export default function DiagramViewer({ architectureData }: DiagramViewerProps) {
  const diagramType = architectureData?.diagramType || 'HLD';

  if (diagramType === 'LLD') {
    return <LLDClassDiagram architectureData={architectureData} />;
  }

  return <HLDDiagramViewer architectureData={architectureData} />;
}