import { useEffect, useState } from "react";

export function SplashOverlay() {
  const [visible, setVisible] = useState(true);
  const [fading, setFading] = useState(false);

  useEffect(() => {
    const fadeTimer = setTimeout(() => setFading(true), 700);
    const hideTimer = setTimeout(() => setVisible(false), 1100);
    return () => {
      clearTimeout(fadeTimer);
      clearTimeout(hideTimer);
    };
  }, []);

  if (!visible) return null;

  return (
    <div
      className={`splash-overlay ${fading ? "splash-fade-out" : ""}`}
      aria-hidden="true"
      onClick={() => setVisible(false)}
    >
      <div className="splash-content">
        <div className="splash-plane">&#9992;</div>
        <div className="splash-title">AeroVista Airlines</div>
        <div className="splash-subtitle">Preparing your boarding experience...</div>
      </div>
    </div>
  );
}
