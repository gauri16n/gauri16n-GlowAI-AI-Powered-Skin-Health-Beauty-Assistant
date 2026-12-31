# GlowAI Work Progress

This document records the work completed and the current limitations as of 2026-12-31.

## Completed

- Inspected the README and application files.
- Identified duplicate Streamlit entry points and startup scripts.
- Identified that several dashboards use randomized mock skin scores.
- Identified hardcoded credentials and exposed-looking API/database secrets.
- Replaced example credentials with explicit placeholders.
- Changed database configuration to use environment variables.
- Added `.env` loading to database modules.
- Removed hardcoded PostgreSQL passwords from application code.
- Removed emoji-based console output that could fail with Windows code page encoding.
- Made MediaPipe an optional FastAPI dependency so API startup can continue when MediaPipe fails to import.
- Updated Protobuf requirements for compatibility with TensorFlow.
- Verified that the FastAPI entry point imports successfully in demo mode.
- Verified the modified Python files compile.
- Audited the image dataset:
  - 1,203 images
  - `clear skin`
  - `dark spots`
  - `puffy eyes`
  - `wrinkles`
  - JPEG and PNG images

## Model Decision

**Selected model: EfficientNetB0 with transfer learning**

Reasons:

- Strong transfer-learning performance on image classification.
- Efficient for a small dataset of approximately 1,203 images.
- Supports CPU and GPU training.
- Smaller and faster than larger EfficientNet variants.
- Suitable for a 224 x 224 input pipeline.

The available dataset currently supports a **4-class image classifier**:

1. Clear skin
2. Dark spots
3. Puffy eyes
4. Wrinkles

The dataset does **not** contain acne or blackhead folders, so the project cannot honestly train a model for those conditions from this dataset alone.

## Current Model Limitations

- Folder labels indicate broad image categories, not measured severity scores.
- The model cannot provide clinically accurate 0-5 wrinkle or percentage-based scores without severity labels.
- The model cannot provide acne or blackhead predictions without dedicated labeled images.
- Image quality, crop consistency, age diversity, and skin-tone diversity should be reviewed before deployment.
- A classification model is not a replacement for medical diagnosis.

## Security Actions Still Required

- Revoke or rotate any Gemini API key that was previously committed or shared.
- Change any database password that was previously committed or shared.
- Copy `.env.example` to `.env` and fill in local secrets.
- Never commit `.env`.
- Ensure database credentials and API keys are not present in Git history.

## Next Model Work

1. Train EfficientNetB0 using the four available dataset folders.
2. Save the trained model and label mapping.
3. Evaluate it on a held-out test set.
4. Add a face-crop/preprocessing step.
5. Integrate the saved model into the FastAPI analysis endpoint.
6. Replace randomized dashboard fallback results with explicit model or unavailable states.
7. Add dedicated labeled acne and blackhead datasets before claiming those predictions.

## Recommended Production Interpretation

Until severity labels and additional datasets are available, the application should present model output as a **skin-condition classification** or **condition probability**, not as a medically validated score. The FastAPI response can expose the predicted condition and confidence while clearly separating unsupported metrics.
