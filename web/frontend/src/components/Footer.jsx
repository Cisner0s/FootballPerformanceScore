// src/components/Footer.jsx
export default function Footer() {
  return (
    <footer className="footer sm:footer-horizontal bg-neutral text-neutral-content p-10">
      <aside>
        <img
            src="/assets/logo.png"
            alt="Logo Football Performance Score"
            className="w-30 h-30 object-contain mb-2"
        />
        <p>
            Football Performance Score. Diego Cisneros Morales
            <br />
            Universidad de León. HP SCDS.
        </p>
      </aside>
      <nav>
        <h5 className="footer-title">Tecnologías</h5>
        <div className="grid grid-flow-col gap-4">
          <a>
             <img
            src="/assets/logo.png"
            alt="Logo Football Performance Score"
            className="w-30 h-30 object-contain mb-2"
            />
          </a>
          <a>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="24"
              height="24"
              viewBox="0 0 24 24"
              className="fill-current"
            >
              <path d="M19.615 3.184c-3.604-.246-11.631-.245..." />
            </svg>
          </a>
          <a>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="24"
              height="24"
              viewBox="0 0 24 24"
              className="fill-current"
            >
              <path d="M9 8h-3v4h3v12h5v-12h3.642l.358-4h-4..." />
            </svg>
          </a>
        </div>
      </nav>
    </footer>
  );
}
