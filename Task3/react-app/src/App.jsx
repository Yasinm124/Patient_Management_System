import { useState } from "react";
import "./App.css";

const BASE_URL = "http://localhost:8000/api";

function App() {
  // ---------------- FORM STATE ----------------
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    gender: "",
    birthDate: "",
    phone: "",
    email: "",
    city: "",
    country: "",
  });

  const [patientId, setPatientId] = useState("");
  const [searchText, setSearchText] = useState("");

  // ---------------- PAGINATION STATE ----------------
  const [patients, setPatients] = useState([]);
  const [currentPage, setCurrentPage] = useState(1);
  const recordsPerPage = 10;

  // ---------------- HANDLERS ----------------
  const onChange = (e) =>
    setFormData({ ...formData, [e.target.name]: e.target.value });

  const buildPayload = () => ({
    firstName: formData.firstName,
    lastName: formData.lastName,
    gender: formData.gender,
    birthDate: formData.birthDate,
    telecom: [
      { system: "phone", value: formData.phone },
      { system: "email", value: formData.email },
    ],
    address: {
      city: formData.city,
      country: formData.country,
    },
  });

  // ---------------- CRUD CALLS ----------------
  const apiCall = async (url, method, body = null) => {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: body ? JSON.stringify(body) : null,
    });

    const data = await res.json();
    alert("Operation successful");
    console.log(data);
  };

  // ---------------- FETCH ALL PATIENTS ----------------
  const fetchPatients = async () => {
    const res = await fetch(`${BASE_URL}/patients`);
    const data = await res.json();

    setPatients(data.entry || []);
    setCurrentPage(1);
  };

  // ---------------- PAGINATION LOGIC ----------------
  const indexOfLast = currentPage * recordsPerPage;
  const indexOfFirst = indexOfLast - recordsPerPage;
  const currentPatients = patients.slice(indexOfFirst, indexOfLast);

  // ---------------- UI ----------------
  return (
    <div className="container">
      <h1>FHIR Patient Management Portal</h1>

      {/* ---------------- FORM ---------------- */}
      <div className="card">
        <h2>Patient Information</h2>
        <div className="grid">
          <input name="firstName" placeholder="First Name" onChange={onChange} />
          <input name="lastName" placeholder="Last Name" onChange={onChange} />

          <select name="gender" onChange={onChange}>
            <option value="">Gender</option>
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="other">Other</option>
          </select>

          <input type="date" name="birthDate" onChange={onChange} />
          <input name="phone" placeholder="Phone" onChange={onChange} />
          <input name="email" placeholder="Email" onChange={onChange} />
          <input name="city" placeholder="City" onChange={onChange} />
          <input name="country" placeholder="Country" onChange={onChange} />
        </div>
      </div>

      {/* ---------------- ACTIONS ---------------- */}
      <div className="card">
        <h2>CRUD Operations</h2>
        <input
          className="full"
          placeholder="Patient ID"
          value={patientId}
          onChange={(e) => setPatientId(e.target.value)}
        />

        <div className="buttons">
          <button onClick={() => apiCall(`${BASE_URL}/patients`, "POST", buildPayload())}>
            Create
          </button>
          <button onClick={() => apiCall(`${BASE_URL}/patients/${patientId}`, "GET")}>
            Get
          </button>
          <button onClick={fetchPatients}>List Patients</button>
          <button onClick={() => apiCall(`${BASE_URL}/patients/${patientId}`, "PUT", buildPayload())}>
            Update
          </button>
          <button
            className="danger"
            onClick={() => apiCall(`${BASE_URL}/patients/${patientId}`, "DELETE")}
          >
            Delete
          </button>
        </div>
      </div>

      {/* ---------------- SEARCH ---------------- */}
      <div className="card">
        <h2>Search</h2>
        <input
          className="full"
          placeholder="Search by patient name"
          value={searchText}
          onChange={(e) => setSearchText(e.target.value)}
        />
        <button onClick={() => apiCall(`${BASE_URL}/patients?name=${searchText}`, "GET")}>
          Search
        </button>
      </div>

      {/* ---------------- PAGINATED LIST ---------------- */}
      <div className="card">
        <h2>Patient List (10 per page)</h2>

        {currentPatients.map((item, index) => (
          <div key={index} className="patient-row">
            <strong>ID:</strong> {item.resource.id} <br />
            <strong>Name:</strong>{" "}
            {item.resource.name?.[0]?.given?.[0]}{" "}
            {item.resource.name?.[0]?.family}
            <hr />
          </div>
        ))}

        <div className="buttons">
          <button
            disabled={currentPage === 1}
            onClick={() => setCurrentPage(currentPage - 1)}
          >
            Previous
          </button>

          <button
            disabled={indexOfLast >= patients.length}
            onClick={() => setCurrentPage(currentPage + 1)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;
