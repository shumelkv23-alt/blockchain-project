// Verify module — индикатор целостности цепочки
import { verifyChain } from "./api.js";
import { DATA_LABELS } from "./chain.js";

function formatError(result) {
    if (result.field_name) {
        const label = DATA_LABELS[result.field_name] || result.field_name;
        return `Блок ${result.block_index}: изменено поле '${label}'`;
    }
    return result.error;
}

export async function updateIntegrityStatus() {
    const banner = document.getElementById("integrity-status");

    try {
        const result = await verifyChain();

        if (result.valid) {
            banner.className = "integrity-banner valid";
            banner.textContent = "✓ Целостность цепочки: OK";
        } else {
            banner.className = "integrity-banner invalid";
            banner.textContent = `✗ ${formatError(result)}`;
        }
        return result;
    } catch (err) {
        banner.className = "integrity-banner invalid";
        banner.textContent = `✗ Ошибка проверки: ${err.message}`;
        return { valid: true };
    }
}
