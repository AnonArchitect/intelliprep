/**
 * Footer component for IntelliPrep application
 */
const Footer = () => {
  return (
    <footer className="bg-surface border-t border-border py-md mt-auto">
      <div className="container text-center text-secondary">
        <p>© {new Date().getFullYear()} IntelliPrep - AI Interview Coach</p>
        <p className="text-sm">Powered by FastAPI, React, and OpenAI</p>
      </div>
    </footer>
  );
};

export default Footer;
