import { useState } from "react";
import { ReviewSavedCodeStep } from "../components/ReviewSavedCodeStep";
import { InventoryProblems } from "../components/InventoryProblems";
import { ReusableRecipesPanel } from "../components/ReusableRecipesPanel";
import { runs as workflowRuns, runSchema } from "../lib/workflow-tools";
import { X } from "lucide-react";
import { plannerWorkflow } from './model';
import {useWorkspace} from './WorkspaceContext';

export function SavedRecordsWorkspace({ studio = false }: { studio?: boolean }) {
 const [codePlan, setCodePlan] = useState<string>();
 const { recordsOpen, setRecordsOpen, openRecords, recordsNotice, savedPlanInventory, sortedSavedPlans, 
  resumeSavedPlan, setEditNotice, setWorkflow, setLocalGraph, setShowActiveGraph, setGraphSelection, 
  setBaseGraphSelection, setSelectedId, setEditedPlan, setWorkflowReview, setTextPlannerOpen, 
  recipeInventory, sortedRecipes, openSavedRecipes, reusableOpen, setWorkflowRun, setReusableOpen, 
  setRunPanelOpen, setWorkflowReviewOpen, setOutcomeOpen, setExecutionInventoryOpen, setWorkflowNotice, 
  plannerResult, acceptReusablePlan, setIntentOpen, 
}=useWorkspace();
 return <>{recordsOpen && <div className="template-overlay"><section className="record-workspace" role="dialog" aria-modal="true" aria-labelledby="records-title"><header className="template-workspace-head"><h2 id="records-title">Saved records</h2><button aria-label="Close saved records" onClick={() => { setRecordsOpen(false); setCodePlan(undefined); }}><X size={18}/></button></header><button className="context-intent-toggle" onClick={() => void openRecords()}>Refresh records</button>{recordsNotice && <p role="status">{recordsNotice}</p>}<InventoryProblems label="Saved plans" items={savedPlanInventory?.invalid_records} count={savedPlanInventory?.invalid_record_count} truncated={savedPlanInventory?.invalid_records_truncated}/><InventoryProblems label="Saved recipes" items={recipeInventory?.invalid_records} count={recipeInventory?.invalid_record_count} truncated={recipeInventory?.invalid_records_truncated}/><h3>Saved plans · {savedPlanInventory?.plan_count ?? "unavailable"}</h3>{savedPlanInventory && !savedPlanInventory.plans.length && <p>{savedPlanInventory.invalid_record_count?"No valid saved plans available. Review unavailable records above.":"No saved plans yet. Generate a plan to store its validated proposal."}</p>}{sortedSavedPlans.map((item) => <article className="execution-attempt" key={item.plan_sha256}><strong>{item.planner_result.plan.summary}</strong><p>{item.planner_result.plan.steps.length} steps · {new Date(item.saved_at).toLocaleString()}</p><button className="context-intent-toggle" onClick={() => {
  if (studio && item.planner_result.plan.steps.length > 1
      && item.planner_result.plan.steps.every(step => step.skill === "sandbox_python_step")) {
    setCodePlan(item.plan_filename);
    return;
  }
  void resumeSavedPlan(item); setEditNotice("");  setWorkflow(plannerWorkflow(item.planner_result)); setLocalGraph(null); setShowActiveGraph(false); setGraphSelection("live-plan"); setBaseGraphSelection("live-plan"); setSelectedId("planned_planner"); setEditedPlan(null); setWorkflowReview(null); setRecordsOpen(false); setTextPlannerOpen(true); }}>Open plan</button>{codePlan === item.plan_filename &&
  <ReviewSavedCodeStep key={codePlan} savedPlan={codePlan} autoLoad/>}</article>)}<h3>Saved recipes · {recipeInventory?.recipe_count ?? "unavailable"}</h3>{recipeInventory && !recipeInventory.recipes.length && <p>{recipeInventory.invalid_record_count?"No valid saved recipes available. Review unavailable records above.":"No saved recipes yet."}</p>}{sortedRecipes.map((item) => <article className="execution-attempt" key={item.recipe_sha256}><strong>{item.recipe_id}</strong><p>{item.steps.length} steps · {new Date(item.saved_at).toLocaleString()}</p><button className="context-intent-toggle" onClick={() => { setRecordsOpen(false); void openSavedRecipes(item.recipe_sha256); }}>Open recipe</button></article>)}</section></div>}
{reusableOpen && <ReusableRecipesPanel onInspectRun={(id)=>{void workflowRuns({action:"read",run_id:id}).then(value=>{setWorkflowRun(runSchema.parse(value));setReusableOpen(false);setRunPanelOpen(true);setWorkflowReviewOpen(false);setOutcomeOpen(false);setExecutionInventoryOpen(false);setTextPlannerOpen(false);}).catch(()=>setWorkflowNotice("Recorded outcome is unavailable; no operation was retried."));}} base={plannerResult} onClose={() => setReusableOpen(false)} onPlan={acceptReusablePlan} onDiscuss={(message,successfulMethodId)=>{setReusableOpen(false);setTextPlannerOpen(true);setIntentOpen(false);setRunPanelOpen(false);setWorkflowReviewOpen(false);setOutcomeOpen(false);setExecutionInventoryOpen(false);window.dispatchEvent(new CustomEvent("actioncharter:planner-compose-message",{detail:{message,successfulMethodId}}));}}/>}</>;
}
