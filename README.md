# SkinAI - Human Skin Disease Detection & Localization

SkinAI is a clinical decision-support tool designed for the detection and localization of skin diseases from human skin images.

## Features

- **Multi-Stage Analysis Pipeline**:
  - Stage 1: Human Skin Verification.
  - Stage 2: Health Classification (Healthy vs. Diseased).
  - Stage 3: Disease Analysis (QA) and Localization (Bounding Boxes).
- **Premium UI**: Built with React and Vanilla CSS, featuring glassmorphism, smooth animations, and a dark clinical theme.
- **Machine-Consumable Output**: Results are generated in a strict JSON format compatible with medical systems.
- **XAI & Risk Assessment**: Provides explainable AI indicators and clinical risk recommendations.

## Project Structure

- `backend/inference.py`: Python implementation of the 3 key sections (QA, Report, Bounding Box).
- `src/`: React frontend source code.
- `setup.ps1`: Automated installation script for Windows (venv + npm install).
- `requirements.txt`: Python dependencies.

## Installation & Setup

1. **Prerequisites**: Ensure you have Python and Node.js installed.
2. **Run Setup**:
   ```powershell
   ./setup.ps1
   ```
3. **Start Frontend**:
   ```bash
   npm run dev
   ```
4. **Test Backend**:
   ```bash
   python backend/inference.py
   ```

## Prompt-Based Analysis

The system is designed to handle prompt-based inputs:
- **QA Section**: Logic to process clinical questions about lesions.
- **Report Section**: Logic to enforce strict JSON schemas.
- **Bounding Box Section**: Logic to extract and visualize coordinates from prompt outputs.
