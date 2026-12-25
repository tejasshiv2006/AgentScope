import { createContext, useContext, useState } from "react";

const DemoModeContext = createContext({
  isDemo: true,
  setIsDemo: () => {},
});

export function DemoModeProvider({ children }) {
  const [isDemo, setIsDemo] = useState(true);
  return (
     <DemoModeContext.Provider value={{ isDemo, setIsDemo }}>
       {children}
     </DemoModeContext.Provider>
  );
}

export function useDemoMode() {
  return useContext(DemoModeContext);
}