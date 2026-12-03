// Browser-only illustrative fixtures; no authentication or backend calls.
export function demoAssessment(scenario) {
  const attack = scenario === "attack", suspicious = scenario === "suspicious";
  const checks = {document_valid:true, trusted_issuer:true, valid_signature:!attack, document_not_expired:true, biometric_match:!attack, liveness:!attack, hardware_attestation:!suspicious, authoritative_source:true, unique_identity:true};
  const weights = [15,10,15,10,15,10,10,10,5];
  const score = Object.values(checks).reduce((n,v,i)=>n+(v?weights[i]:0),0);
  const decision = attack?"DENY":suspicious?"MANUAL_REVIEW":"ALLOW";
  const risk_score = attack?100:suspicious?65:0;
  const severity = attack?"CRITICAL":suspicious?"HIGH":"LOW";
  const risk_indicators = attack?["Repeated authentication failures","Potential impossible travel","Biometric mismatch","Failed liveness verification","Simulated ML anomaly"]:suspicious?["Repeated authentication failures","Abnormal login velocity","Untrusted device","Simulated ML anomaly"]:[];
  return {decision, identity:{checks, assurance_score:score, assurance_level:attack?"INSUFFICIENT":suspicious?"MODERATE_LAB_ASSURANCE":"HIGH_LAB_ASSURANCE",failed_checks:Object.keys(checks).filter(k=>!checks[k])},fraud:{risk_score,severity,ml_anomaly:attack||suspicious,risk_indicators},investigation:{human_approval_required:decision!=="ALLOW",recommended_actions:attack?["Recommend blocking transaction","Investigate evidence","Notify security team"]:suspicious?["Request independent evidence","Recommend analyst review"]:["Record the assessment","Continue routine monitoring"]}};
}
function summarize(all) {
 const summary={total:all.length,allowed:0,denied:0,reviews:0,step_up:0,average_risk:0};
 const keys={ALLOW:"allowed",DENY:"denied",MANUAL_REVIEW:"reviews",STEP_UP_MFA:"step_up"};
 for(const e of all){summary[keys[e.decision]]++;summary.average_risk+=e.risk_score;}
 summary.average_risk/=all.length||1;
 return {summary,events:all.slice(0,100),all};
}
export function demoData(){
 const now=Date.now();
 return summarize(Array.from({length:257},(_,i)=>{const decision=i<27?"DENY":i<67?"MANUAL_REVIEW":i<83?"STEP_UP_MFA":"ALLOW";return {id:i+1,subject_id:`demo-subject-${String(i+1).padStart(3,"0")}`,decision,risk_score:i<27?100:i<67?65:i<83?40:0,severity:i<27?"CRITICAL":i<67?"HIGH":i<83?"MEDIUM":"LOW",created_at:new Date(now-i*60000).toISOString()};}));
}
export function addDemoEvent(previous,a){const all=previous?.all||demoData().all;return summarize([{id:all.length+1,subject_id:`demo-assessment-${all.length+1}`,decision:a.decision,risk_score:a.fraud.risk_score,severity:a.fraud.severity,created_at:new Date().toISOString()},...all]);}
