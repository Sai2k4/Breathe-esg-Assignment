import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

const API_BASE = "http://127.0.0.1:8000/api";

function App() {
  const [records, setRecords] = useState([]);
  const [sapFile, setSapFile] = useState(null);
  const [utilityFile, setUtilityFile] = useState(null);
  const [travelFile, setTravelFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchRecords = async () => {
    const res = await axios.get(`${API_BASE}/records/`);
    setRecords(res.data);
  };

  useEffect(() => {
  const loadRecords = async () => {
    await fetchRecords();
  };

  loadRecords();
}, []);

  const uploadFile = async (type, file) => {
    if (!file) {
      alert("Please select a file first");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);

    try {
      await axios.post(`${API_BASE}/uploads/${type}/`, formData);
      alert("File uploaded successfully");
      fetchRecords();
    } catch (error) {
      alert("Upload failed");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const approveRecord = async (id) => {
    await axios.post(`${API_BASE}/records/${id}/approve/`);
    fetchRecords();
  };

  const rejectRecord = async (id) => {
    await axios.post(`${API_BASE}/records/${id}/reject/`);
    fetchRecords();
  };

  const lockRecord = async (id) => {
    try {
      await axios.post(`${API_BASE}/records/${id}/lock/`);
      fetchRecords();
    } catch (error) {
      console.error(error);
      alert("Only approved records can be locked");
    }
  };

  const total = records.length;
  const pending = records.filter((r) => r.status === "PENDING").length;
  const flagged = records.filter((r) => r.status === "FLAGGED").length;
  const approved = records.filter((r) => r.status === "APPROVED").length;
  const locked = records.filter((r) => r.status === "LOCKED").length;

  return (
    <div className="page">
      <header className="header">
        <h1>Breathe ESG Data Ingestion Prototype</h1>
        <p>
          Upload SAP, Utility, and Travel data. Normalize activity records.
          Review suspicious rows and approve them for audit.
        </p>
      </header>

      <section className="cards">
        <div className="card">
          <h3>Total Rows</h3>
          <p>{total}</p>
        </div>
        <div className="card">
          <h3>Pending</h3>
          <p>{pending}</p>
        </div>
        <div className="card warning">
          <h3>Flagged</h3>
          <p>{flagged}</p>
        </div>
        <div className="card success">
          <h3>Approved</h3>
          <p>{approved}</p>
        </div>
        <div className="card locked">
          <h3>Locked</h3>
          <p>{locked}</p>
        </div>
      </section>

      <section className="upload-section">
        <h2>Upload Source Files</h2>

        <div className="upload-grid">
          <div className="upload-box">
            <h3>SAP Fuel / Procurement CSV</h3>
            <input type="file" accept=".csv" onChange={(e) => setSapFile(e.target.files[0])} />
            <button disabled={loading} onClick={() => uploadFile("sap", sapFile)}>
              Upload SAP
            </button>
          </div>

          <div className="upload-box">
            <h3>Utility Electricity CSV</h3>
            <input type="file" accept=".csv" onChange={(e) => setUtilityFile(e.target.files[0])} />
            <button disabled={loading} onClick={() => uploadFile("utility", utilityFile)}>
              Upload Utility
            </button>
          </div>

          <div className="upload-box">
            <h3>Travel CSV</h3>
            <input type="file" accept=".csv" onChange={(e) => setTravelFile(e.target.files[0])} />
            <button disabled={loading} onClick={() => uploadFile("travel", travelFile)}>
              Upload Travel
            </button>
          </div>
        </div>
      </section>

      <section className="table-section">
        <h2>Analyst Review Dashboard</h2>

        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Source</th>
                <th>Scope</th>
                <th>Category</th>
                <th>Date</th>
                <th>Quantity</th>
                <th>Unit</th>
                <th>CO2e</th>
                <th>Status</th>
                <th>Warning</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {records.map((record) => (
                <tr key={record.id}>
                  <td>{record.id}</td>
                  <td>{record.source_type}</td>
                  <td>{record.scope}</td>
                  <td>{record.category}</td>
                  <td>{record.activity_date || "-"}</td>
                  <td>{record.quantity}</td>
                  <td>{record.unit_normalized}</td>
                  <td>{record.co2e ? record.co2e.toFixed(2) : "-"}</td>
                  <td>
                    <span className={`status ${record.status.toLowerCase()}`}>
                      {record.status}
                    </span>
                  </td>
                  <td className="warning-text">{record.warning || "-"}</td>
                  <td>
                    <div className="action-buttons">
                      <button onClick={() => approveRecord(record.id)}>Approve</button>
                      <button onClick={() => rejectRecord(record.id)}>Reject</button>
                      <button onClick={() => lockRecord(record.id)}>Lock</button>
                    </div>
                  </td>
                </tr>
              ))}

              {records.length === 0 && (
                <tr>
                  <td colSpan="11" className="empty">
                    No records yet. Upload sample CSV files first.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

export default App;