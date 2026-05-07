// Chain module — визуализация цепочки блоков
import { getChain, getBatch } from "./api.js";

const PARTICIPANT_LABELS = {
    system: "Genesis",
    farm: "🌾 Ферма",
    processor: "🏭 Переработчик",
    logistics: "🚛 Логистика",
    store: "🏪 Магазин",
};

export const DATA_LABELS = {
    product: "Продукт",
    location: "Локация",
    destination: "Куда",
    vehicle: "Транспорт",
    product_out: "На выходе",
    weight: "Вес",
    weight_in: "Вес (вход)",
    weight_out: "Вес (выход)",
    temperature: "Темп.",
    price: "Цена",
    shelf_life: "Годен до",
    description: "Описание",
};

let filterTimeout = null;

export function initChainView(onFilterChange) {
    const filterInput = document.getElementById("batch-filter");
    const clearBtn = document.getElementById("clear-filter");

    // Debounced фильтрация
    filterInput.addEventListener("input", () => {
        clearTimeout(filterTimeout);
        filterTimeout = setTimeout(() => {
            onFilterChange?.();
        }, 300);
    });

    clearBtn.addEventListener("click", () => {
        filterInput.value = "";
        onFilterChange?.();
    });
}

export async function loadAndRender(filterBatchId = "", tamperInfo = null) {
    const container = document.getElementById("chain-container");

    try {
        let data;
        if (filterBatchId) {
            data = await getBatch(filterBatchId);
        } else {
            data = await getChain();
        }
        renderChain(data.chain, container, tamperInfo);
    } catch (err) {
        container.innerHTML = `<div class="chain-empty">Ошибка загрузки: ${err.message}</div>`;
    }
}

function renderChain(blocks, container, tamperInfo) {
    container.innerHTML = "";

    if (!blocks || blocks.length === 0) {
        container.innerHTML = '<div class="chain-empty">Нет блоков для отображения</div>';
        return;
    }

    blocks.forEach((block, i) => {
        // Стрелка перед каждым блоком кроме первого
        if (i > 0) {
            const arrow = document.createElement("div");
            arrow.className = "block-arrow";
            container.appendChild(arrow);
        }

        const isTampered = tamperInfo && !tamperInfo.valid && tamperInfo.block_index === block.index;
        const tamperedField = isTampered ? tamperInfo.field_name : null;
        const card = createBlockCard(block, isTampered, tamperedField);
        container.appendChild(card);
    });
}

function createBlockCard(block, isTampered = false, tamperedField = null) {
    const card = document.createElement("div");
    const isGenesis = block.participant === "system";
    const participantClass = isGenesis ? "genesis" : `participant-${block.participant}`;
    const tamperedClass = isTampered ? " tampered" : "";
    card.className = `block-card ${participantClass}${tamperedClass}`;

    if (isTampered) {
        const warn = document.createElement("div");
        warn.className = "block-tamper-warn";
        warn.textContent = tamperedField
            ? `⚠ Изменено поле: ${DATA_LABELS[tamperedField] || tamperedField}`
            : "⚠ Целостность нарушена";
        card.appendChild(warn);
    }

    // Header: participant + index
    const header = document.createElement("div");
    header.className = "block-header";

    const participantEl = document.createElement("span");
    participantEl.className = `block-participant ${block.participant}`;
    participantEl.textContent = PARTICIPANT_LABELS[block.participant] || block.participant;
    header.appendChild(participantEl);

    const indexEl = document.createElement("span");
    indexEl.className = "block-index";
    indexEl.textContent = `#${block.index}`;
    header.appendChild(indexEl);

    card.appendChild(header);

    // Batch ID
    const batchEl = document.createElement("div");
    batchEl.className = "block-batch";
    batchEl.textContent = `Партия: ${block.batch_id}`;
    card.appendChild(batchEl);

    // Timestamp
    const timeEl = document.createElement("div");
    timeEl.className = "block-time";
    const date = new Date(block.timestamp);
    timeEl.textContent = date.toLocaleString("ru-RU");
    card.appendChild(timeEl);

    // Data fields
    const dataEntries = Object.entries(block.data || {});
    if (dataEntries.length > 0) {
        const dataEl = document.createElement("div");
        dataEl.className = "block-data";

        for (const [key, value] of dataEntries) {
            if (value === null || value === undefined) continue;
            const item = document.createElement("div");
            const label = DATA_LABELS[key] || key;
            let displayValue = value;
            if (["weight", "weight_in", "weight_out"].includes(key)) displayValue = `${value} кг`;
            if (key === "temperature") displayValue = `${value}°C`;
            if (key === "price") displayValue = `${value} ₽/кг`;
            item.innerHTML = `<span>${label}:</span> <strong>${displayValue}</strong>`;
            dataEl.appendChild(item);
        }

        card.appendChild(dataEl);
    }

    // Hash
    const hashEl = document.createElement("div");
    hashEl.className = "block-hash";
    hashEl.textContent = `${block.hash.substring(0, 8)}... ← ${block.previous_hash.substring(0, 8)}`;
    card.appendChild(hashEl);

    return card;
}
