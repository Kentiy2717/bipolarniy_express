// Биполярный экспресс — основной JS

document.addEventListener('DOMContentLoaded', function() {
    // Автоскрытие сообщений через 5 секунд
    autoHideMessages();

    // Подтверждение удаления
    initDeleteConfirmation();
});

function autoHideMessages() {
    const messages = document.querySelectorAll('.messages .alert');
    messages.forEach(msg => {
        setTimeout(() => {
            msg.style.opacity = '0';
            setTimeout(() => msg.remove(), 300);
        }, 5000);
    });
}

function initDeleteConfirmation() {
    const deleteButtons = document.querySelectorAll('.delete-confirm');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('Вы уверены?')) {
                e.preventDefault();
            }
        });
    });
}