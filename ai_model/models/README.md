# AI Models Directory

Trained model weights (`*.pt`, `*.pth`, `*.onnx`, etc.) are **gitignored**.

## Current Status

**No trained model artifact is currently present.**

The backend API checks this directory / database `model_versions` table and reports `model_unavailable` honestly until a model trained on a verified dataset with real held-out evaluation metrics is registered.
