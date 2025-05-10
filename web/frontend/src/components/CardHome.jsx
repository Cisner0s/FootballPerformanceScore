// src/components/CardHome.jsx
import { Link } from "react-router-dom";
import { useState, useEffect, useRef } from "react";

export default function CardHome({ title, image, to, onClick, className = "" }) {
  const ref = useRef(null);
  const [inView, setInView] = useState(false);

  useEffect(() => {
    const obs = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setInView(true);
          obs.disconnect();
        }
      },
      { threshold: 0.3 }
    );
    if (ref.current) obs.observe(ref.current);
    return () => obs.disconnect();
  }, []);

  const cardClasses = `
    relative group cursor-pointer overflow-hidden w-full h-full
    shadow-xl hover:shadow-2xl transform transition duration-300
    hover:scale-[1.03]
    ${inView ? "animate-fade-up" : "opacity-0 translate-y-10"}
    ${className}
  `;

  const content = (
    <div ref={ref} onClick={onClick} className={cardClasses}>
      <img
        src={image}
        alt={title}
        loading="lazy"
        className="w-full h-full object-cover transition-all duration-500 group-hover:brightness-75 group-hover:scale-105"
      />
      <div className="absolute bottom-0 w-full bg-black/60 backdrop-blur-sm py-4 text-center">
        <h2 className="text-white text-xl font-bold tracking-wide uppercase transition-transform duration-300 transform group-hover:-translate-y-1">
          {title}
        </h2>
      </div>
    </div>
  );

  return to ? <Link to={to}>{content}</Link> : content;
}
