const BASE_URL = "";

export async function addEvent(eventData) {
    const response = await fetch(`${BASE_URL}/event`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(eventData),
    });
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Ошибка при добавлении события");
    }
    return response.json();
}

export async function getChain() {
    const response = await fetch(`${BASE_URL}/chain`);
    if (!response.ok) {
        throw new Error("Ошибка при загрузке цепочки");
    }
    return response.json();
}

export async function getBatch(batchId) {
    const response = await fetch(`${BASE_URL}/batch/${encodeURIComponent(batchId)}`);
    if (!response.ok) {
        if (response.status === 404) return { length: 0, chain: [] };
        throw new Error("Ошибка при загрузке партии");
    }
    return response.json();
}

export async function verifyChain() {
    const response = await fetch(`${BASE_URL}/verify`, { cache: "no-store" });
    if (!response.ok) {
        throw new Error("Ошибка при проверке целостности");
    }
    return response.json();
}
