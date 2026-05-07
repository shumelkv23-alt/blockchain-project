// Entry point — инициализация приложения
import { initForm } from "./form.js";
import { initChainView, loadAndRender } from "./chain.js";
import { updateIntegrityStatus } from "./verify.js";

async function refresh() {
    const filterInput = document.getElementById("batch-filter");
    const filterValue = filterInput.value.trim();
    const verifyResult = await updateIntegrityStatus();
    await loadAndRender(filterValue, verifyResult);
}

document.addEventListener("DOMContentLoaded", () => {
    initForm(refresh);
    initChainView(refresh);

    refresh();
    setInterval(refresh, 5000);
});
