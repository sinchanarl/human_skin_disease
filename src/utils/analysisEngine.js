export const analyzeSkin = async (imageSrc) => {
    try {
        // Convert base64 to blob
        const res = await fetch(imageSrc);
        const blob = await res.blob();

        const formData = new FormData();
        formData.append('image', blob, 'skin_image.jpg');

        const response = await fetch('http://localhost:8000/analyze/report', {
            method: 'POST',
            body: formData,
            // Header is no longer needed as API Key is hardcoded in backend
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Analysis failed');
        }

        const data = await response.json();

        // Adjust coordinates if they are 0-1000 to percentages 0-100
        if (data.bounding_box) {
            data.bounding_box.x_min = data.bounding_box.x_min / 10;
            data.bounding_box.y_min = data.bounding_box.y_min / 10;
            data.bounding_box.x_max = data.bounding_box.x_max / 10;
            data.bounding_box.y_max = data.bounding_box.y_max / 10;
        }

        return data;
    } catch (error) {
        console.error("Analysis Error:", error);
        return {
            skin_status: "Error",
            clinical_risk: {
                recommendation: `Failed to connect to backend: ${error.message}. Ensure the FastAPI server is running at http://localhost:8000.`
            }
        };
    }
};
