import {batchActions} from './workspaces/store';
import {WorkspaceStoreProvider} from './workspaces/WorkspaceStore';
import {WorkspaceContextProvider} from './workspaces/WorkspaceContext';
import {useWorkspaceBindings} from './workspaces/useWorkspaceBindings';
import {useWorkspaceModel} from './workspaces/useWorkspaceModel';
import {useWorkspaceEffects} from './workspaces/useWorkspaceEffects';
import type {WorkspaceActions} from './workspaces/action-contracts';
import {createSettingsActions} from './workspaces/createSettingsActions';
import {createPlannerActions} from './workspaces/createPlannerActions';
import {createGraphActions} from './workspaces/createGraphActions';
import {createResultsActions} from './workspaces/createResultsActions';
import {createSourcesActions} from './workspaces/createSourcesActions';
import {createAdvancedActions} from './workspaces/createAdvancedActions';
import {WorkspaceHeader} from './workspaces/WorkspaceHeader';
import {SettingsWorkspace} from './workspaces/SettingsWorkspace';
import {SavedRecordsWorkspace} from './workspaces/SavedRecordsWorkspace';
import {AdvancedWorkspace} from './workspaces/AdvancedWorkspace';
import {PlannerWorkspace} from './workspaces/PlannerWorkspace';
import {GraphWorkspace} from './workspaces/GraphWorkspace';
import {ResultsWorkspacePanel} from './workspaces/ResultsWorkspacePanel';
import {StudioDataPane} from './workspaces/StudioDataPane';
import {GraphInspector} from './workspaces/GraphInspector';

function WorkspaceShell({studio}:{studio:boolean}) {
 const bindings=useWorkspaceModel(useWorkspaceBindings());
 let actions: WorkspaceActions;
 const context={...bindings,actions:()=>actions};
 actions=batchActions({...createSettingsActions(context), ...createPlannerActions(context), ...createGraphActions(context), ...createResultsActions(context), ...createSourcesActions(context), ...createAdvancedActions(context)},bindings.batchWorkspace);
 const {connectionTarget,selected,newEdgeKind,studioData,setStudioData,studioTheme,setStudioTheme}=bindings;
 const {canConnect}=actions;
 const connectionCompatible = Boolean(connectionTarget && canConnect(selected.id, connectionTarget.id, newEdgeKind));
 const value={...bindings,...actions,connectionCompatible};
 useWorkspaceEffects(value);
 const {appearance,advancedOpen,intentOpen,textPlannerOpen,rightPanelOpen,outcomeOpen,inspectorClosed}=value;
 return <WorkspaceContextProvider value={value}><main className={`app-shell ${advancedOpen ? "advanced-open" : ""}`} data-studio-theme={studio?studioTheme:undefined} data-button-style={studio?undefined:appearance.buttonStyle} data-filled-text={studio?undefined:appearance.filledText}>
 <WorkspaceHeader studioData={studioData} setStudioData={setStudioData} studioTheme={studio?studioTheme:undefined} onToggleStudioTheme={()=>setStudioTheme(theme=>theme==="light"?"dark":"light")}/>
 <SettingsWorkspace/>
 <SavedRecordsWorkspace studio={studio}/>
 <AdvancedWorkspace/>
 <div className={`workspace ${studio&&studioData?"studio-data-page":""} ${intentOpen || textPlannerOpen ? "intent-open" : ""} ${textPlannerOpen ? "text-planner-open" : ""} ${rightPanelOpen ? "right-panel-open" : ""} ${outcomeOpen ? "outcome-page" : ""} ${inspectorClosed ? "inspector-closed" : ""}`}>
  <PlannerWorkspace studio={studio}/>
  <GraphWorkspace studio={studio}/>
  <ResultsWorkspacePanel studio={studio}/>
  {studio&&textPlannerOpen&&!rightPanelOpen?<StudioDataPane full={studioData}/>:<GraphInspector/>}
 </div>
 </main></WorkspaceContextProvider>;
}

export default function App({studio=false}:{studio?:boolean}){return <WorkspaceStoreProvider><WorkspaceShell studio={studio}/></WorkspaceStoreProvider>;}
