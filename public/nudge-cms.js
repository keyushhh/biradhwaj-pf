// Framer CMS requests byte slices via ?range=. Static hosts serve full files,
// so adapt only the mirrored CMS requests to the same response format.
(() => {
  const originalFetch = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const url = new URL(input instanceof Request ? input.url : input, location.href);
    const ranges = url.searchParams.get('range');
    if (url.origin !== location.origin || !url.pathname.startsWith('/nudge/') || !url.pathname.endsWith('.framercms') || !ranges) {
      return originalFetch(input, init);
    }
    url.searchParams.delete('range');
    const response = await originalFetch(url, init);
    if (!response.ok) return response;
    const bytes = new Uint8Array(await response.arrayBuffer());
    const slices = ranges.split(',').map(range => {
      const [start, end] = range.split('-').map(Number);
      if (!Number.isInteger(start) || !Number.isInteger(end) || start < 0 || end < start || end >= bytes.length) throw new Error('Invalid CMS byte range');
      return bytes.slice(start, end + 1);
    });
    return new Response(new Blob(slices), { status: 200, headers: { 'Content-Type': 'application/octet-stream' } });
  };
})();
