import {coordinationSchema,taskReportSchema,agentMode} from "./agent-coordination";
import { z } from "zod";
import { workflowPost, type WorkflowReview, type WorkflowAuthorization, type InterfacePlannerResult } from "./interface-api";

const parameter = z.object({type:z.enum(["string","array","object","integer","number","boolean","csv_source"]),description:z.string().max(300)});
export const reusableSchema=z.object({id:z.string(),version:z.string(),name:z.string(),description:z.string(),parameters:z.record(parameter),steps:z.array(z.object({step_id:z.string(),skill:z.string()})),output_contract:z.string()}).passthrough();
export type ReusableRecipe=z.infer<typeof reusableSchema>;
export const criticReviewSchema=z.object({status:z.string(),error_code:z.string().optional(),annotation_status:z.string().optional(),source_sha256:z.string().regex(/^[a-f0-9]{64}$/).optional(),model:z.string().max(200).optional(),started_at:z.string().optional(),finished_at:z.string().optional(),evidence_kind:z.string().optional(),execution_authority_granted:z.literal(false).optional(),finding:z.string().optional(),assessment:z.object({deterministic_status:z.string(),conclusion:z.string(),summary:z.string(),findings:z.array(z.string()),limitations:z.array(z.string()),reusable_method:z.object({title:z.string(),purpose:z.string(),operations:z.array(z.string()),limitations:z.array(z.string())}).nullable().optional()}).optional()});
export const successfulMethodSchema=z.object({critic_annotation:z.object({title:z.string(),purpose:z.string(),limitations:z.array(z.string()),operations:z.array(z.string()),run_id:z.string(),model:z.string(),source_sha256:z.string(),evidence_sha256:z.string(),finished_at:z.string(),evidence_kind:z.literal('model_annotation_not_validation'),execution_authority_granted:z.literal(false)}).optional(),method_id:z.string(),name:z.string(),tags:z.array(z.string()),contract_status:z.string(),evidence_kind:z.string(),execution_authority_granted:z.literal(false),operations:z.array(z.object({step_id:z.string(),skill_id:z.string(),name:z.string(),version:z.string(),outputs:z.array(z.string()),validation_required:z.boolean()})),sources:z.array(z.object({run_id:z.string(),plan_sha256:z.string(),evidence_sha256:z.string(),finished_at:z.string()}))});
export type SuccessfulMethod=z.infer<typeof successfulMethodSchema>;
export const recipeCatalogSchema=z.object({recipes:z.array(z.object({definition:reusableSchema,recipe_sha256:z.string(),origin:z.string()})).max(53),successful_records:z.array(successfulMethodSchema).default([]),successful_records_finding:z.string().nullable().optional(),unavailable:z.array(z.object({id:z.string(),name:z.string(),finding:z.string()})).default([])});
export const runSchema=z.object({agent_mode:agentMode.optional(),agent_coordination:coordinationSchema.optional(),agent_report:taskReportSchema.optional(),source_paths:z.array(z.string().max(960)).max(20).optional(),run_id:z.string().regex(/^[a-f0-9]{32}$/),plan_sha256:z.string(),plan_filename:z.string(),conversation_id:z.string().nullable().optional(),status:z.string(),started_at:z.string(),finished_at:z.string().nullable(),cancel_requested:z.boolean(),critic_review:criticReviewSchema.optional(),successful_recipe:z.object({status:z.string(),finding:z.string().optional(),method_id:z.string().optional()}).optional(),failed_step_id:z.string().nullable(),finding:z.string().nullable(),recovery_guidance:z.string(),execution_performed:z.boolean(),result:z.unknown(),partial_outputs:z.array(z.object({step_id:z.string(),path:z.string(),sha256:z.string().nullable(),bytes:z.number(),status:z.string()})).default([]),steps:z.array(z.object({step_id:z.string(),skill_id:z.string(),status:z.string(),started_at:z.string().nullish(),finished_at:z.string().nullish(),depends_on:z.array(z.string()),arguments:z.record(z.unknown()),outcome:z.unknown(),validation_outcome:z.unknown()})).max(20)});
export type WorkflowRun=z.infer<typeof runSchema>;
export const runActive=(run:WorkflowRun|null)=>Boolean(run && ["queued","running","cancelling"].includes(run.status));
export const plannerBase=(result:InterfacePlannerResult)=>{const {agent_id,model,original_request,context_references,plan,warnings}=result;return {agent_id,model,original_request,context_references,plan,warnings};};
export async function recipes(body:unknown){return workflowPost("/api/v1/reusable-recipes",body);}
export async function runs(body:unknown){return workflowPost("/api/v1/workflow/runs",body);}
export async function startWorkflowRun(review:WorkflowReview,authorization:WorkflowAuthorization|null){
  let conversation_id:string|undefined;try{const id=localStorage.getItem("actioncharter:planner-conversation:v1");if(id&&/^[a-f0-9]{32}$/.test(id))conversation_id=id;}catch{/* Linking is optional. */}
  return runSchema.parse(await runs({action:"start",conversation_id,review_outcome:true,workflow:{action:"execute_workflow",conversation_id:review.conversation_id,plan_filename:review.plan_filename,confirmed_plan_sha256:review.plan_sha256,confirmed_review_sha256:review.review_sha256,confirm_execution:true,...(authorization?{plan_approval_filename:authorization.plan_approval_filename,recipe_approval_filename:authorization.recipe_approval_filename}:{})}}));
}

export function runInCurrentChat(run:WorkflowRun|null){try{return Boolean(run?.conversation_id&&run.conversation_id===localStorage.getItem("actioncharter:planner-conversation:v1"));}catch{return false;}}

export function recordedDuration(start: string | null | undefined, end: string | null | undefined) {
  if (!start || !end) return null;
  const seconds = (Date.parse(end) - Date.parse(start)) / 1000;
  return Number.isFinite(seconds) && seconds >= 0 ? `${seconds.toFixed(1)} s` : null;
}

export function workflowProgressPending(run: WorkflowRun | null) {
  return Boolean(run && (runActive(run) || run.successful_recipe?.status === 'pending' ||
    ['queued', 'running'].includes(run.critic_review?.status ?? '')));
}

/** Stream change notifications. Each change reads the existing governed run view. */
export function watchWorkflowRun(runId: string, onRun: (run: WorkflowRun) => boolean, onError: (error: unknown) => void) {
  const stream = new EventSource(`/api/v1/workflow/progress/${runId}`);
  let active = true;
  let reading = false;
  let changed = false;
  let polling = false;
  let timer: ReturnType<typeof setTimeout>;
  const close = () => {active = false; stream.close(); clearTimeout(timer);};
  async function refresh() {
    if (!active) return;
    if (reading) {changed = true; return;}
    reading = true;
    changed = false;
    try {
      const run = runSchema.parse(await runs({action: 'read', run_id: runId}));
      if (!active) return;
      if (run.run_id !== runId) throw new Error('Workflow progress identity mismatch');
      if (!onRun(run)) close();
    } catch (error) {
      if (active) {close(); onError(error);}
    } finally {
      reading = false;
      if (active && polling) timer = setTimeout(refresh, 700);
      else if (active && changed) void refresh();
    }
  }
  stream.onmessage = event => {
    try {
      if (JSON.parse(event.data)?.stage === 'updated') void refresh();
    } catch {
      // Ignore malformed progress frames.
    }
  };
  stream.onerror = () => {
    if (!active || polling) return;
    stream.close();
    polling = true;
    void refresh();
  };
  return close;
}

export function waitForWorkflowStop(initial: WorkflowRun, onProgress: (run: WorkflowRun) => boolean) {
  if (!runActive(initial)) return Promise.resolve(initial);
  return new Promise<WorkflowRun>((resolve, reject) => {
    watchWorkflowRun(initial.run_id, run => {
      if (onProgress(run) && runActive(run)) return true;
      resolve(run);
      return false;
    }, reject);
  });
}
