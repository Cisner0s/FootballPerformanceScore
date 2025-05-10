// src/components/CardHome.jsx
import { Link } from "react-router-dom";

export default function CardHome({ title, image, to, onClick, className = "" }) {
  const content = (
    <div
      onClick={onClick}
      className={`relative group cursor-pointer overflow-hidden shadow-lg w-full h-full ${className}`}
    >
      <img
        src={image}
        alt={title}
        className="w-full h-full object-cover group-hover:brightness-75 transition-all duration-300"
      />
      <div className="absolute bottom-0 w-full bg-black/60 py-4 text-center">
        <h2 className="text-white text-xl font-bold tracking-wide uppercase">
          {title}
        </h2>
      </div>
    </div>
  );

  return to ? <Link to={to}>{content}</Link> : content;
}
