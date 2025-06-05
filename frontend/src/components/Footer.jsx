/**
 * Footer component for IntelliPrep application
 * Displays copyright information and technology stack
 */
const Footer = () => {
  return (
    <footer style={{
      backgroundColor: 'white',
      borderTop: '1px solid #e5e7eb',
      padding: '1rem 0',
      marginTop: 'auto',
      boxShadow: '0 -1px 3px rgba(0, 0, 0, 0.05)'
    }}>
      <div style={{
        maxWidth: '1200px',
        margin: '0 auto',
        padding: '0 1rem',
        textAlign: 'center',
        color: '#6b7280'
      }}>
        <p style={{ 
          fontSize: '0.95rem',
          margin: '0.25rem 0' 
        }}>© {new Date().getFullYear()} IntelliPrep - AI Interview Coach</p>
        <p style={{ 
          fontSize: '0.85rem',
          margin: '0.25rem 0',
          color: '#9ca3af'
        }}>Powered by FastAPI, React, and OpenAI</p>
      </div>
    </footer>
  );
};

export default Footer;
