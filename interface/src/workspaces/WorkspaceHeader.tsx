import { WritePolicyStatus } from "../lib/write-policy";
import { runActive, runs as workflowRuns, runSchema } from "../lib/workflow-tools";
import { Bot, ChevronDown, FileCheck2, GitBranch, CircleAlert, Play, Settings as SettingsIcon, History, LayoutList, LayoutTemplate, ShieldCheck, Workflow, XCircle } from "lucide-react";
import {StudioIcon} from "./StudioIcon";
import {useWorkspace} from './WorkspaceContext';

export function WorkspaceHeader({studioTheme,onToggleStudioTheme,studioData=false,setStudioData}:{studioTheme?:"light"|"dark";onToggleStudioTheme?:()=>void;studioData?:boolean;setStudioData?:(open:boolean)=>void}) {
 const { textPlannerOpen, mode, workflowBusy, taskTransitionBusy, executionWorkflowBusy, editBusy, openJourneyStage, intentOpen, rightPanelOpen,
  setTextPlannerOpen, setIntentOpen, executionInventoryOpen, setRunPanelOpen, openExecutionInventory, 
  outcomeOpen, setWorkflowReviewOpen, setExecutionInventoryOpen,
  setOutcomeOpen, graphSelection, setInspectorClosed, displayedWorkflow, workflowReviewOpen, requiresWorkflowAuthorization, savedPlannerResult, editedPlan,
  openWorkflowExecution, executeBlocked, executeFromHeader, setReusableOpen, workflowRun, setWorkflowRun, 
  setWorkflowNotice, recordsOpen, openRecords, settingsOpen, setSettingsOpen, advancedOpen, setAdvancedOpen, 
}=useWorkspace();
 const showPlan=()=>{setStudioData?.(false);setTextPlannerOpen(false);setIntentOpen(false);openJourneyStage("review");};
 const showOutcome=()=>{setStudioData?.(false);setWorkflowReviewOpen(false);setExecutionInventoryOpen(false);setIntentOpen(false);setRunPanelOpen(false);setOutcomeOpen(true);};
 const showHistory=()=>{setStudioData?.(false);setRunPanelOpen(false);void openExecutionInventory();};
 const showAsk=()=>{setStudioData?.(false);openJourneyStage("plan");};
 const activity=workflowRun?.cancel_requested&&runActive(workflowRun)?"Stopping workflow…":
  runActive(workflowRun)?"Running workflow…":executionWorkflowBusy?"Processing workflow…":
  taskTransitionBusy?"Processing request…":"";
 const asking=textPlannerOpen&&!rightPanelOpen&&!studioData;
 return <>{studioTheme&&<nav className="studio-rail" aria-label="Studio navigation">
  <img src="/governed-flow.svg" alt="ActionCharter"/>
  <button type="button" title="Ask" aria-label="Ask" aria-current={asking?"page":undefined} disabled={mode==="proposal"||workflowBusy||editBusy} onClick={showAsk}><StudioIcon kind="ask"/></button>
  <button type="button" title="Data" aria-label="Data" aria-current={studioData?"page":undefined} disabled={mode==="proposal"||workflowBusy||editBusy} onClick={()=>{openJourneyStage("plan");setStudioData?.(true);setInspectorClosed(false);requestAnimationFrame(()=>document.getElementById("studio-data")?.focus());}}><StudioIcon kind="data"/></button>
  <button type="button" title="Plan & approve" aria-label="Plan & approve" aria-current={(!textPlannerOpen&&!rightPanelOpen)||workflowReviewOpen?"page":undefined} onClick={showPlan}><StudioIcon kind="plan"/></button>
  <button type="button" title="Results" aria-label="Results" aria-current={outcomeOpen?"page":undefined} onClick={showOutcome}><StudioIcon kind="results"/></button>
  <button type="button" className="studio-run-history" title="Run history" aria-label="Run history" aria-current={executionInventoryOpen?"page":undefined} onClick={showHistory}><StudioIcon kind="evidence"/></button>
  <button className="studio-rail-settings" type="button" title="Settings" aria-label="Studio settings" aria-expanded={settingsOpen} onClick={()=>setSettingsOpen(true)}><SettingsIcon size={20}/></button>
 </nav>}<header className="topbar">
      {studioTheme?<div className="studio-page-title"><strong>{outcomeOpen?"Results":executionInventoryOpen?"Saved runs":studioData?"Data":asking?"Ask":"Plan & approve"}</strong><span>{displayedWorkflow.title}</span>{activity&&<small className="studio-activity-label" role="status">{activity}</small>}<button type="button" className="studio-header-settings" aria-expanded={settingsOpen} onClick={()=>setSettingsOpen(true)}><SettingsIcon size={16}/> Settings</button></div>:<>
      <div className="brand"><span className="brand-mark"><GitBranch size={18}/></span><span>ActionCharter</span></div>
      <nav className="journey-nav" aria-label="Workspace navigation"><div className="journey-steps">
        <button className={`journey-step ${textPlannerOpen ? "active" : ""}`} disabled={mode === "proposal" || workflowBusy || editBusy} onClick={showAsk}><Bot size={16}/><strong>Planner agent</strong></button>
        <button className={`journey-step ${!textPlannerOpen && !intentOpen && !rightPanelOpen ? "active" : ""}`} aria-pressed={!textPlannerOpen && !intentOpen && !rightPanelOpen} onClick={showPlan}><Workflow size={16}/><strong>Flow graph</strong></button>
        <button className={`journey-step ${executionInventoryOpen ? "active" : ""}`} aria-pressed={executionInventoryOpen} onClick={showHistory}><History size={16}/><strong>Execution History</strong></button>
        <button className={`journey-step ${outcomeOpen ? "active" : ""}`} aria-pressed={outcomeOpen} onClick={showOutcome}><FileCheck2 size={16}/><strong>Outcome</strong></button>
      </div></nav></>}
      <div className="top-actions">{studioTheme&&<button className="studio-theme-toggle" type="button" onClick={onToggleStudioTheme}>{studioTheme==="light"?"Dark theme":"Light theme"}</button>}<div className="workflow-primary-actions"><WritePolicyStatus/>
        {graphSelection!=="analytical-session"&&graphSelection!=="chat-history"&&requiresWorkflowAuthorization&&<button className="context-intent-toggle authorize-button" disabled={workflowBusy || editBusy || mode === "proposal" || !savedPlannerResult || Boolean(editedPlan)} onClick={() => { if(studioTheme){setStudioData?.(false);setTextPlannerOpen(false);} void openWorkflowExecution(true); }}><CircleAlert size={16}/> Authorize</button>}
        <button className="context-intent-toggle execute-button" disabled={Boolean(executeBlocked)} title={executeBlocked||"Execute the current workflow"} aria-describedby={executeBlocked?"execute-block-reason":undefined} onClick={()=>{setStudioData?.(false);void executeFromHeader();}}>{studioTheme?<StudioIcon kind="execute"/>:<Play size={16} fill="currentColor"/>} Execute</button>
        </div>
        <button className="context-intent-toggle utility-button" disabled={workflowBusy || editBusy || Boolean(editedPlan)} onClick={() => setReusableOpen(true)}><LayoutTemplate size={15}/> Reusable recipes</button>
        {runActive(workflowRun) && <button className="context-intent-toggle authorize-button" disabled={workflowRun?.cancel_requested} onClick={() => { setRunPanelOpen(true); setWorkflowReviewOpen(false); setExecutionInventoryOpen(false); setOutcomeOpen(false); if(workflowRun)void workflowRuns({action:"cancel",run_id:workflowRun.run_id}).then(value=>setWorkflowRun(runSchema.parse(value))).catch(()=>setWorkflowNotice("Cancellation request failed. Reopen workflow runs to check status.")); }}><XCircle size={15}/>{workflowRun?.cancel_requested ? "Stopping after current operation…" : "Cancel"}</button>}
        <button className="context-intent-toggle utility-button" disabled={mode === "proposal" || workflowBusy || editBusy} aria-expanded={recordsOpen} onClick={() => void openRecords()}><LayoutList size={15}/> Saved records</button>
        {!studioTheme&&<button className="context-intent-toggle utility-button" aria-expanded={settingsOpen} onClick={() => setSettingsOpen(true)}><SettingsIcon size={16}/> Settings</button>}
        <button className="advanced-toggle utility-button" aria-expanded={advancedOpen} aria-controls="advanced-actions" onClick={() => setAdvancedOpen((open) => !open)}><span>{advancedOpen ? "Close Advanced" : "Advanced"}</span><ChevronDown size={15}/></button>
        <div className={`safe-mode ${mode === "proposal" || editedPlan ? "draft-mode" : ""}`}><ShieldCheck size={15}/><span>{mode === "proposal" || editedPlan ? "Draft only" : "Governed"}</span></div>
      </div>
      {studioTheme&&activity&&<div className="studio-activity-progress" aria-hidden="true"/>}
    </header></>;
}
