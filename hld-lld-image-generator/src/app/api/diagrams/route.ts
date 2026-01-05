export async function POST(request: Request) {
  try {
    const { topic, diagramType } = await request.json();
    
    if (!topic) {
      return Response.json({ error: 'Topic is required' }, { status: 400 });
    }
    
    const functionUrl = process.env.AZURE_FUNCTION_URL || 'http://localhost:7071';
    const functionKey = process.env.AZURE_FUNCTION_KEY;
    
    // if (!functionUrl || !functionKey) {
    //   console.error('Missing Azure Function configuration');
    //   return Response.json({ 
    //     error: 'Server configuration error' 
    //   }, { status: 500 });
    // }
    
    const response = await fetch(
      `${functionUrl}/api/generate-diagram`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, diagramType }),
        signal: AbortSignal.timeout(300000), // 5 minute timeout
      }
    );
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return Response.json({ 
        error: errorData.error || `HTTP error! status: ${response.status}` 
      }, { status: response.status });
    }
    
    const data = await response.json();
    return Response.json(data);
    
  } catch (error) {
    console.error('API route error:', error);
    return Response.json({ 
      error: error instanceof Error ? error.message : 'Internal server error' 
    }, { status: 500 });
  }
}

export async function GET() {
  try {
    const functionUrl = process.env.AZURE_FUNCTION_URL;
    const functionKey = process.env.AZURE_FUNCTION_KEY;
    
    if (!functionUrl || !functionKey) {
      return Response.json({ 
        error: 'Server configuration error' 
      }, { status: 500 });
    }
    
    const response = await fetch(
      `${functionUrl}/api/diagrams?code=${functionKey}`,
      {
        headers: { 'Content-Type': 'application/json' },
      }
    );
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    return Response.json(data);
    
  } catch (error) {
    console.error('API route error:', error);
    return Response.json({ 
      error: error instanceof Error ? error.message : 'Internal server error' 
    }, { status: 500 });
  }
}