document.addEventListener('DOMContentLoaded', function () {
    const image = document.getElementById('zoom-product-image');
    const zoomInBtn = document.getElementById('zoom-in-btn');
    const zoomOutBtn = document.getElementById('zoom-out-btn');
    const zoomResetBtn = document.getElementById('zoom-reset-btn');
    const thumbButtons = document.querySelectorAll('.thumb-btn');
    const optionPills = document.querySelectorAll('.option-pill');
    const colorDots = document.querySelectorAll('.color-dot');

    if (!image) return;

    let scale = 1;

    const updateZoom = () => {
        image.style.transform = `scale(${scale})`;
    };

    if (zoomInBtn) {
        zoomInBtn.addEventListener('click', function () {
            scale = Math.min(scale + 0.2, 2.5);
            updateZoom();
        });
    }

    if (zoomOutBtn) {
        zoomOutBtn.addEventListener('click', function () {
            scale = Math.max(scale - 0.2, 1);
            updateZoom();
        });
    }

    if (zoomResetBtn) {
        zoomResetBtn.addEventListener('click', function () {
            scale = 1;
            updateZoom();
        });
    }

    thumbButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            thumbButtons.forEach(function (item) {
                item.classList.remove('active');
            });
            button.classList.add('active');
            const thumbImage = button.querySelector('img');
            if (thumbImage) {
                image.src = thumbImage.src;
                scale = 1;
                updateZoom();
            }
        });
    });

    optionPills.forEach(function (pill) {
        pill.addEventListener('click', function () {
            optionPills.forEach(function (item) {
                item.classList.remove('active');
            });
            pill.classList.add('active');
        });
    });

    colorDots.forEach(function (dot) {
        dot.addEventListener('click', function () {
            colorDots.forEach(function (item) {
                item.classList.remove('active');
            });
            dot.classList.add('active');
        });
    });
});
