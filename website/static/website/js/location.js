// document.addEventListener('DOMContentLoaded', function () {
//     const locationText = document.getElementById('device-location-text');
//     const refreshButton = document.getElementById('refresh-location-btn');

//     if (!locationText) return;

//     const setLocationText = (message) => {
//         locationText.textContent = message;
//     };

//     const reverseGeocode = async (latitude, longitude) => {
//         try {
//             const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${latitude}&lon=${longitude}`, {
//                 headers: {
//                     'Accept': 'application/json'
//                 }
//             });

//             if (!response.ok) {
//                 throw new Error('Unable to fetch location details');
//             }

//             const data = await response.json();
//             const address = data.address || {};
//             const city = address.city || address.town || address.village || address.county || '';
//             const state = address.state || '';
//             const country = address.country || '';

//             const finalLocation = [city, state, country].filter(Boolean).join(', ');
//             setLocationText(finalLocation || 'Current location detected');
//         } catch (error) {
//             setLocationText('Location detected, address unavailable');
//         }
//     };

//     const detectLocation = () => {
//         if (!navigator.geolocation) {
//             setLocationText('Geolocation not supported on this device');
//             return;
//         }

//         setLocationText('Fetching your location...');

//         navigator.geolocation.getCurrentPosition(
//             function (position) {
//                 const { latitude, longitude } = position.coords;
//                 reverseGeocode(latitude, longitude);
//             },
//             function () {
//                 setLocationText('Location permission denied');
//             },
//             {
//                 enableHighAccuracy: true,
//                 timeout: 10000,
//                 maximumAge: 300000
//             }
//         );
//     };

//     detectLocation();

//     if (refreshButton) {
//         refreshButton.addEventListener('click', detectLocation);
//     }
// });

document.addEventListener('DOMContentLoaded', function () {
    const locationText = document.getElementById('device-location-text');
    const modal = document.getElementById('locationModal');
    const openModalBtn = document.getElementById('open-location-modal-btn');
    const detectBtn = document.getElementById('detect-location-btn');
    const saveBtn = document.getElementById('save-location-btn');
    const cancelBtn = document.getElementById('cancel-location-btn');
    const closeBtn = document.getElementById('close-location-btn');
    const manualInput = document.getElementById('manual-location');
    const statusText = document.getElementById('location-status-text');
    const storageKey = 'user_location';

    if (!locationText || !modal) return;

    const setStatus = (message) => {
        if (statusText) statusText.textContent = message;
    };

    const setLocation = (value) => {
        locationText.textContent = value;
        localStorage.setItem(storageKey, value);
    };

    const openModal = () => {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
        if (manualInput) {
            manualInput.value = localStorage.getItem(storageKey) || '';
        }
    };

    const closeModal = () => {
        modal.classList.remove('active');
        document.body.style.overflow = '';
    };

    const reverseGeocode = async (latitude, longitude) => {
        const response = await fetch(
            `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${latitude}&lon=${longitude}`,
            {
                headers: {
                    Accept: 'application/json',
                },
            },
        );

        if (!response.ok) {
            throw new Error('Unable to fetch location details');
        }

        const data = await response.json();
        const address = data.address || {};
        const city = address.city || address.town || address.village || address.county || '';
        const state = address.state || '';
        const country = address.country || '';
        return [city, state, country].filter(Boolean).join(', ') || 'Current location detected';
    };

    const detectLocation = () => {
        if (!navigator.geolocation) {
            setStatus('Geolocation is not supported on this device.');
            return;
        }

        setStatus('Fetching your current location...');

        navigator.geolocation.getCurrentPosition(
            async function (position) {
                try {
                    const { latitude, longitude } = position.coords;
                    const detectedLocation = await reverseGeocode(latitude, longitude);
                    if (manualInput) manualInput.value = detectedLocation;
                    setStatus('Location detected successfully. Click save to confirm.');
                } catch (error) {
                    setStatus('We found your coordinates, but could not resolve the address.');
                }
            },
            function () {
                setStatus('Location permission denied. Please type your location manually.');
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 300000,
            },
        );
    };

    const savedLocation = localStorage.getItem(storageKey);
    if (savedLocation) {
        locationText.textContent = savedLocation;
    }

    if (openModalBtn) {
        openModalBtn.addEventListener('click', openModal);
    }

    if (detectBtn) {
        detectBtn.addEventListener('click', detectLocation);
    }

    if (saveBtn) {
        saveBtn.addEventListener('click', function () {
            const value = manualInput ? manualInput.value.trim() : '';
            if (!value) {
                setStatus('Please enter a location before saving.');
                return;
            }
            setLocation(value);
            setStatus('Location saved successfully.');
            closeModal();
        });
    }

    [cancelBtn, closeBtn].forEach(function (button) {
        if (button) {
            button.addEventListener('click', closeModal);
        }
    });

    modal.addEventListener('click', function (event) {
        if (event.target === modal) {
            closeModal();
        }
    });
});
