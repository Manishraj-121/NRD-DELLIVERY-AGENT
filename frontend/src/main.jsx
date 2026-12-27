import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Chat from "./Chat";
import Ops from "./Ops";
createRoot(document.getElementById("root")).render(
  <BrowserRouter><Routes>
    <Route path="/chat/:token" element={<Chat/>}/>
    <Route path="/ops" element={<Ops/>}/>
  </Routes></BrowserRouter>
);