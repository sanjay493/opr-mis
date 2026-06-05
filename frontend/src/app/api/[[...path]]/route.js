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
            // Let the fetch handle boundary generation for multipart
            // so we remove content-type header to let fetch set it with the boundary
            headers.delete('content-type');
        } else {
            const bodyText = await req.text();
            fetchOptions.body = bodyText;
        }
    }
    
    try {
        const response = await fetch(targetUrl, fetchOptions);
        const data = await response.blob();
        
        const resHeaders = new Headers();
        response.headers.forEach((value, key) => {
            // Forward Set-Cookie and content-type headers
            if (key.toLowerCase() === 'set-cookie') {
                resHeaders.append(key, value);
            } else {
                resHeaders.set(key, value);
            }
        });
        
        return new NextResponse(data, {
            status: response.status,
            statusText: response.statusText,
            headers: resHeaders,
        });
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
