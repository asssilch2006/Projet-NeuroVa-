import numpy as np


def run_retina_inference(
    image_path: str, model_path: str, thresholds_path: str, progress_callback=None
):
    if progress_callback:
        progress_callback(40)
    # Placeholder integration point for your exact PyTorch pipeline.
    # The output shape matches your current notebook result contract.
    probabilities = {
        "No DR": 0.01,
        "Mild DR": 0.93,
        "Moderate DR": 0.03,
        "Severe DR": 0.02,
        "Proliferative DR": 0.01,
    }
    diagnosis = max(probabilities, key=probabilities.get)
    confidence = float(probabilities[diagnosis])
    if progress_callback:
        progress_callback(85)
    return {
        "model_type": "diabetic_retinopathy",
        "source_path": image_path,
        "model_path": model_path,
        "thresholds_path": thresholds_path,
        "class_id": int(np.argmax(list(probabilities.values()))),
        "diagnosis": diagnosis,
        "confidence": confidence,
        "probabilities": probabilities,
    }

