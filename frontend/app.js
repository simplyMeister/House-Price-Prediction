function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    container.appendChild(toast);
    
    // Remove after animation (3s total)
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

document.getElementById('prediction-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const inputs = [
        'MedInc', 'HouseAge', 'AveRooms', 'AveBedrms', 
        'Population', 'AveOccup', 'Latitude', 'Longitude'
    ];

    const formData = {};
    let hasError = false;

    // Client-side validation
    for (const id of inputs) {
        const value = parseFloat(document.getElementById(id).value);
        if (isNaN(value)) {
            showToast(`${id} is required`, 'error');
            hasError = true;
            return; 
        }
        
        // Strict positive check for everything except Lat/Long which can be negative
        if (['Latitude', 'Longitude'].includes(id)) {
             formData[id] = value;
        } else {
            if (value <= 0) {
                showToast(`${id} must be greater than 0`, 'error');
                hasError = true;
                return;
            }
            formData[id] = value;
        }
    }

    if (hasError) return;

    try {
        const response = await fetch('http://localhost:8000/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        if (!response.ok) {
            // Unprocessable Entity (Validation Error)
            if (response.status === 422) {
                const detail = result.detail[0];
                const msg = detail.msg || "Validation error";
                const loc = detail.loc ? detail.loc[1] : "Field";
                throw new Error(`${loc}: ${msg}`);
            }
            throw new Error(result.error || 'Network error');
        }
        
        if (result.estimated_price) {
            const price = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(result.estimated_price);
            document.getElementById('price-value').textContent = price;
            document.getElementById('result').classList.remove('hidden');
            showToast('Prediction calculation successful!', 'success');
        }

    } catch (error) {
        console.error('Error:', error);
        showToast(error.message, 'error');
    }
});
