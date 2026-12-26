// Load immediately, retry transient startup/network failures, then refresh on
// a schedule. A failed refresh never prevents the next attempt.
export function startPolling({ fetchData, render, intervalMs, label }) {
    let stopped = false;
    let retryDelay = 5000;
    let refreshTimer;

    const run = async () => {
        if (stopped) return;
        try {
            const data = await fetchData();
            if (stopped) return;
            render(data);
            retryDelay = 5000;
            refreshTimer = window.setTimeout(run, intervalMs);
        } catch (error) {
            console.warn(`${label} could not load; retrying in ${retryDelay / 1000}s.`, error);
            refreshTimer = window.setTimeout(run, retryDelay);
            retryDelay = Math.min(retryDelay * 2, 60000);
        }
    };

    run();
    return () => {
        stopped = true;
        window.clearTimeout(refreshTimer);
    };
}

export function clearGeneratedContent(section) {
    // Preserve a direct H1 heading when present; remove all rendered data.
    const heading = Array.from(section.children).find(
        (child) => child.tagName === 'H1'
    );
    Array.from(section.children).forEach((child) => {
        if (child !== heading) child.remove();
    });
}
