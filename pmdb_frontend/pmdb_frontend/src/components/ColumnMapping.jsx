// src/components/ColumnMapping.jsx
import React, { useState } from 'react';
import axios from 'axios';

const ColumnMapping = ({ uploadData, onMappingComplete }) => {
  const [mapping, setMapping] = useState(uploadData.suggested_mapping || {});
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState(null);

  const fields = [
  { key: 'name', label: 'Name', required: false },
  { key: 'phone', label: 'Phone', required: false },
  { key: 'email', label: 'Email', required: false },
  { key: 'nationality', label: 'Nationality', required: false },
  { key: 'project', label: 'Project *', required: true },
  { key: 'unit', label: 'Unit *', required: true },
  { key: 'property_type', label: 'Property Type', required: false },
  { key: 'registration_date', label: 'Registration Date', required: false },
];


  const handleMappingChange = (field, column) => {
    setMapping({
      ...mapping,
      [field]: column === '' ? undefined : column
    });
  };

  const handleProcess = async () => {
    // Validate required fields
    const missingFields = fields
      .filter(f => f.required && !mapping[f.key])
      .map(f => f.label);

    if (missingFields.length > 0) {
      setError(`Missing required fields: ${missingFields.join(', ')}`);
      return;
    }

    setProcessing(true);
    setError(null);

    try {
      const response = await axios.post('http://localhost:8000/api/process/', {
        file_id: uploadData.file_id,
        mapping: mapping
      });

      onMappingComplete(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Processing failed');
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="column-mapping-container">
      <h2>Map Columns</h2>
      
      <div className="file-info">
        <p>📄 File: <strong>{uploadData.filename}</strong></p>
        <p>📊 Rows: <strong>{uploadData.row_count}</strong></p>
      </div>

      <div className="mapping-table">
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Excel Column</th>
              <th>Preview</th>
            </tr>
          </thead>
          <tbody>
            {fields.map((field) => (
              <tr key={field.key}>
                <td>
                  <strong>{field.label}</strong>
                </td>
                <td>
                  <select
                    value={mapping[field.key] || ''}
                    onChange={(e) => handleMappingChange(field.key, e.target.value)}
                  >
                    <option value="">-- Select Column --</option>
                    {uploadData.columns.map((col) => (
                      <option key={col} value={col}>
                        {col}
                      </option>
                    ))}
                  </select>
                </td>
                <td style={{ fontSize: '12px', color: '#666' }}>
                  {mapping[field.key] && uploadData.preview[0]?.[mapping[field.key]]
                    ? String(uploadData.preview[0][mapping[field.key]]).substring(0, 30)
                    : '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {error && (
        <div className="error-message">
          ❌ {error}
        </div>
      )}

      <div className="action-buttons">
        <button
          onClick={handleProcess}
          disabled={processing}
          className="process-button"
        >
          {processing ? 'Processing...' : 'Process Data'}
        </button>
      </div>

      <div className="preview-section">
        <h3>Data Preview (First 5 rows)</h3>
        <div className="preview-table-wrapper">
          <table className="preview-table">
            <thead>
              <tr>
                {uploadData.columns.map((col) => (
                  <th key={col}>{col}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {uploadData.preview.map((row, idx) => (
                <tr key={idx}>
                  {uploadData.columns.map((col) => (
                    <td key={col}>{String(row[col] || '-')}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ColumnMapping;