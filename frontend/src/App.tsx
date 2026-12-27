import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./layout/AppLayout";
import "./app.css";
import { Dashboard } from "./pages/Dashboard";
import { MyProjects } from "./pages/MyProjects";
import { NewProject } from "./pages/NewProject";
import { ProjectEditor } from "./pages/ProjectEditor";
import { Settings } from "./pages/Settings";
import { VoiceLibrary } from "./pages/VoiceLibrary";

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/new" element={<NewProject />} />
        <Route path="/projects" element={<MyProjects />} />
        <Route path="/projects/:id" element={<ProjectEditor />} />
        <Route path="/voices" element={<VoiceLibrary />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
