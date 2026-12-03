"use client";

import { useEffect, useRef, useState } from "react";
import { getAuth } from "../../lib/auth";

export default function Callback() {
  const started = useRef(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (started.current) return;
    started.current = true;

    getAuth().signinRedirectCallback()
      .then(() => window.location.replace("/"))
      .catch(() => setError("Authentication failed. Please sign in again."));
  }, []);

  return (
    <main className="login">
      <div className="eyebrow">SECURE IDENTITY GATEWAY</div>
      <h1>Authenticating identity</h1>
      <p>{error || "Validating your enterprise session..."}</p>
      {error && <a href="/">Return to dashboard</a>}
    </main>
  );
}
