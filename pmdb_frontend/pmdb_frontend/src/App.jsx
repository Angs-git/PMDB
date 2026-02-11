// src/App.jsx
import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import ColumnMapping from './components/ColumnMapping';
import MasterDataView from './components/MasterDataView';
import './App.css';

function App() {
  const [step, setStep] = useState(1); // 1: Upload, 2: Mapping, 3: View Data
  const [uploadData, setUploadData] = useState(null);
  const [processResult, setProcessResult] = useState(null);

  const handleUploadSuccess = (data) => {
    setUploadData(data);
    setStep(2);
  };

  const handleMappingComplete = (result) => {
    setProcessResult(result);
    setStep(3);
  };

  const handleReset = () => {
    setStep(1);
    setUploadData(null);
    setProcessResult(null);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>🏢 Property Master Data Builder (PMDB)</h1>
        <div className="workflow-steps">
          <div className={step >= 1 ? 'step active' : 'step'}>1. Upload</div>
          <div className={step >= 2 ? 'step active' : 'step'}>2. Map Columns</div>
          <div className={step >= 3 ? 'step active' : 'step'}>3. View Data</div>
        </div>
      </header>

      <main className="app-main">
        {step === 1 && (
          <FileUpload onUploadSuccess={handleUploadSuccess} />
        )}

        {step === 2 && uploadData && (
          <ColumnMapping 
            uploadData={uploadData} 
            onMappingComplete={handleMappingComplete}
          />
        )}

        {step === 3 && (
          <>
            <MasterDataView processResult={processResult} />
            <div className="reset-section">
              <button onClick={handleReset} className="reset-button">
                ➕ Upload Another File
              </button>
            </div>
          </>
        )}
      </main>

      <footer className="app-footer">
        <p>PMDB v1.0 - Property Master Data Builder</p>
      </footer>
    </div>
  );
}

export default App;
