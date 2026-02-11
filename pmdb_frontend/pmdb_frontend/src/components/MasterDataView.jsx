// src/components/MasterDataView.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const MasterDataView = ({ processResult }) => {
  const [activeTab, setActiveTab] = useState('customers');
  const [customers, setCustomers] = useState([]);
  const [properties, setProperties] = useState([]);
  const [search, setSearch] = useState('');
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadData();
    loadStats();
  }, [activeTab, search]);

  const loadData = async () => {
    setLoading(true);
    try {
      if (activeTab === 'customers') {
        const response = await axios.get(`http://localhost:8000/api/customers/?search=${search}`);
        setCustomers(response.data.results);
      } else {
        const response = await axios.get(`http://localhost:8000/api/properties/?search=${search}`);
        setProperties(response.data.results);
      }
    } catch (err) {
      console.error('Error loading data:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/stats/');
      setStats(response.data);
    } catch (err) {
      console.error('Error loading stats:', err);
    }
  };

  const handleExport = async (type) => {
    try {
      const response = await axios.get(`http://localhost:8000/api/export/?type=${type}`, {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `PMDB_Export_${type}.xlsx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.error('Export failed:', err);
    }
  };

  return (
    <div className="master-data-container">
      <h2>Master Database</h2>

      {processResult && (
        <div className="success-message">
          ✅ Processing Complete!
          <ul>
            <li>Processed: {processResult.processed_count} rows</li>
            <li>New Customers: {processResult.customers_created}</li>
            <li>New Properties: {processResult.properties_created}</li>
          </ul>
        </div>
      )}

      {stats && (
        <div className="stats-bar">
          <div className="stat-item">
            <span className="stat-label">Total Customers</span>
            <span className="stat-value">{stats.total_customers}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Total Properties</span>
            <span className="stat-value">{stats.total_properties}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Total Uploads</span>
            <span className="stat-value">{stats.total_uploads}</span>
          </div>
        </div>
      )}

      <div className="controls-bar">
        <div className="tabs">
          <button
            className={activeTab === 'customers' ? 'tab active' : 'tab'}
            onClick={() => setActiveTab('customers')}
          >
            👥 Customers
          </button>
          <button
            className={activeTab === 'properties' ? 'tab active' : 'tab'}
            onClick={() => setActiveTab('properties')}
          >
            🏢 Properties
          </button>
        </div>

        <div className="search-bar">
          <input
            type="text"
            placeholder="Search..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="export-buttons">
          <button onClick={() => handleExport('customers')}>
            ⬇️ Export Customers
          </button>
          <button onClick={() => handleExport('properties')}>
            ⬇️ Export Properties
          </button>
          <button onClick={() => handleExport('all')}>
            ⬇️ Export All
          </button>
        </div>
      </div>

      {loading ? (
        <div className="loading">Loading...</div>
      ) : (
        <div className="data-table">
          {activeTab === 'customers' ? (
            <table>
              <thead>
                <tr>
                  <th>Customer ID</th>
                  <th>Name</th>
                  <th>Phone</th>
                  <th>Email</th>
                  <th>Nationality</th>
                  <th>Properties</th>
                </tr>
              </thead>
              <tbody>
                {customers.map((customer) => (
                  <tr key={customer.customer_id}>
                    <td>{customer.customer_id}</td>
                    <td>{customer.name}</td>
                    <td>{customer.phone}</td>
                    <td>{customer.email || '-'}</td>
                    <td>{customer.nationality || '-'}</td>
                    <td>{customer.property_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Customer</th>
                  <th>Customer ID</th>
                  <th>Project</th>
                  <th>Unit</th>
                  <th>Type</th>
                  <th>Registration Date</th>
                </tr>
              </thead>
              <tbody>
                {properties.map((property) => (
                  <tr key={property.id}>
                    <td>{property.customer_name}</td>
                    <td>{property.customer_id}</td>
                    <td>{property.project}</td>
                    <td>{property.unit}</td>
                    <td>{property.property_type || '-'}</td>
                    <td>{property.registration_date || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
};

export default MasterDataView;