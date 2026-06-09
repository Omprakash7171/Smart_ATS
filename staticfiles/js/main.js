document.addEventListener('DOMContentLoaded', function() {
    setTimeout(function() {
        document.querySelectorAll('.alert').forEach(function(alert) {
            let bsAlert = new bootstrap.Alert(alert);
            setTimeout(function() { bsAlert.close(); }, 5000);
        });
    }, 100);

    document.querySelectorAll('.btn-loading').forEach(function(btn) {
        btn.addEventListener('click', function() {
            this.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> Loading...';
            this.disabled = true;
        });
    });

    document.querySelectorAll('input, textarea, select').forEach(function(el) {
        if (el.classList.contains('form-control') || el.classList.contains('form-select')) {
            if (el.hasAttribute('required') && !el.value) {
                el.classList.add('is-invalid');
            }
        }
    });
});
