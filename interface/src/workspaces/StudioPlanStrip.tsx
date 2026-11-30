import {ArrowRight, FileInput, Workflow} from 'lucide-react';
import type {InterfacePlannerResult} from '../lib/interface-api';
import {skillLabel} from '../lib/skill-labels';
import {plannerInputPaths} from './model';
import {useWorkspace} from './WorkspaceContext';

export function StudioPlanStrip({result}:{result:InterfacePlannerResult}){
 const {setSelectedId,setInspectorClosed,setWorkflowReviewOpen}=useWorkspace();
 const count=plannerInputPaths(result).length;
 return <ol className="studio-plan-strip" aria-label="Workflow sequence">
  <li><FileInput size={16}/><span>Inputs</span><strong>{count} {count===1?'source':'sources'}</strong></li>
  {result.plan.steps.map(step=><li key={step.step_id}>
   <ArrowRight className="studio-step-arrow" size={15} aria-hidden="true"/>
   <button type="button" onClick={()=>{setSelectedId(`planned_${step.step_id}`);setInspectorClosed(false);setWorkflowReviewOpen(false);}}>
    <span><Workflow size={15}/> {step.step_id.replace('_',' ')}</span><strong>{skillLabel(step.skill)}</strong>
   </button>
  </li>)}
 </ol>;
}
