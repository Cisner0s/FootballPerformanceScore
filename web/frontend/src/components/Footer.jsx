// src/components/Footer.jsx
export default function Footer({ className = "" }) {
  return (
    <footer
      className={`footer footer-center footer-horizontal bg-base-100 text-base-content p-10 transition-all duration-700 ease-in-out ${className}`}
    >
      <aside className="flex flex-col items-center">
        <p className="font-bold text-center">
          Football Performance Score. Diego Cisneros Morales
          <br />
          Universidad de León. HP SCDS.
        </p>
        <p className="text-sm">© {new Date().getFullYear()} - MIT License</p>
      </aside>

      <nav>
        <h6 className="footer-title mb-2 text-center">Tecnologías</h6>
        <div className="grid grid-flow-col gap-4">
          <a href="https://vitejs.dev" target="_blank" rel="noopener noreferrer">
            <img
              src="/assets/vite.svg"
              alt="Vite"
              className="w-8 h-8 object-contain"
            />
          </a>
          <a href="https://reactjs.org" target="_blank" rel="noopener noreferrer">
            <img
              src="/assets/react.svg"
              alt="React"
              className="w-8 h-8 object-contain"
            />
          </a>
          <a href="https://tailwindcss.com" target="_blank" rel="noopener noreferrer">
            <img
              src="/assets/tailwindcss.svg"
              alt="Tailwind CSS"
              className="w-8 h-8 object-contain"
            />
          </a>
          <a href="https://daisyui.com" target="_blank" rel="noopener noreferrer">
            <img
              src="/assets/daisyUI.svg"
              alt="DaisyUI"
              className="w-8 h-8 object-contain"
            />
          </a>
        </div>
      </nav>
    </footer>
  );
}
