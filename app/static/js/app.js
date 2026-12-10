// Общие помощники интерфейса. Специфика страниц — в отдельных блоках ниже.
// Правило проекта: подтверждения только через appConfirm(), не браузерный confirm().

/** Показывает тост в правом нижнем углу. Текст вставляется как текст, не как HTML. */
function showToast(message, options = {}) {
  const stack = document.querySelector("[data-toast-stack]");
  if (!stack) {
    return;
  }
  const toast = document.createElement("div");
  toast.className = "toast" + (options.error ? " is-error" : "");
  toast.setAttribute("role", "status");
  toast.textContent = String(message);
  stack.append(toast);
  window.setTimeout(() => toast.remove(), options.duration ?? 4000);
}

/**
 * Окно подтверждения на <dialog id="app-confirm">. Возвращает Promise<boolean>.
 * Использование: if (await appConfirm("Удалить запись?")) { ... }
 */
function appConfirm(title, options = {}) {
  const dialog = document.getElementById("app-confirm");
  if (!dialog || typeof dialog.showModal !== "function") {
    // Без поддержки <dialog> остаётся только спросить браузером — это запасной путь.
    return Promise.resolve(window.confirm(title));
  }
  const titleNode = dialog.querySelector(".modal-title");
  const textNode = dialog.querySelector("[data-confirm-text]");
  const okButton = dialog.querySelector("[data-confirm-ok]");

  if (titleNode) {
    titleNode.textContent = title;
  }
  if (textNode) {
    textNode.textContent = options.text ?? "";
    textNode.hidden = !options.text;
  }
  if (okButton) {
    okButton.textContent = options.okText ?? "ОК";
    okButton.className = "btn " + (options.danger ? "btn-danger" : "btn-primary");
  }

  return new Promise((resolve) => {
    const onClose = () => {
      dialog.removeEventListener("close", onClose);
      resolve(dialog.returnValue === "ok");
    };
    dialog.addEventListener("close", onClose);
    dialog.returnValue = "";
    dialog.showModal();
  });
}

/** Проверяет адрес возврата: только внутренний путь, иначе «/». Копия серверного safe_back. */
function safeBack(value, fallback = "/") {
  if (!value) {
    return fallback;
  }
  const text = String(value).replace(/\\/g, "/").replace(/[\u0000-\u001f]/g, "");
  return text.startsWith("/") && !text.startsWith("//") ? text : fallback;
}

/** Удаление элемента по data-атрибуту с подтверждением; переход — по data-back. */
async function initDeleteButtons() {
  document.querySelectorAll("[data-delete]").forEach((button) => {
    button.addEventListener("click", async () => {
      const ok = await appConfirm("Удалить запись?", {
        text: "Действие нельзя отменить.",
        okText: "Удалить",
        danger: true,
      });
      if (!ok) {
        return;
      }
      try {
        const response = await fetch(button.dataset.delete, { method: "DELETE" });
        if (!response.ok) {
          throw new Error("HTTP " + response.status);
        }
        window.location.assign(safeBack(button.dataset.back, "/"));
      } catch (error) {
        showToast("Не удалось удалить: " + error.message, { error: true });
      }
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initDeleteButtons();
});
