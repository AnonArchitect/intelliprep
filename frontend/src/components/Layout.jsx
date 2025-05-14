import { Outlet } from 'react-router-dom';
import Navbar from './Navbar';
import Footer from './Footer';

/**
 * Main layout component for authenticated pages
 * Includes navbar, content area, and footer
 */
const Layout = () => {
  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      
      <main className="container flex-grow py-lg">
        <Outlet />
      </main>
      
      <Footer />
    </div>
  );
};

export default Layout;
