import { NextResponse } from 'next/server';

const BACKEND_URL = 'http://127.0.0.1:8001';

async function handleRequest(req, context) {
    // In Next.js 15+, context.params is a Promise and must be awaited
    const params = await context.params || {};
    const pathArray = params.path || [];
    const path = pathArray.join('/');
    
    const url = new URL(req.url);
    const searchParams = url.searchParams.toString();
    const targetUrl = searchParams ? `${BACKEND_URL}/${path}?${searchParams}` : `${BACKEND_URL}/${path}`;
    
    // Copy request headers
    const headers = new Headers();
    req.headers.forEach((value, key) => {
        // Forward essential headers
        if (key.toLowerCase() !== 'host') {
            headers.set(key, value);
        }
    });
    
    const fetchOptions = {
        method: req.method,
        headers: headers,
    };
    
    // Read and forward body if not GET/HEAD
    if (req.method !== 'GET' && req.method !== 'HEAD') {
        const contentType = req.headers.get('content-type') || '';
        if (contentType.includes('multipart/form-data')) {
            // For file uploads, we need to pass the raw body stream
            fetchOptions.body = req.body;
            // Node.js requires duplex: 'half' when sending a body with fetch
            fetchOptions.duplex = 'half';
            // Keep the original content-type header with the boundary intact
        } else {
            const bodyText = await req.text();
            fetchOptions.body = bodyText;
        }
    }
    
    try {
        const response = await fetch(targetUrl, fetchOptions);
        
        const resHeaders = new Headers();
        response.headers.forEach((value, key) => {
            // Forward Set-Cookie and content-type headers
            if (key.toLowerCase() === 'set-cookie') {
                resHeaders.append(key, value);
            } else {
                resHeaders.set(key, value);
            }
        });
        
        // For successful responses, stream the body directly
        // For error responses, we need to read the body to include it in the response
        if (response.ok) {
            return new NextResponse(response.body, {
                status: response.status,
                statusText: response.statusText,
                headers: resHeaders,
            });
        } else {
            // For errors, read the body and return it
            const data = await response.text();
            return new NextResponse(data, {
                status: response.status,
                statusText: response.statusText,
                headers: resHeaders,
            });
        }
    } catch (error) {
        console.error('BFF proxy error:', error);
        return NextResponse.json({ error: 'Internal Server Error' }, { status: 500 });
    }
}

export {
    handleRequest as GET,
    handleRequest as POST,
    handleRequest as PUT,
    handleRequest as DELETE,
    handleRequest as OPTIONS
};
