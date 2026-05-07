// Form module — логика формы добавления событий
import { addEvent } from "./api.js";

// Какие поля показываются для каждого участника
const FIELD_VISIBILITY = {
    farm:       ["product", "location", "weight", "description"],
    processor:  ["product-out", "location", "temperature", "weight-in", "weight-out", "description"],
    logistics:  ["location", "destination", "vehicle", "temperature", "description"],
    store:      ["location", "temperature", "weight", "price", "shelf-life", "description"],
};

// Все переключаемые поля формы
const ALL_FIELDS = [
    "product", "location", "destination", "vehicle", "product-out",
    "weight", "weight-in", "weight-out", "temperature",
    "price", "shelf-life", "description",
];

const PARTICIPANT_LABELS = {
    farm: "Ферма",
    processor: "Переработчик",
    logistics: "Логистика",
    store: "Магазин",
};

export function initForm(onBlockAdded) {
    const form = document.getElementById("event-form");
    const participantSelect = document.getElementById("participant");
    const messageEl = document.getElementById("form-message");
    const submitBtn = document.getElementById("submit-btn");

    // Переключение видимости полей при смене участника
    participantSelect.addEventListener("change", () => {
        const participant = participantSelect.value;
        const visible = FIELD_VISIBILITY[participant] || [];

        for (const field of ALL_FIELDS) {
            const group = document.querySelector(`.field-${field}`);
            if (group) {
                group.classList.toggle("hidden", !visible.includes(field));
            }
        }
    });

    // Отправка формы
    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        messageEl.textContent = "";
        messageEl.className = "form-message";

        const participant = participantSelect.value;
        const batchId = document.getElementById("batch-id").value.trim();

        if (!participant || !batchId) {
            showMessage("Выберите участника и укажите ID партии", "error");
            return;
        }

        // Собираем данные из видимых полей
        const data = {};
        const visible = FIELD_VISIBILITY[participant] || [];

        // Маппинг: id элемента → ключ в API
        const fieldMap = {
            "product": "product",
            "location": "location",
            "destination": "destination",
            "vehicle": "vehicle",
            "product-out": "product_out",
            "weight": "weight",
            "weight-in": "weight_in",
            "weight-out": "weight_out",
            "temperature": "temperature",
            "price": "price",
            "shelf-life": "shelf_life",
            "description": "description",
        };

        // Числовые поля
        const numericFields = ["weight", "weight-in", "weight-out", "temperature", "price"];

        for (const fieldId of visible) {
            const el = document.getElementById(fieldId);
            if (!el) continue;
            const raw = el.value.trim();
            if (!raw) continue;

            const key = fieldMap[fieldId];
            data[key] = numericFields.includes(fieldId) ? parseFloat(raw) : raw;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = "Добавление...";

        try {
            const block = await addEvent({
                batch_id: batchId,
                participant,
                data,
            });

            showMessage(
                `Блок #${block.index} добавлен (${PARTICIPANT_LABELS[participant]})`,
                "success"
            );

            // Сбрасываем форму, сохраняя batch_id для удобства
            const savedBatchId = batchId;
            form.reset();
            document.getElementById("batch-id").value = savedBatchId;

            // Скрываем все доп. поля
            for (const field of ALL_FIELDS) {
                const group = document.querySelector(`.field-${field}`);
                if (group) group.classList.add("hidden");
            }

            if (onBlockAdded) onBlockAdded();
        } catch (err) {
            showMessage(err.message, "error");
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = "Добавить блок";
        }
    });

    function showMessage(text, type) {
        messageEl.textContent = text;
        messageEl.className = `form-message ${type}`;
    }
}
