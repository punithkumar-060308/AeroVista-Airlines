import { BrowserRouter } from "react-router-dom";
import { AppRouter } from "./app/router";
import { Navbar } from "./components/Navbar";
import { SplashOverlay } from "./components/SplashOverlay";
import { AuthProvider } from "./context/AuthContext";

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <SplashOverlay />
        <Navbar />
        <main>
          <AppRouter />
        </main>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
