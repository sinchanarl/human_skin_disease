import React, { useState, useRef } from 'react';
import { Upload, Camera, Shield, Activity, Search, AlertCircle, RefreshCw } from 'lucide-react';
import { analyzeSkin } from './utils/analysisEngine';
import './App.css';

function App() {
    const [image, setImage] = useState(null);
    const [analyzing, setAnalyzing] = useState(false);
    const [result, setResult] = useState(null);
    const [stage, setStage] = useState(0); // 0: Idle, 1: Verification, 2: Classification, 3: Analysis
    const fileInputRef = useRef(null);

    const handleUpload = (e) => {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (event) => {
                setImage(event.target.result);
                setResult(null);
                setStage(0);
            };
            reader.readAsDataURL(file);
        }
    };

    const startAnalysis = async () => {
        setAnalyzing(true);
        setResult(null);

        // Simulate Stages
        setStage(1); // Verification
        await new Promise(r => setTimeout(r, 1000));
        setStage(2); // Classification
        await new Promise(r => setTimeout(r, 1000));
        setStage(3); // Analysis

        const analysisResult = await analyzeSkin(image);
        setResult(analysisResult);
        setAnalyzing(false);
    };

    const reset = () => {
        setImage(null);
        setResult(null);
        setStage(0);
    };

    return (
        <div className="app-container">
            <header>
                <div className="logo">
                    <Shield className="icon-primary" />
                    <h1>Skin<span>AI</span></h1>
                </div>
                <p className="subtitle">Clinical Skin Disease Detection & Localization</p>
            </header>

            <main>
                {!image ? (
                    <div className="upload-section glass" onClick={() => fileInputRef.current?.click()}>
                        <input
                            type="file"
                            ref={fileInputRef}
                            onChange={handleUpload}
                            hidden
                            accept="image/*"
                        />
                        <div className="upload-content">
                            <div className="icon-circle">
                                <Upload size={40} />
                            </div>
                            <h3>Analyze Human Skin</h3>
                            <p>Drag and drop or click to upload a clinical image</p>
                            <span className="hint">Strictly human skin images only</span>
                        </div>
                    </div>
                ) : (
                    <div className="analysis-grid">
                        <div className="image-panel glass">
                            <div className="image-wrapper">
                                <img src={image} alt="Target" />
                                {result?.bounding_box && (
                                    <div
                                        className="bounding-box-overlay"
                                        style={{
                                            left: `${result.bounding_box.x_min}%`,
                                            top: `${result.bounding_box.y_min}%`,
                                            width: `${result.bounding_box.x_max - result.bounding_box.x_min}%`,
                                            height: `${result.bounding_box.y_max - result.bounding_box.y_min}%`
                                        }}
                                    >
                                        <span className="label">{result.bounding_box.disease_label}</span>
                                    </div>
                                )}
                            </div>
                            <div className="actions">
                                <button className="btn-secondary" onClick={reset}>Reset</button>
                                {!result && !analyzing && (
                                    <button className="btn-primary" onClick={startAnalysis}>Run Multi-Stage Analysis</button>
                                )}
                            </div>
                        </div>

                        <div className="results-panel glass">
                            {analyzing ? (
                                <div className="loader-container">
                                    <div className="spinner"></div>
                                    <div className="stage-tracker">
                                        <p className={stage >= 1 ? 'active' : ''}>1. Human Skin Verification</p>
                                        <p className={stage >= 2 ? 'active' : ''}>2. Health Classification</p>
                                        <p className={stage >= 3 ? 'active' : ''}>3. Disease Localization</p>
                                    </div>
                                </div>
                            ) : result ? (
                                <div className="report-content">
                                    <div className={`status-badge ${result.skin_status.includes('Diseased') ? 'diseased' : 'healthy'}`}>
                                        <Activity size={18} />
                                        {result.skin_status}
                                    </div>

                                    {result.disease_assessment && (
                                        <section className="report-section">
                                            <div className="section-header">
                                                <Search size={18} />
                                                <h4>Disease QA & Assessment</h4>
                                            </div>
                                            <div className="content-card">
                                                <div className="diagnosis-grid">
                                                    <p><strong>Primary:</strong> {result.disease_assessment.primary_diagnosis}</p>
                                                    <p><strong>Severity:</strong> {result.disease_assessment.severity}</p>
                                                </div>
                                                <p className="symptoms"><strong>Symptoms:</strong> {result.disease_assessment.visual_symptoms}</p>
                                            </div>
                                        </section>
                                    )}

                                    {result.explainable_ai && (
                                        <section className="report-section">
                                            <div className="section-header">
                                                <Shield size={18} />
                                                <h4>Explainable AI (XAI)</h4>
                                            </div>
                                            <div className="content-card xai-card">
                                                <p><strong>Indicators:</strong> {result.explainable_ai.key_visual_indicators}</p>
                                                <div className="confidence-meter">
                                                    <span>Confidence</span>
                                                    <div className="bar"><div className="fill" style={{ width: result.explainable_ai.confidence_level }}></div></div>
                                                    <span>{result.explainable_ai.confidence_level}</span>
                                                </div>
                                            </div>
                                        </section>
                                    )}

                                    {result.clinical_risk && (
                                        <section className="report-section">
                                            <div className="section-header danger">
                                                <AlertCircle size={18} />
                                                <h4>Clinical Risk & Recommendation</h4>
                                            </div>
                                            <div className="content-card risk-card">
                                                <p className="risk-level">Risk Level: <span>{result.clinical_risk.risk_level}</span></p>
                                                <p>{result.clinical_risk.recommendation}</p>
                                            </div>
                                        </section>
                                    )}

                                    <div className="json-export">
                                        <button className="btn-ghost" onClick={() => console.log(result)}>
                                            <RefreshCw size={14} /> Copy Machine-Consumable JSON
                                        </button>
                                    </div>
                                </div>
                            ) : (
                                <div className="empty-results">
                                    <Camera size={48} className="icon-muted" />
                                    <p>Upload and analyze to see detailed clinical results</p>
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}

export default App;
