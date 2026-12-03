"use client";

import { useEffect, useState } from "react";
import { demoData, demoAssessment, addDemoEvent } from "../lib/demo.mjs";
import { getAuth } from "../lib/auth";

import {
  ShieldCheck, Activity, Users, Fingerprint,
  AlertTriangle, Lock, RefreshCw, LogOut,
  Radar, ScanFace, Database, Cpu, ChevronRight
} from "lucide-react";

import {
  PieChart, Pie, Cell, Tooltip,
  ResponsiveContainer
} from "recharts";

const DEMO = process.env.NEXT_PUBLIC_AUTHGUARD_DEMO === "true";
const API = "http://127.0.0.1:8025/api/v1";
const colors = ["#34d399", "#60a5fa", "#fbbf24", "#fb7185"];

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [data, setData] = useState(null);
  const [identity, setIdentity] = useState(null);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [scenario, setScenario] = useState("normal");
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("ALL");
  const [selected, setSelected] = useState(null);
  const [node, setNode] = useState("Document");

  async function request(path, token, options = {}) {
    const current = await getAuth().getUser();
    if (!current || current.expired) throw new Error("Session expired. Sign in again.");
    token = current.access_token;
    const response = await fetch(API + path, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`
      }
    });

    if (!response.ok) {
      throw new Error(
        response.status === 401
          ? "Session expired. Please sign out and sign in again."
          : `Request rejected: HTTP ${response.status}`
      );
    }

    return response.json();
  }

  async function refresh(current) {
    setError("");
    if (DEMO) { setData(demoData()); setResult(null); setSelected(null); return; }

    try {
      const me = await request("/identity/me", current.access_token);
      setIdentity(me);

      const records = await request(
        "/intelligence/analytics",
        current.access_token
      );

      setData(records);
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => {
    if (DEMO) {
      setUser({});
      setIdentity({username: "Demo visitor", roles: []});
      setData(demoData());
      setLoading(false);
      return;
    }
    const auth = getAuth();
    const loaded = current => setUser(current);
    const expired = () => setError("Session expired. Sign out and sign in again.");
    auth.events.addUserLoaded(loaded);
    auth.events.addAccessTokenExpired(expired);
    auth.getUser()
      .then(current => {
        if (current && !current.expired) {
          setUser(current);
          refresh(current);
        }
      })
      .catch(() => setError("Unable to restore session"))
      .finally(() => setLoading(false));
    return () => { auth.events.removeUserLoaded(loaded); auth.events.removeAccessTokenExpired(expired); };
  }, []);

  async function simulate() {
    setBusy(true);
    setError("");

    if (DEMO) {
      const assessment = demoAssessment(scenario);
      setResult(assessment);
      setData(previous => addDemoEvent(previous, assessment));
      setBusy(false);
      return;
    }

    const attack = scenario === "attack";
    const suspicious = scenario === "suspicious";

    try {
      const assessment = await request(
        "/intelligence/assess",
        user.access_token,
        {
          method: "POST",
          body: JSON.stringify({
            evidence: {
              subject_id: "synthetic-dashboard-" + Date.now(),
              document_type: "epassport",
              document_valid: true,
              issuer_trusted: true,
              signature_verified: !attack,
              biometric_similarity: attack ? 0.25 : 0.98,
              liveness_verified: !attack,
              hardware_attestation_verified: !suspicious,
              authoritative_source_verified: true
            },
            signals: {
              failed_logins: attack ? 50 : suspicious ? 6 : 0,
              login_velocity: attack ? 100 : suspicious ? 12 : 2,
              travel_speed_kmh: attack ? 12000 : 20,
              device_trusted: !(attack || suspicious),
              suspicious_ip: attack,
              biometric_similarity: attack ? 0.25 : 0.98,
              liveness_verified: !attack,
              credential_age_days: attack ? 0 : 365
            }
          })
        }
      );

      setResult(assessment);
      await refresh(user);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return <main className="login"><h2>Initializing AuthGuard...</h2></main>;
  }

  if (!user) {
    return (
      <main className="login">
        <div className="orb">
          <ShieldCheck size={90}/>
        </div>

        <div className="eyebrow">NEXT GENERATION IDENTITY SECURITY</div>

        <h1>ZeroTrust <span>AuthGuard</span></h1>

        <p>Enterprise identity assurance, adaptive authentication and fraud intelligence.</p>

        <button onClick={() =>
          getAuth().signinRedirect({prompt:"login"})
            .catch(() => setError("Unable to initiate sign in"))
        }>
          <Lock size={18}/> Secure enterprise sign in
          <ChevronRight size={18}/>
        </button>

        {error && <p className="critical">{error}</p>}

        <div className="protocols">
          <span>OIDC</span>
          <span>PKCE</span>
          <span>MFA</span>
          <span>FIDO2</span>
          <span>RBAC</span>
        </div>
      </main>
    );
  }

  const summary = data?.summary || {};

  const chart = [
    {name:"Allowed",value:summary.allowed || 0},
    {name:"Step-up MFA",value:summary.step_up || 0},
    {name:"Review",value:summary.reviews || 0},
    {name:"Denied",value:summary.denied || 0}
  ];

  const canAssess = DEMO || identity?.roles?.some(role =>
    ["security-analyst","identity-admin","risk-reviewer"].includes(role)
  );

  const events = (data?.events || []).filter(e => (filter === "ALL" || e.decision === filter) && `${e.subject_id} ${e.severity} ${e.decision}`.toLowerCase().includes(query.toLowerCase()));
  const risk = result?.fraud?.risk_score;
  const nodes = [
    ["Document", "document", 90, 65], ["Issuer", "issuer", 310, 65],
    ["Biometrics", "biometric", 65, 190], ["Attestation", "attestation", 335, 190],
    ["Behavior", "behavior", 200, 260]
  ];
  const failed = (result?.identity?.failed_checks || []).map(String);
  return (
    <div className="shell">
      <aside>
        <div className="brand"><ShieldCheck/> AUTHGUARD</div>
        <small>ENTERPRISE SECURITY</small>

        <nav>
          <a href="#overview"><Activity/> Command center</a>
          <a href="#simulation"><Fingerprint/> Identity assurance</a>
          <a href="#intelligence"><Radar/> Fraud intelligence</a>
          <a href="#trust"><Fingerprint/> Trust graph</a>
          <a href="#events"><Database/> Security analytics</a>
        </nav>

        <div className="sidecard">
          <ShieldCheck size={26}/>
          <h3>Zero Trust</h3>
          <small>Never trust. Always verify.</small>
        </div>

        <div className="sidebarFooter">{DEMO ? "PUBLIC DEMO / V2.0" : "SYNTHETIC LAB / V2.0"}</div>
      </aside>

      <main className="workspace">
        <header>
          <div>
            <div className="eyebrow">ENTERPRISE IDENTITY INTELLIGENCE</div>
            <h1>Identity Command Center</h1>
          </div>

          <div className="toolbar">
            <span>{identity?.username || "Authenticated"}</span>

            <button onClick={() => refresh(user)} aria-label={DEMO ? "Reset demo" : "Refresh"}>
              <RefreshCw size={16}/>{DEMO && "Reset demo"}
            </button>

            {DEMO ? <a href="https://github.com/S18-01/ZeroTrust-AuthGuard" target="_blank" rel="noreferrer">Source code</a> : <button onClick={async () => {
              try { await getAuth().signoutRedirect(); } catch(e) { setError(e.message); }
            }}>
              <LogOut size={16}/> Sign out
            </button>}
          </div>
        </header>

        {DEMO && <div className="demoNotice"><strong>Public interactive demo</strong> · Synthetic fixtures and simulated ML outcomes only. No live authentication, database, or security enforcement. Changes reset on reload.</div>}
        {error && <div className="error">{error}</div>}

        <section className="hero">
          <div>
            <div className="eyebrow">IDENTITY DEFENSE PLATFORM</div>
            <h2>Identity is the<br/>new perimeter.</h2>
            <p>Machine learning, identity assurance and explainable risk decisions in one security workspace.</p>
            <span className="tag">SYNTHETIC LAB ENVIRONMENT</span>
          </div>

          <div className="heroGraphic">
            <div className="ring ring1"/>
            <div className="ring ring2"/>
            <div className="ring ring3"/>
            <ShieldCheck size={90}/>
          </div>
        </section>

        <section className="metrics" id="overview">
          {[
            ["Identity assessments",summary.total,Users],
            ["Denied transactions",summary.denied,Lock],
            ["Manual review",summary.reviews,AlertTriangle],
            ["Average risk",summary.average_risk?.toFixed(1),Activity]
          ].map(([label,value,Icon]) => (
            <article className="panel metric" key={label}>
              <Icon size={23} color="#60a5fa"/>
              <p>{label}</p>
              <strong>{value ?? "--"}</strong>
            </article>
          ))}
        </section>

        <section className="split trustSection" id="trust">
          <article className="panel">
            <div className="sectionTitle"><Fingerprint size={20}/><h2>Identity trust graph</h2></div>
            <p>Explore the evidence relationships for the latest synthetic assessment.</p>
            <svg viewBox="0 0 400 300" className="trustGraph" aria-label="Synthetic identity evidence graph">
              <circle cx="200" cy="145" r="83" fill="none" stroke="#29466f" strokeDasharray="3 7"/>
              {nodes.map(([name,key,x,y]) => <g key={name}><line x1="200" y1="145" x2={x} y2={y} stroke={node===name?"#60a5fa":"#344b67"} strokeWidth="2"/><circle cx={x} cy={y} r="23" fill={node===name?"#254c80":"#15253b"} stroke={failed.some(f=>f.includes(key))?"#fb7185":"#60a5fa"}/><text x={x} y={y+38} textAnchor="middle" fill="#cbd5e1" fontSize="11">{name}</text></g>)}
              <circle cx="200" cy="145" r="38" fill="#17365b" stroke="#60a5fa"/><text x="200" y="149" textAnchor="middle" fill="#e2e8f0" fontSize="12">IDENTITY</text>
            </svg>
            <div className="nodeButtons">{nodes.map(([name])=><button key={name} aria-pressed={node===name} onClick={()=>setNode(name)}>{name}</button>)}</div>
            <div className="detail"><b>{node}</b><p>{!result?"Run an assessment to populate evidence.":node==="Behavior"?`${DEMO ? "Simulated ML anomaly" : "ML anomaly"}: ${result.fraud.ml_anomaly?"Detected":"Not detected"}`:failed.filter(f=>f.includes(nodes.find(n=>n[0]===node)[1])).join(", ")||"No matching failed check reported. See full verification results."}</p></div>
          </article>
          <article className="panel"><div className="sectionTitle"><ShieldCheck size={20}/><h2>Verification pipeline</h2></div><p>{DEMO ? "Simulated evidence checks, not real document validation." : "Actual backend evidence checks, not real document validation."}</p>
          {result ? <><div className="assuranceNumber">{result.identity.assurance_score}/100</div><p>{result.identity.assurance_level}</p><div className="checks">{(Array.isArray(result.identity.checks)?result.identity.checks.map((v,i)=>[String(i+1),v]):Object.entries(result.identity.checks||{})).map(([k,v])=><div key={k}><span>{k.replaceAll("_"," ")}</span><b>{typeof v==="boolean"?(v?"PASS":"FAIL"):typeof v==="object"?JSON.stringify(v):String(v)}</b></div>)}</div><p>Failed checks: {failed.join(", ")||"None"}</p></>:<div className="empty">Awaiting security assessment</div>}</article>
        </section>
        <section className="split">
          <article className="panel" id="intelligence">
            <div className="sectionTitle">
              <Radar size={20}/>
              <h2>Fraud intelligence</h2>
            </div>

            <p>Identity decision distribution</p>

            <div style={{height:260}}>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={chart}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={70}
                    outerRadius={105}
                    paddingAngle={3}
                  >
                    {chart.map((item,i) => (
                      <Cell key={item.name} fill={colors[i]}/>
                    ))}
                  </Pie>
                  <Tooltip/>
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="legend">
              {chart.map((item,i) => (
                <span key={item.name} style={{color:colors[i]}}>
                  {item.name}: {item.value}
                </span>
              ))}
            </div>
          </article>

          <article className="panel" id="simulation">
            <div className="sectionTitle">
              <ScanFace size={20}/>
              <h2>Identity investigation lab</h2>
            </div>

            <p>Evaluate synthetic document, device and behavioral signals.</p>

            <select value={scenario}
              onChange={e => setScenario(e.target.value)}>
              <option value="normal">Verified employee</option>
              <option value="suspicious">Suspicious authentication</option>
              <option value="attack">Identity spoofing attack</option>
            </select>

            <button disabled={!canAssess || busy} onClick={simulate}>
              <Cpu size={18}/>
              {busy ? "Analyzing..." : "Run security assessment"}
            </button>

            {!canAssess && <p>Analyst or reviewer privileges required.</p>}

            {result && (
              <div className="result">
                <div className="eyebrow">ASSESSMENT RESULT</div>

                <h2>{result.decision}</h2>

                <div className="gauge" style={{"--risk":`${risk}%`,"--riskColor":risk>=80?"#fb7185":risk>=30?"#fbbf24":"#34d399"}}><div><strong>{risk}</strong><small> / 100 RISK</small></div></div>

                <div className="riskbar">
                  <div style={{
                    width:result.fraud.risk_score+"%",
                    background:result.fraud.risk_score >= 80
                      ? "#fb7185" : "#60a5fa"
                  }}/>
                </div>

                <p>{result.identity.assurance_level}</p>
                <p>{DEMO ? "Simulated ML anomaly" : "ML anomaly"}: {result.fraud.ml_anomaly ? "Detected" : "Not detected"}</p>

                <h3>Risk indicators</h3><div className="checks">{(result.fraud.risk_indicators||[]).map(x=><div key={x}>{x}</div>)}</div>
                <h3>Investigation recommendations</h3><p>{result.investigation.human_approval_required?"Human approval required":"Routine monitoring"} · Advisory only</p>

                {result.investigation.recommended_actions.map(action =>
                  <p key={action}>{action}</p>
                )}
              </div>
            )}
          </article>
        </section>

        <section className="panel" id="events">
          <div className="sectionTitle">
            <Database size={20}/>
            <h2>Identity security event stream</h2>
          </div>

          <p>{DEMO ? "Synthetic browser-only assessment records" : "Persistent PostgreSQL assessment records"}</p>

          <div className="eventControls"><input aria-label="Search recent events" placeholder="Search subject, severity or decision" value={query} onChange={e=>setQuery(e.target.value)}/><select aria-label="Filter decision" value={filter} onChange={e=>setFilter(e.target.value)}>{["ALL","ALLOW","STEP_UP_MFA","MANUAL_REVIEW","DENY"].map(x=><option key={x}>{x}</option>)}</select></div><p>{events.length} matching recent records {DEMO ? "(up to 100 demo records)" : "(API returns up to 100)"}</p>
          {selected && <div className="detail"><button onClick={()=>setSelected(null)}>Close details</button><h3>{selected.subject_id}</h3><p>{selected.decision} · {selected.severity} · Risk {selected.risk_score}/100</p><p>{new Date(selected.created_at).toLocaleString()}</p></div>}
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>Subject</th>
                  <th>Risk</th>
                  <th>Severity</th>
                  <th>Decision</th>
                  <th>Timestamp</th>
                </tr>
              </thead>

              <tbody>
                {events.map(event => (
                  <tr key={event.id}>
                    <td><button className="eventLink" onClick={()=>setSelected(event)}>{event.subject_id}</button></td>
                    <td>{event.risk_score}/100</td>
                    <td className={event.severity.toLowerCase()}>
                      {event.severity}
                    </td>
                    <td>{event.decision}</td>
                    <td>{new Date(event.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <footer>
          ZeroTrust AuthGuard | Synthetic identity data |
          Advisory security decisions
        </footer>
      </main>
    </div>
  );
}

