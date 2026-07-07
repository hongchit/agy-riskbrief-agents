import React from "react";

interface EdgarContactFormProps {
  email: string;
  setEmail: (val: string) => void;
  organization: string;
  setOrganization: (val: string) => void;
  validationError: string | null;
  placeholderEmail?: string;
  placeholderOrg?: string;
}

export const EdgarContactForm: React.FC<EdgarContactFormProps> = ({
  email,
  setEmail,
  organization,
  setOrganization,
  validationError,
  placeholderEmail,
  placeholderOrg,
}) => {
  return (
    <div className="card mb-md">
      <h3 className="card-title">
        <span>📧</span> SEC EDGAR Identity
      </h3>
      <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", marginBottom: "1rem" }}>
        Under SEC requirements, you must declare your email and optionally your organization for User-Agent tracking.
      </p>
      
      <div className="form-group">
        <label className="form-label">Email Address *</label>
        <input
          type="email"
          className="form-input"
          placeholder={placeholderEmail || "analyst@example.com"}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        {validationError && (
          <p style={{ color: "var(--danger)", fontSize: "0.8rem", marginTop: "0.4rem" }}>
            {validationError}
          </p>
        )}
      </div>

      <div className="form-group" style={{ marginBottom: 0 }}>
        <label className="form-label">Organization Name (Optional)</label>
        <input
          type="text"
          className="form-input"
          placeholder={placeholderOrg || "Portfolio Research Partners"}
          value={organization}
          onChange={(e) => setOrganization(e.target.value)}
        />
      </div>
    </div>
  );
};
