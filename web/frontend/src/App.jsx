import { useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from '/vite.svg'
import './index.css'

function App() {
  const [count, setCount] = useState(0)

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-100 text-center">
      <div className="flex gap-4 mb-6">
        <a href="https://vite.dev" target="_blank">
          <img src={viteLogo} className="w-16 hover:scale-110 transition" alt="Vite logo" />
        </a>
        <a href="https://react.dev" target="_blank">
          <img src={reactLogo} className="w-16 hover:scale-110 transition" alt="React logo" />
        </a>
      </div>
      <h1 className="text-4xl font-bold text-blue-600 mb-4">Vite + React + Tailwind</h1>
      <div className="bg-white p-4 rounded shadow">
        <button
          className="bg-blue-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded"
          onClick={() => setCount((count) => count + 1)}
        >
          Count is {count}
        </button>
        <p className="mt-2 text-sm text-gray-700">
          Edit <code>src/App.jsx</code> and save to test HMR
        </p>
      </div>
      <p className="mt-6 text-gray-500">Click on the logos to learn more</p>
      <div className="group relative w-fit mx-auto mt-10">
    <button className="bg-indigo-600 text-white font-semibold px-6 py-2 rounded-lg hover:bg-indigo-700 transition">
      Pasa el ratón
    </button>
    <div className="absolute left-0 mt-2 w-48 bg-white text-sm text-gray-800 border rounded-lg opacity-0 group-hover:opacity-100 transition-opacity shadow-lg p-2">
      ¡Hola desde un tooltip con Tailwind!
    </div>
  </div>

    </div>
  )
}

export default App
