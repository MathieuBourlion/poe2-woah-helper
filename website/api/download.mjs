const filename = 'PoE2_Leveling_Assistant.exe';
const releaseUrl =
  'https://github.com/MathieuBourlion/poe2-woah-helper/releases/latest/download/' + filename;

export default {
  async fetch(request) {
    const headers = { 'Cache-Control': 'no-store' };
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return new Response('Method not allowed.', {
        status: 405,
        headers: { ...headers, Allow: 'GET, HEAD' },
      });
    }

    try {
      const release = await fetch(releaseUrl, {
        method: request.method,
        signal: AbortSignal.timeout(60_000),
      });
      if (release.ok) {
        return new Response(release.body, {
          headers: {
            ...headers,
            'Content-Type': 'application/octet-stream',
            'Content-Disposition': `attachment; filename="${filename}"`,
            'X-Content-Type-Options': 'nosniff',
          },
        });
      }
      await release.body?.cancel();
    } catch {
      // Keep upstream URLs out of the error shown to players.
    }
    return new Response('The download is temporarily unavailable. Please try again shortly.', {
      status: 502,
      headers,
    });
  },
};
