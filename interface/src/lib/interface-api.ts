import { registerSkillNames } from "./skill-labels";
import { z } from "zod";
import { browserRecipeProposalSchema, recipeTemplateCatalogSchema, type BrowserRecipeProposal, type RecipeTemplate } from "./recipe-templates";

const MAX_INTERFACE_RESPONSE_BYTES = 500_000;

const taskIdSchema = z.string().regex(/^task-[a-z0-9][a-z0-9_-]{0,63}$/);
const taskEventSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("recorded_history_only"),
  task_id: taskIdSchema,
  event_reference: z.object({ path: z.string(), sha256: z.string().regex(/^[a-f0-9]{64}$/) }),
  approval_recorded: z.literal(false), execution_performed: z.literal(false),
});
const taskContextSchema = z.object({
  schema_version: z.literal("1.0"), task_id: taskIdSchema,
  event_count: z.number().int().nonnegative().max(200),
  selected_count: z.number().int().nonnegative().max(20), truncated: z.boolean(),
  excerpts: z.array(z.object({
    sequence: z.number().int().positive(),
    event_type: z.enum(["request", "clarification", "selection", "decision", "outcome", "failure", "artifact_reference"]),
    summary: z.string().max(1000), status: z.string().nullable(),
    source: z.object({ path: z.string(), sha256: z.string().regex(/^[a-f0-9]{64}$/) }),
  })).max(20),
  model_called: z.literal(false), execution_performed: z.literal(false),
  context_sha256: z.string().regex(/^[a-f0-9]{64}$/),
});
export type TaskContext = z.infer<typeof taskContextSchema>;
const taskInventorySchema = z.object({
  schema_version: z.literal("1.0"),
  tasks: z.array(z.object({ task_id: taskIdSchema, summary: z.string().max(1000), event_count: z.number().int().positive().max(200), updated_at: z.string(), latest_event_type: z.string(), context_sha256: z.string().regex(/^[a-f0-9]{64}$/) })).max(50),
  findings: z.array(z.object({ task_id: taskIdSchema, finding: z.string() })).max(50),
  truncated: z.boolean(), execution_performed: z.literal(false), approval_recorded: z.literal(false),
});
export type TaskInventory = z.infer<typeof taskInventorySchema>;

export async function loadTaskInventory(): Promise<TaskInventory> {
  const response = await fetch("/api/v1/tasks", { cache: "no-store", credentials: "same-origin" });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("Saved task inventory is unavailable. Restart the updated API.");
  return taskInventorySchema.parse(payload);
}

export async function recordTaskEvent(eventType: "request" | "selection" | "decision" | "outcome" | "failure", summary: string, taskId?: string, details = "") {
  const response = await fetch("/api/v1/tasks/events", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action: "record_task_event", event_type: eventType, summary: z.string().min(1).max(1000).parse(summary), details: z.string().max(8000).parse(details), ...(taskId ? { task_id: taskIdSchema.parse(taskId) } : {}) }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const detail = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(response.status === 404 ? "Task history API is unavailable. Restart the updated interface API." : detail.success ? detail.data.error : "Task history could not be recorded");
  }
  return taskEventSchema.parse(payload);
}

export async function loadTaskContext(taskId: string): Promise<TaskContext> {
  const response = await fetch(`/api/v1/tasks/${taskIdSchema.parse(taskId)}/context`, { cache: "no-store", credentials: "same-origin" });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("Task context could not be reopened");
  return taskContextSchema.parse(payload);
}

const compilationSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("compiled"),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  result: z.object({
    compilation_performed: z.literal(true),
    recipe_saved: z.literal(false),
    approval_performed: z.literal(false),
    execution_performed: z.literal(false),
    recipe: z.object({
      recipe_id: z.string().min(1).max(120),
      steps: z.array(z.object({
        step_id: z.string().min(1).max(120),
        skill_id: z.string().min(1).max(120),
        depends_on: z.array(z.string().min(1).max(120)).max(100),
      }).passthrough()).min(1).max(100),
    }).passthrough(),
    recipe_validation: z.object({
      valid: z.boolean(),
      topological_step_ids: z.array(z.string().max(120)).max(100),
      approval_required_step_ids: z.array(z.string().max(120)).max(100),
      validation_required_step_ids: z.array(z.string().max(120)).max(100),
    }).passthrough(),
  }).passthrough(),
  files_modified: z.literal(false),
  approval_performed: z.literal(false),
  execution_performed: z.literal(false),
});

export type InterfaceCompilation = z.infer<typeof compilationSchema>;

const taskReferenceSchema = z.object({
  status: z.enum(["recorded", "failed", "not_requested"]),
  reason: z.string().optional(),
  task_id: z.string().optional(),
  artifact_path: z.string().optional(),
  artifact_sha256: z.string().regex(/^[a-f0-9]{64}$/).optional(),
});

const savedRecipeSchema = z.object({
  task_reference: taskReferenceSchema.optional(),
  schema_version: z.literal("1.0"),
  status: z.literal("stored"),
  recipe_id: z.string().min(1).max(120),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  recipe_filename: z.string().regex(/^[a-z0-9][a-z0-9_-]*\.[a-f0-9]{64}\.json$/),
  recipe_saved: z.literal(true),
  approval_performed: z.literal(false),
  execution_performed: z.literal(false),
});

export type SavedInterfaceRecipe = z.infer<typeof savedRecipeSchema>;

const inventoryProblemSchema = z.object({
  filename: z.string().max(255), kind: z.enum(["recipe", "plan", "recipe_approval", "plan_approval"]),
  status: z.literal("unavailable"), code: z.string().max(60), reason: z.string().max(300),
  approval_allowed: z.literal(false), execution_allowed: z.literal(false),
});
export type InventoryProblem = z.infer<typeof inventoryProblemSchema>;
const inventoryProblemsShape = {
  invalid_records: z.array(inventoryProblemSchema).max(200).optional(),
  invalid_record_count: z.number().int().nonnegative().optional(),
  invalid_records_truncated: z.boolean().optional(),
};

const savedRecipeInventorySchema = z.object({
  ...inventoryProblemsShape,
  schema_version: z.literal("1.0"),
  status: z.literal("inspected"),
  recipes: z.array(z.object({
    recipe_id: z.string().min(1).max(120),
    recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
    recipe_filename: z.string().regex(/^[a-z0-9][a-z0-9_-]*\.[a-f0-9]{64}\.json$/),
    matching_plan_sha256: z.string().regex(/^[a-f0-9]{64}$/).nullable(),
    plan_definition_link: z.enum(["verified", "blocked", "unavailable"]),
    plan_definition_reason: z.string(),
    saved_at: z.string().datetime({ offset: true }),
    steps: z.array(z.object({
      step_id: z.string().min(1).max(120),
      skill_id: z.string().min(1).max(120),
      depends_on: z.array(z.string().min(1).max(120)).max(100),
    })).min(1).max(100),
    approval_required_step_ids: z.array(z.string().max(120)).max(100),
    validation_required_step_ids: z.array(z.string().max(120)).max(100),
    approvals: z.array(z.object({ approval_id: z.string(), approval_filename: z.string(), decision: z.enum(["approved", "denied"]), step_ids: z.array(z.string()), created_at: z.string(), expires_at: z.string().nullable(), authority_link: z.enum(["verified", "blocked"]), authority_reason: z.string() })).max(500),
  })).max(200),
  recipe_count: z.number().int().nonnegative().max(200),
  inventory_performed: z.literal(true),
  recipe_modified: z.literal(false),
  approval_performed: z.literal(false),
  execution_performed: z.literal(false),
});

export type SavedRecipeInventory = z.infer<typeof savedRecipeInventorySchema>;

const approvalRequestSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("prepared_not_recorded"),
  recipe_id: z.string().min(1).max(120),
  recipe_filename: z.string().regex(/^[a-z0-9][a-z0-9_-]*\.[a-f0-9]{64}\.json$/),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_request_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  steps: z.array(z.object({
    step_id: z.string().min(1).max(120),
    skill_id: z.string().min(1).max(120),
    depends_on: z.array(z.string().min(1).max(120)).max(100).default([]),
  })).min(1).max(100),
  approval_required_step_ids: z.array(z.string().max(120)).min(1).max(100),
  validation_required_step_ids: z.array(z.string().max(120)).max(100),
  approval_recorded: z.literal(false),
  execution_performed: z.literal(false),
});

export type PreparedApprovalRequest = z.infer<typeof approvalRequestSchema>;

const recordedApprovalSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("recorded"),
  approval_id: z.string().min(1).max(120),
  approval_filename: z.string().regex(/^recipe-approval-[a-z0-9-]+\.json$/),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_request_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  decision: z.enum(["approved", "denied"]),
  approved_step_ids: z.array(z.string().max(120)).min(1).max(100),
  created_at: z.string().datetime({ offset: true }),
  expires_at: z.string().datetime({ offset: true }).nullable(),
  secrets_redacted: z.literal(true),
  approval_recorded: z.literal(true),
  execution_performed: z.literal(false),
});

export type RecordedRecipeApproval = z.infer<typeof recordedApprovalSchema>;

const verifiedApprovalSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("verified"),
  approval_id: z.string().min(1).max(120),
  approval_filename: z.string().regex(/^recipe-approval-[a-z0-9-]+\.json$/),
  recipe_id: z.string().min(1).max(120),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_request_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  decision: z.enum(["approved", "denied"]),
  approved: z.boolean(),
  required_step_ids: z.array(z.string().max(120)).max(100),
  approved_step_ids: z.array(z.string().max(120)).max(100),
  missing_step_ids: z.array(z.string().max(120)).max(100),
  reason: z.string().min(1).max(300),
  independent_verification_performed: z.literal(true),
  approval_modified: z.literal(false),
  execution_performed: z.literal(false),
});

export type VerifiedRecipeApproval = z.infer<typeof verifiedApprovalSchema>;

const executionPreviewSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("previewed_not_executed"),
  execution_preview_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  recipe_id: z.string().min(1).max(120),
  recipe_filename: z.string().regex(/^[a-z0-9][a-z0-9_-]*\.[a-f0-9]{64}\.json$/),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_id: z.string().min(1).max(120),
  approval_filename: z.string().regex(/^recipe-approval-[a-z0-9-]+\.json$/),
  approval_request_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  tool_name: z.literal("run_approved_recipe"),
  approved_step_ids: z.array(z.string().max(120)).max(100),
  topological_step_ids: z.array(z.string().max(120)).min(1).max(100),
  steps: z.array(z.object({
    position: z.number().int().positive().max(100),
    step_id: z.string().min(1).max(120),
    skill_id: z.string().min(1).max(120),
    skill_kind: z.string().nullable(),
    access: z.string().nullable(),
    approval_required: z.boolean().nullable(),
    validation_required: z.boolean().nullable(),
    depends_on: z.array(z.string().max(120)).max(100),
    arguments: z.record(z.string(), z.unknown()),
    output_ids: z.array(z.string().max(120)).max(100),
  })).min(1).max(100),
  evidence_destinations: z.array(z.string().max(200)).min(1).max(10),
  approval_reverified: z.literal(true),
  secrets_redacted: z.literal(true),
  execution_available: z.boolean(),
  execution_performed: z.literal(false),
});

export type ExecutionPreview = z.infer<typeof executionPreviewSchema>;

const recipeExecutionSchema = z.object({
  task_references: z.array(taskReferenceSchema).max(3).optional(),
  schema_version: z.literal("1.0"),
  status: z.enum(["validated_success", "validation_failed"]),
  recipe_id: z.string().min(1).max(120),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_id: z.string().min(1).max(120),
  execution_preview_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  step_results: z.array(z.object({
    step_id: z.string().min(1).max(120),
    skill_id: z.string().min(1).max(120),
    status: z.enum(["completed", "validated_success", "validation_failed"]),
    validation_performed: z.boolean(),
    output_ids: z.array(z.string().max(120)).max(100),
    outcome: z.unknown(),
    validation_outcome: z.unknown().nullable(),
  })).min(1).max(100),
  run_result_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  run_result_path: z.string().min(1).max(2000),
  evidence_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  evidence_path: z.string().min(1).max(2000),
  report_path: z.string().min(1).max(2000),
  execution_performed: z.literal(true),
  evidence_recorded: z.literal(true),
  report_written: z.literal(true),
});

export type RecipeExecutionResult = z.infer<typeof recipeExecutionSchema>;

const snakemakeExportPlanSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("previewed_not_exported"),
  export_plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  plan: z.object({
    recipe_id: z.string(), recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/), approval_id: z.string(),
    recipe_filename: z.string(), approval_filename: z.string(),
    approved_step_ids: z.array(z.string()).min(1), topological_step_ids: z.array(z.string()).min(1),
    replay_entrypoint: z.string(), workflow_filename: z.literal("Snakefile"),
    configuration_filename: z.literal("geoagent-replay.json"), manifest_filename: z.literal("snakemake-export-manifest.json"),
    warnings: z.array(z.string()), export_performed: z.literal(false), workflow_executed: z.literal(false), recipe_execution_performed: z.literal(false),
  }).passthrough(),
  export_performed: z.literal(false), contract_validated: z.literal(false), workflow_executed: z.literal(false), recipe_execution_performed: z.literal(false),
});
export type SnakemakeExportPlan = z.infer<typeof snakemakeExportPlanSchema>;

const snakemakeExportResultSchema = z.object({
  schema_version: z.literal("1.0"), status: z.enum(["exported_and_validated", "existing_export_validated"]),
  export_plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  export: z.object({ recipe_id: z.string(), recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/), approval_id: z.string(), export_path: z.string(), workflow_sha256: z.string().regex(/^[a-f0-9]{64}$/), configuration_sha256: z.string().regex(/^[a-f0-9]{64}$/), generated_files: z.array(z.string()).min(3), export_performed: z.boolean(), workflow_executed: z.literal(false), recipe_execution_performed: z.literal(false) }).passthrough(),
  contract: z.object({ passed: z.literal(true), export_path: z.string(), checked_files: z.array(z.string()), violations: z.array(z.string()), warnings: z.array(z.string()), workflow_executed: z.literal(false), recipe_execution_performed: z.literal(false) }).passthrough(),
  export_performed: z.boolean(), export_already_existed: z.boolean(), contract_validated: z.literal(true), workflow_executed: z.literal(false), recipe_execution_performed: z.literal(false),
});
export type SnakemakeExportResult = z.infer<typeof snakemakeExportResultSchema>;

const partialTableOutputsSchema = z.array(z.object({step_id:z.string().max(120),path:z.string().max(960),sha256:z.string().regex(/^[a-f0-9]{64}$/),status:z.literal("present_after_failure")})).max(20).default([]);
const executionProgressSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.enum(["running", "validated_success", "validation_failed", "failed", "interrupted", "cancelled"]),
  execution_preview_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  recipe_id: z.string().min(1).max(120).nullable().optional(),
  recipe_filename: z.string().max(240).nullable().optional(),
  recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/).nullable().optional(),
  started_at: z.string().datetime({ offset: true }),
  finished_at: z.string().datetime({ offset: true }).nullable(),
  failed_step_id: z.string().max(120).nullable(),
  interruption_detected: z.boolean(),
  recovery_guidance: z.string().max(1000).nullable(),
  partial_outputs: partialTableOutputsSchema,
  steps: z.array(z.object({
    step_id: z.string().min(1).max(120),
    skill_id: z.string().min(1).max(120),
    depends_on: z.array(z.string().min(1).max(120)).max(100).default([]),
    status: z.enum(["queued", "running", "completed", "validated_success", "validation_failed", "failed", "interrupted", "cancelled", "skipped"]),
  })).min(1).max(100),
  execution_performed: z.boolean(),
});

export type ExecutionProgress = z.infer<typeof executionProgressSchema>;

const executionInventorySchema = z.object({
  schema_version: z.literal("1.0"),
  attempts: z.array(z.object({
    execution_preview_sha256: z.string().regex(/^[a-f0-9]{64}$/),
    status: z.enum(["running", "validated_success", "validation_failed", "failed", "interrupted", "cancelled"]),
    recipe_id: z.string().min(1).max(120).nullable(),
    recipe_filename: z.string().max(240).nullable(),
    recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/).nullable(),
    approval_id: z.string().nullable(),
    authority_link: z.enum(["verified", "blocked", "unavailable"]),
    authority_reason: z.string().max(300),
    result_link: z.enum(["verified", "blocked", "unavailable"]),
    result_reason: z.string().max(300),
    recorded_outputs: z.array(z.object({ artifact_id: z.string().max(101), path: z.string().max(2000), sha256: z.string().regex(/^[a-f0-9]{64}$/), producer_step_id: z.string().nullable() })).max(20),
    outputs_truncated: z.boolean(),
    partial_outputs: partialTableOutputsSchema,
    recovery_guidance: z.string().max(1000).nullable().optional(),
    started_at: z.string().datetime({ offset: true }),
    finished_at: z.string().datetime({ offset: true }).nullable(),
    failed_step_id: z.string().max(120).nullable(),
    interruption_detected: z.boolean(),
    step_count: z.number().int().positive().max(100),
  })).max(200),
  attempt_count: z.number().int().nonnegative().max(200),
  inventory_truncated: z.boolean(),
  execution_performed: z.literal(false),
});

export type ExecutionInventory = z.infer<typeof executionInventorySchema>;

export const plannerResultSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("planned_not_saved"),
  agent_id: z.literal("planner"),
  model: z.string().min(1).max(200),
  original_request: z.string().min(1).max(8000),
  allowed_skill_ids: z.array(z.string().regex(/^[a-z][a-z0-9_]*$/)).min(1).max(64),
  context_references: z.array(z.string().min(1).max(500)).max(100),
  plan: z.object({
    schema_version: z.literal("1.0"),
    status: z.literal("planned"),
    summary: z.string().min(1).max(2000),
    steps: z.array(z.object({
      step_id: z.string().regex(/^step_[1-9][0-9]*$/),
      skill: z.string().regex(/^[a-z][a-z0-9_]*$/),
      purpose: z.string().min(1).max(1000),
      arguments: z.record(z.string(), z.unknown()),
      requires_approval: z.boolean(),
      expected_artifacts: z.array(z.string().max(1000)).max(100),
      validation_required: z.boolean(),
      depends_on: z.array(z.string().regex(/^step_[1-9][0-9]*$/)).max(20).nullable().optional(),
    })).min(1).max(20),
    assumptions: z.array(z.string().max(2000)).max(100),
    risks: z.array(z.string().max(2000)).max(100),
    execution_performed: z.literal(false),
    validation_performed: z.literal(false),
  }),
  plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  warnings: z.array(z.string().max(2000)).max(100),
  plan_saved: z.literal(false),
  approval_performed: z.literal(false),
  execution_performed: z.literal(false),
});

export type InterfacePlannerResult = z.infer<typeof plannerResultSchema>;



const savedPlannerResultSchema = z.object({
  task_reference: taskReferenceSchema.optional(),
  schema_version: z.literal("1.0"),
  status: z.enum(["stored", "already_stored"]),
  plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  plan_filename: z.string().regex(/^planner-plan\.[a-f0-9]{64}\.json$/),
  plan_saved: z.literal(true),
  plan_modified: z.boolean(),
  approval_performed: z.literal(false),
  execution_performed: z.literal(false),
});

export type SavedPlannerResult = z.infer<typeof savedPlannerResultSchema>;

const preparedPlanApprovalSchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.enum(["prepared_not_recorded", "approval_not_required"]),
  plan_filename: z.string().regex(/^planner-plan\.[a-f0-9]{64}\.json$/),
  plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_request_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approval_required_step_ids: z.array(z.string().regex(/^step_[1-9][0-9]*$/)).max(20),
  steps: z.array(z.object({
    step_id: z.string().regex(/^step_[1-9][0-9]*$/),
    skill: z.string().regex(/^[a-z][a-z0-9_]*$/),
    purpose: z.string().min(1).max(1000),
    arguments: z.record(z.string(), z.unknown()),
    requires_approval: z.boolean(),
    validation_required: z.boolean(),
  })).min(1).max(20),
  approval_recorded: z.literal(false),
  execution_performed: z.literal(false),
});

export type PreparedPlanApproval = z.infer<typeof preparedPlanApprovalSchema>;

const recordedPlanApprovalSchema = z.object({
  task_reference: taskReferenceSchema.optional(),
  schema_version: z.literal("1.0"),
  status: z.literal("recorded"),
  decision: z.enum(["approved", "denied"]),
  approval_id: z.string().regex(/^approval-[0-9]{8}t[0-9]{6}z-[a-f0-9]{8}$/),
  approval_filename: z.string().regex(/^approval-[0-9]{8}t[0-9]{6}z-[a-f0-9]{8}\.json$/),
  plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  approved_step_ids: z.array(z.string().regex(/^step_[1-9][0-9]*$/)).max(20),
  expires_at: z.string().datetime({ offset: true }).nullable(),
  secrets_redacted: z.literal(true),
  approval_recorded: z.literal(true),
  execution_performed: z.literal(false),
});

export type RecordedPlanApproval = z.infer<typeof recordedPlanApprovalSchema>;

const verifiedPlanApprovalSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("verified"),
  approved: z.boolean(), decision: z.enum(["approved", "denied"]),
  approval_id: z.string(), plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  verified_step_ids: z.array(z.string().regex(/^step_[1-9][0-9]*$/)).max(20),
  reason: z.string(), independent_verification_performed: z.literal(true),
  plan_modified: z.literal(false), approval_modified: z.literal(false),
  execution_performed: z.literal(false),
});
export type VerifiedPlanApproval = z.infer<typeof verifiedPlanApprovalSchema>;

const planExecutionPreviewSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("previewed_not_executed"),
  execution_preview_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  envelope: z.object({ schema_version: z.literal("1.0"), plan_sha256: z.string(), approval_id: z.string(), approved_step_ids: z.array(z.string()), selected_skills: z.array(z.string()), tool_name: z.literal("run_vector_postgis_workflow"), tool_arguments: z.record(z.string(), z.unknown()), execution_performed: z.literal(false) }),
  execution_available: z.literal(false), execution_performed: z.literal(false),
});
export type PlanExecutionPreview = z.infer<typeof planExecutionPreviewSchema>;
const compiledPlanRecipeSchema = z.object({ schema_version: z.literal("1.0"), status: z.literal("compiled_not_saved"), source_plan_sha256: z.string(), recipe_sha256: z.string(), recipe: z.object({ recipe_id: z.string(), summary: z.string(), steps: z.array(z.object({ step_id: z.string(), skill_id: z.string(), depends_on: z.array(z.string()), arguments: z.record(z.string(), z.unknown()), output_ids: z.array(z.string()) }).passthrough()) }).passthrough(), approval_required_step_ids: z.array(z.string()), validation_required_step_ids: z.array(z.string()), recipe_saved: z.literal(false), recipe_approval_performed: z.literal(false), execution_performed: z.literal(false) });
export type CompiledPlanRecipe = z.infer<typeof compiledPlanRecipeSchema>;

const plannerSkillCatalogSchema = z.object({
  schema_version: z.literal("1.0"),
  skills: z.array(z.object({
    id: z.string().regex(/^[a-z][a-z0-9_]*$/),
    kind: z.string().nullable(),
    access: z.string().nullable(),
    approval_required: z.boolean(),
    validation_required: z.boolean(),
    name: z.string().max(100).optional(), workflow_supported:z.boolean().optional(),
    default_arguments:z.record(z.unknown()).optional(), package_sha256:z.string().nullable().optional(),
    parameters_schema:z.record(z.unknown()).optional(), outputs:z.array(z.object({contract:z.string(),parameter:z.string().nullable()})).optional(),
  })).min(1).max(200),
  skill_count: z.number().int().positive().max(200),
  catalog_validated: z.literal(true),
  execution_performed: z.literal(false),
});

export type PlannerSkillCatalog = z.infer<typeof plannerSkillCatalogSchema>;

const dataResourceInventorySchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("inspected"),
  inputs: z.array(z.object({ path: z.string().regex(/^data\/input\/.+/), name: z.string().min(1), extension: z.string(), size_bytes: z.number().int().nonnegative() })).max(500),
  output_directories: z.array(z.string().regex(/^data\/output(?:\/.+)?$/)).min(1).max(500),
  input_count: z.number().int().nonnegative().max(500), inventory_performed: z.literal(true),
  files_modified: z.literal(false), execution_performed: z.literal(false),
});
export type DataResourceInventory = z.infer<typeof dataResourceInventorySchema>;

const plannerFailureSchema = z.object({
  error: z.string().max(300),
  code: z.enum(["planner_invalid_json", "planner_invalid_schema", "planner_policy_rejected", "planner_generation_failed"]),
  finding: z.string().max(1000), retryable: z.literal(true), retry_guidance: z.string().max(1000),
  plan_returned: z.literal(false), plan_saved: z.literal(false), approval_performed: z.literal(false), execution_performed: z.literal(false),
});
export class PlannerRequestError extends Error {
  constructor(public readonly detail: z.infer<typeof plannerFailureSchema>) {
    super(detail.error);
    this.name = "PlannerRequestError";
  }
}

const savedPlanInventorySchema = z.object({
  ...inventoryProblemsShape,
  schema_version: z.literal("1.0"), status: z.literal("inspected"),
  plans: z.array(z.object({
    plan_filename: z.string(), plan_sha256: z.string().regex(/^[a-f0-9]{64}$/), saved_at: z.string(),
    planner_result: z.object({ agent_id: z.literal("planner"), model: z.string(), original_request: z.string(), context_references: z.array(z.string()), plan: plannerResultSchema.shape.plan, warnings: z.array(z.string()) }),
    approvals: z.array(z.object({ approval_id: z.string(), approval_filename: z.string(), decision: z.enum(["approved", "denied"]), step_ids: z.array(z.string()), created_at: z.string(), expires_at: z.string().nullable(), authority_link: z.enum(["verified", "blocked"]), authority_reason: z.string() })).max(500),
  })).max(200), plan_count: z.number().int().nonnegative(), files_modified: z.literal(false), execution_performed: z.literal(false),
});
export type SavedPlanInventory = z.infer<typeof savedPlanInventorySchema>;

const criticEvidenceInventorySchema = z.object({
  schema_version: z.literal("1.0"),
  status: z.literal("inspected"),
  items: z.array(z.object({
    trace_name: z.string().min(1).max(255),
    report_name: z.string().min(1).max(255).nullable(),
    available: z.boolean(),
    finding: z.string().max(500).nullable(),
    critic_record_link: z.enum(["verified", "unavailable"]).optional(),
    critic_record_files: z.array(z.string().max(500)).max(200).optional(),
    release_link: z.enum(["verified", "unavailable"]).optional(),
    release_manifests: z.array(z.string().max(500)).max(25).optional(),
    evidence: z.object({
      task_id: z.string().min(1).max(128),
      original_request: z.string().max(8000),
      deterministic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]),
      trace_final_status: z.enum(["validated_success", "validation_failed", "execution_failed"]),
      validation_passed: z.boolean().nullable(),
      selected_skills: z.array(z.string().max(120)).max(100),
      approval: z.object({ complete: z.boolean() }).passthrough(),
      warnings: z.array(z.string().max(2000)).max(100),
      human_corrections: z.array(z.string().max(2000)).max(100),
      evidence_gaps: z.array(z.string().max(2000)).max(100),
      evidence_references: z.array(z.object({
        path: z.string().max(2000),
        sha256: z.string().regex(/^[a-f0-9]{64}$/),
      })).min(2).max(10),
    }).passthrough().nullable(),
  })).max(200),
  item_count: z.number().int().nonnegative().max(200),
  recipe_candidates: z.array(z.object({
    evidence_name: z.string().min(1).max(255),
    adaptable: z.boolean(),
    finding: z.string().max(500).nullable(),
    trace: z.object({
      task_id: z.string().min(1).max(81),
      original_request: z.string().max(8000),
      recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
      approval_id: z.string().min(1).max(200),
      selected_skills: z.array(z.string().max(120)).max(100),
      final_status: z.enum(["validated_success", "validation_failed", "execution_failed"]),
      timestamps: z.object({ started_at: z.string(), finished_at: z.string() }),
    }).passthrough().nullable(),
    trace_sha256: z.string().regex(/^[a-f0-9]{64}$/).nullable(),
    critic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]).nullable(),
    critic_gaps: z.array(z.string().max(2000)).max(100),
    execution_preview_sha256: z.string().regex(/^[a-f0-9]{64}$/).nullable(),
    stored: z.boolean(),
    files_modified: z.literal(false),
  })).max(200),
  recipe_candidate_count: z.number().int().nonnegative().max(200),
  inventory_truncated: z.boolean(),
  critic_model_called: z.literal(false),
  critic_result_recorded: z.literal(false),
  release_created: z.literal(false),
  execution_performed: z.literal(false),
});
export type CriticEvidenceInventory = z.infer<typeof criticEvidenceInventorySchema>;

const storedRecipeTraceSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("stored"),
  task_id: z.string().min(1).max(81),
  trace_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  report_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  trace_path: z.string().min(1).max(2000), report_path: z.string().min(1).max(2000),
  critic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]),
  critic_gaps: z.array(z.string().max(2000)).max(100),
  trace_stored: z.literal(true), report_stored: z.literal(true),
  critic_model_called: z.literal(false), critic_result_recorded: z.literal(false),
  release_created: z.literal(false), execution_performed: z.literal(false),
});
export type StoredRecipeTrace = z.infer<typeof storedRecipeTraceSchema>;

const criticAssessmentResultSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("assessed_not_recorded"),
  critic_result_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  result: z.object({
    agent_id: z.literal("critic"), model: z.string().min(1).max(200), task_id: z.string().min(1).max(128),
    deterministic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]),
    evidence_gaps: z.array(z.string().max(2000)).max(100), workflow_warnings: z.array(z.string().max(2000)).max(100),
    assessment: z.object({
      deterministic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]),
      conclusion: z.enum(["supported", "not_supported", "incomplete"]), success_claimed: z.boolean(),
      summary: z.string().min(1).max(3000),
      validation_basis: z.array(z.string().max(2000)).max(20), additional_risks: z.array(z.string().max(2000)).max(20),
      recommendations: z.array(z.string().max(2000)).max(20), edits_performed: z.literal(false), database_actions_performed: z.literal(false),
    }).passthrough(),
  }).passthrough(),
  critic_model_called: z.literal(true), critic_result_recorded: z.literal(false),
  release_created: z.literal(false), execution_performed: z.literal(false),
});
export type CriticAssessmentResult = z.infer<typeof criticAssessmentResultSchema>;

const recordedCriticResultSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("recorded"),
  task_id: z.string().min(1).max(128),
  deterministic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]),
  critic_result_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  critic_record_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  record_directory: z.string().min(1).max(2000), record_file: z.string().min(1).max(2000),
  critic_model_called: z.literal(false), critic_result_recorded: z.literal(true),
  release_created: z.literal(false), execution_performed: z.literal(false),
});
export type RecordedCriticResult = z.infer<typeof recordedCriticResultSchema>;

const recipeReleaseAssessmentSchema = z.object({
  schema_version: z.literal("1.0"), status: z.enum(["ready_not_released", "not_ready"]),
  candidate_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  candidate: z.object({
    release_id: z.string().min(1).max(128), subject_type: z.literal("recipe"), subject_id: z.string().min(1).max(128),
    deterministic_status: z.enum(["validated_success", "validation_failed", "execution_failed", "incomplete_evidence"]),
    lifecycle_state: z.enum(["candidate", "validated", "rejected"]),
    components: z.array(z.object({ component_id: z.string(), kind: z.string(), path: z.string(), sha256: z.string().regex(/^[a-f0-9]{64}$/), size_bytes: z.number().int().positive() }).passthrough()).min(1).max(100),
    approval_complete: z.boolean(), validation_complete: z.boolean(), critic_complete: z.boolean(), evidence_complete: z.boolean(), ready_for_release: z.boolean(),
    violations: z.array(z.string().max(2000)).max(50), assessed_at: z.string().datetime({ offset: true }),
  }).passthrough(),
  history_file: z.string().min(1).max(2000), operational_history_prepared: z.literal(true),
  release_created: z.literal(false), execution_performed: z.literal(false),
});
export type RecipeReleaseAssessment = z.infer<typeof recipeReleaseAssessmentSchema>;

const recipeReleaseResultSchema = z.object({
  schema_version: z.literal("1.0"), status: z.literal("released"), release_id: z.string(), subject_type: z.literal("recipe"), subject_id: z.string(),
  candidate_sha256: z.string().regex(/^[a-f0-9]{64}$/), release_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  release_directory: z.string(), release_manifest: z.string(), component_count: z.number().int().positive(),
  release_created: z.literal(true), execution_performed: z.literal(false),
}).passthrough();
export type RecipeReleaseResult = z.infer<typeof recipeReleaseResultSchema>;

export async function boundedJson(response: Response): Promise<unknown> {
  const declaredLength = Number(response.headers.get("content-length") ?? "0");
  if (declaredLength > MAX_INTERFACE_RESPONSE_BYTES) throw new Error("interface response is too large");
  const text = await response.text();
  if (new TextEncoder().encode(text).byteLength > MAX_INTERFACE_RESPONSE_BYTES) throw new Error("interface response is too large");
  try {
    return JSON.parse(text);
  } catch (error) {
    if (!(error instanceof SyntaxError)) throw error;
    const problem = text.trim() ? "invalid JSON" : "an empty response";
    throw new Error(`ActionCharter API returned ${problem} (HTTP ${response.status}). Check the API and frontend launcher logs.`);
  }
}

export async function loadApiRecipeTemplates(): Promise<RecipeTemplate[]> {
  const response = await fetch("/api/v1/recipe-templates", { cache: "no-store", credentials: "same-origin" });
  if (!response.ok) throw new Error("interface template service is unavailable");
  return recipeTemplateCatalogSchema.parse(await boundedJson(response)).templates;
}

export async function loadDataResources(): Promise<DataResourceInventory> {
  const response = await fetch("/api/v1/data-resources", { cache: "no-store", credentials: "same-origin" });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("data resource inventory is unavailable");
  return dataResourceInventorySchema.parse(payload);
}

export async function loadCriticEvidence(): Promise<CriticEvidenceInventory> {
  const response = await fetch("/api/v1/critic-evidence", { cache: "no-store", credentials: "same-origin" });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("Critic evidence inventory is unavailable");
  return criticEvidenceInventorySchema.parse(payload);
}

export async function saveAdaptedRecipeTrace(evidenceName: string, confirmedTraceSha256: string): Promise<StoredRecipeTrace> {
  const response = await fetch("/api/v1/critic-evidence/save-adapted-trace", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action: "save_adapted_recipe_trace", evidence_name: evidenceName, confirmed_trace_sha256: confirmedTraceSha256 }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(500) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "adapted trace could not be stored");
  }
  return storedRecipeTraceSchema.parse(payload);
}

export async function runCriticAssessment(input: { traceName: string; reportName: string; traceSha256: string; reportSha256: string }): Promise<CriticAssessmentResult> {
  const response = await fetch("/api/v1/critic-evidence/run", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action: "run_critic", trace_name: input.traceName, report_name: input.reportName, confirmed_trace_sha256: input.traceSha256, confirmed_report_sha256: input.reportSha256 }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(500), finding: z.string().max(500).optional() }).safeParse(payload);
    throw new Error(message.success ? [message.data.error, message.data.finding].filter(Boolean).join(": ") : "Critic assessment failed");
  }
  return criticAssessmentResultSchema.parse(payload);
}

export async function recordCriticAssessment(input: { traceName: string; reportName: string; traceSha256: string; reportSha256: string; assessment: CriticAssessmentResult }): Promise<RecordedCriticResult> {
  const response = await fetch("/api/v1/critic-evidence/record-result", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "record_critic_result", trace_name: input.traceName, report_name: input.reportName,
      confirmed_trace_sha256: input.traceSha256, confirmed_report_sha256: input.reportSha256,
      confirmed_critic_result_sha256: input.assessment.critic_result_sha256, result: input.assessment.result,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(500) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "Critic result could not be recorded");
  }
  return recordedCriticResultSchema.parse(payload);
}

export async function prepareRecipeRelease(input: { releaseId: string; traceName: string; reportName: string; criticRecordFile: string; criticRecordSha256: string }): Promise<RecipeReleaseAssessment> {
  const response = await fetch("/api/v1/releases/prepare-recipe", { method: "POST", cache: "no-store", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: "prepare_recipe_release", release_id: input.releaseId, trace_name: input.traceName, report_name: input.reportName, critic_record_file: input.criticRecordFile, confirmed_critic_record_sha256: input.criticRecordSha256 }) });
  const payload = await boundedJson(response);
  if (!response.ok) { const message = z.object({ error: z.string().max(1000) }).safeParse(payload); throw new Error(message.success ? message.data.error : "release readiness assessment failed"); }
  return recipeReleaseAssessmentSchema.parse(payload);
}

export async function createRecipeRelease(input: { releaseId: string; traceName: string; reportName: string; criticRecordFile: string; criticRecordSha256: string; candidateSha256: string; assessedAt: string }): Promise<RecipeReleaseResult> {
  const response = await fetch("/api/v1/releases/create-recipe", { method: "POST", cache: "no-store", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: "create_recipe_release", release_id: input.releaseId, trace_name: input.traceName, report_name: input.reportName, critic_record_file: input.criticRecordFile, confirmed_critic_record_sha256: input.criticRecordSha256, confirmed_candidate_sha256: input.candidateSha256, confirmed_assessed_at: input.assessedAt, confirmation: "create_exact_release" }) });
  const payload = await boundedJson(response);
  if (!response.ok) { const message = z.object({ error: z.string().max(1000) }).safeParse(payload); throw new Error(message.success ? message.data.error : "immutable release creation failed"); }
  return recipeReleaseResultSchema.parse(payload);
}

export async function compileRecipeProposal(proposal: BrowserRecipeProposal): Promise<InterfaceCompilation> {
  const validated = browserRecipeProposalSchema.parse(proposal);
  const response = await fetch("/api/v1/recipe-proposals/compile", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(validated),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "proposal compilation failed");
  }
  return compilationSchema.parse(payload);
}

export async function saveReviewedRecipe(
  proposal: BrowserRecipeProposal,
  confirmedRecipeSha256: string,
): Promise<SavedInterfaceRecipe> {
  const validated = browserRecipeProposalSchema.parse(proposal);
  const response = await fetch("/api/v1/recipe-proposals/save-reviewed", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "save_reviewed_recipe",
      proposal: validated,
      confirmed_recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/).parse(confirmedRecipeSha256),
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "reviewed recipe save failed");
  }
  return savedRecipeSchema.parse(payload);
}

export async function saveCompiledPlannerRecipe(
  compiled: CompiledPlanRecipe,
  stored: SavedPlannerResult,
  prepared: PreparedPlanApproval,
  recorded: RecordedPlanApproval,
  taskId: string | null = null,
): Promise<SavedInterfaceRecipe> {
  const response = await fetch("/api/v1/plans/save-reviewed-recipe", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "save_reviewed_plan_recipe",
      task_id: taskId,
      plan_filename: stored.plan_filename,
      confirmed_plan_sha256: stored.plan_sha256,
      confirmed_approval_request_sha256: prepared.approval_request_sha256,
      approval_filename: recorded.approval_filename,
      confirmed_recipe_sha256: compiled.recipe_sha256,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "reviewed Planner recipe save failed");
  }
  return savedRecipeSchema.parse(payload);
}

export async function loadSavedRecipes(): Promise<SavedRecipeInventory> {
  const response = await fetch("/api/v1/recipes", {
    cache: "no-store",
    credentials: "same-origin",
  });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("saved recipe inventory is unavailable");
  return savedRecipeInventorySchema.parse(payload);
}

export async function prepareRecipeApproval(
  recipeFilename: string,
  confirmedRecipeSha256: string,
): Promise<PreparedApprovalRequest> {
  const response = await fetch("/api/v1/recipes/prepare-approval", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "prepare_recipe_approval",
      recipe_filename: recipeFilename,
      confirmed_recipe_sha256: confirmedRecipeSha256,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "approval request preparation failed");
  }
  return approvalRequestSchema.parse(payload);
}

export async function recordRecipeApproval(input: {
  request: PreparedApprovalRequest;
  decision: "approved" | "denied";
  approver: string;
  reason: string;
  validForMinutes: number | null;
}): Promise<RecordedRecipeApproval> {
  const response = await fetch("/api/v1/recipes/record-approval", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "record_recipe_approval",
      recipe_filename: input.request.recipe_filename,
      confirmed_recipe_sha256: input.request.recipe_sha256,
      confirmed_approval_request_sha256: input.request.approval_request_sha256,
      decision: input.decision,
      approver: input.approver,
      reason: input.reason,
      valid_for_minutes: input.validForMinutes,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "approval decision could not be recorded");
  }
  return recordedApprovalSchema.parse(payload);
}

export async function verifyRecordedRecipeApproval(
  request: PreparedApprovalRequest,
  recorded: RecordedRecipeApproval,
): Promise<VerifiedRecipeApproval> {
  const response = await fetch("/api/v1/recipes/verify-approval", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "verify_recipe_approval",
      recipe_filename: request.recipe_filename,
      confirmed_recipe_sha256: request.recipe_sha256,
      confirmed_approval_request_sha256: request.approval_request_sha256,
      approval_filename: recorded.approval_filename,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "approval verification failed");
  }
  return verifiedApprovalSchema.parse(payload);
}

export async function previewSnakemakeExport(request: PreparedApprovalRequest, recorded: RecordedRecipeApproval): Promise<SnakemakeExportPlan> {
  const response = await fetch("/api/v1/snakemake/preview-export", { method: "POST", cache: "no-store", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: "preview_snakemake_export", recipe_filename: request.recipe_filename, confirmed_recipe_sha256: request.recipe_sha256, confirmed_approval_request_sha256: request.approval_request_sha256, approval_filename: recorded.approval_filename }) });
  const payload = await boundedJson(response);
  if (!response.ok) { const message = z.object({ error: z.string().max(500) }).safeParse(payload); throw new Error(message.success ? message.data.error : "Snakemake export preview failed"); }
  return snakemakeExportPlanSchema.parse(payload);
}

export async function exportSnakemakeRecipe(request: PreparedApprovalRequest, recorded: RecordedRecipeApproval, preview: SnakemakeExportPlan): Promise<SnakemakeExportResult> {
  const response = await fetch("/api/v1/snakemake/export", { method: "POST", cache: "no-store", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: "export_snakemake", recipe_filename: request.recipe_filename, confirmed_recipe_sha256: request.recipe_sha256, confirmed_approval_request_sha256: request.approval_request_sha256, approval_filename: recorded.approval_filename, confirmed_export_plan_sha256: preview.export_plan_sha256, confirmation: "export_exact_approved_recipe" }) });
  const payload = await boundedJson(response);
  if (!response.ok) { const message = z.object({ error: z.string().max(500) }).safeParse(payload); throw new Error(message.success ? message.data.error : "Snakemake export failed"); }
  return snakemakeExportResultSchema.parse(payload);
}

export async function prepareExecutionPreview(
  request: PreparedApprovalRequest,
  recorded: RecordedRecipeApproval,
): Promise<ExecutionPreview> {
  const response = await fetch("/api/v1/recipes/preview-execution", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "prepare_execution_preview",
      recipe_filename: request.recipe_filename,
      confirmed_recipe_sha256: request.recipe_sha256,
      confirmed_approval_request_sha256: request.approval_request_sha256,
      approval_filename: recorded.approval_filename,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "execution preview failed");
  }
  return executionPreviewSchema.parse(payload);
}

export async function executeExactPreview(
  request: PreparedApprovalRequest,
  recorded: RecordedRecipeApproval,
  preview: ExecutionPreview,
  taskId: string | null = null,
): Promise<RecipeExecutionResult> {
  const response = await fetch("/api/v1/recipes/execute", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "execute_exact_preview",
      task_id: taskId,
      recipe_filename: request.recipe_filename,
      confirmed_recipe_sha256: request.recipe_sha256,
      confirmed_approval_request_sha256: request.approval_request_sha256,
      approval_filename: recorded.approval_filename,
      confirmed_execution_preview_sha256: preview.execution_preview_sha256,
      confirmation: "execute_exact_preview",
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "approved execution failed");
  }
  return recipeExecutionSchema.parse(payload);
}

export async function loadExecutionProgress(executionPreviewSha256: string): Promise<ExecutionProgress | null> {
  const digest = z.string().regex(/^[a-f0-9]{64}$/).parse(executionPreviewSha256);
  const response = await fetch(`/api/v1/executions/${digest}`, {
    cache: "no-store",
    credentials: "same-origin",
  });
  if (response.status === 404) return null;
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("execution progress is unavailable");
  return executionProgressSchema.parse(payload);
}

export async function loadExecutionInventory(): Promise<ExecutionInventory> {
  const response = await fetch("/api/v1/executions", {
    cache: "no-store",
    credentials: "same-origin",
  });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("execution inventory is unavailable");
  return executionInventorySchema.parse(payload);
}

export async function loadPlannerSkills(): Promise<PlannerSkillCatalog> {
  const response = await fetch("/api/v1/planner-skills", {
    cache: "no-store",
    credentials: "same-origin",
  });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("planner skill catalog is unavailable");
  const catalog=plannerSkillCatalogSchema.parse(payload);
  registerSkillNames(catalog.skills);
  return catalog;
}

export async function loadSavedPlans(): Promise<SavedPlanInventory> {
  const response = await fetch("/api/v1/plans", { cache: "no-store", credentials: "same-origin" });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("saved plan inventory is unavailable");
  return savedPlanInventorySchema.parse(payload);
}

export async function createPlannerPlan(request: string, allowedSkillIds: string[], inputPaths: string[] = []): Promise<InterfacePlannerResult> {
  const boundedRequest = z.string().trim().min(1).max(8000).parse(request);
  const boundedSkills = z.array(z.string().regex(/^[a-z][a-z0-9_]*$/)).min(1).max(20).parse(allowedSkillIds);
  const boundedInputs = z.array(z.string().trim().min(1).max(960)).max(20).parse(inputPaths);
  const response = await fetch("/api/v1/plans/create", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action: "plan_task", request: boundedRequest, allowed_skill_ids: boundedSkills, input_paths: boundedInputs }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const failure = plannerFailureSchema.safeParse(payload);
    if (failure.success) throw new PlannerRequestError(failure.data);
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "planner could not produce a validated plan");
  }
  return plannerResultSchema.parse(payload);
}

export async function saveReviewedPlannerPlan(result: InterfacePlannerResult, taskId: string | null = null): Promise<SavedPlannerResult> {
  const response = await fetch("/api/v1/plans/save-reviewed", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "save_reviewed_plan",
      task_id: taskId,
      confirmed_plan_sha256: result.plan_sha256,
      allowed_skill_ids: result.allowed_skill_ids,
      planner_result: {
        agent_id: result.agent_id,
        model: result.model,
        original_request: result.original_request,
        context_references: result.context_references,
        plan: result.plan,
        warnings: result.warnings,
      },
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "reviewed plan could not be stored");
  }
  return savedPlannerResultSchema.parse(payload);
}

export async function saveGeneratedPlannerPlan(result: InterfacePlannerResult, taskId: string | null = null): Promise<SavedPlannerResult> {
  const response = await fetch("/api/v1/plans/save-generated", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "save_generated_plan",
      task_id: taskId,
      confirmed_plan_sha256: result.plan_sha256,
      allowed_skill_ids: result.allowed_skill_ids,
      planner_result: {
        agent_id: result.agent_id,
        model: result.model,
        original_request: result.original_request,
        context_references: result.context_references,
        plan: result.plan,
        warnings: result.warnings,
      },
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "reviewed plan could not be stored");
  }
  return savedPlannerResultSchema.parse(payload);
}

export async function preparePlannerApproval(stored: SavedPlannerResult): Promise<PreparedPlanApproval> {
  const response = await fetch("/api/v1/plans/prepare-approval", {
    method: "POST",
    cache: "no-store",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "prepare_plan_approval",
      plan_filename: stored.plan_filename,
      confirmed_plan_sha256: stored.plan_sha256,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "plan approval request could not be prepared");
  }
  return preparedPlanApprovalSchema.parse(payload);
}

export async function recordPlannerApproval(input: {
  taskId?: string | null;
  stored: SavedPlannerResult;
  prepared: PreparedPlanApproval;
  decision: "approved" | "denied";
  approver: string;
  reason: string;
  validForMinutes: number | null;
}): Promise<RecordedPlanApproval> {
  const response = await fetch("/api/v1/plans/record-approval", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      action: "record_plan_approval",
      task_id: input.taskId ?? null,
      plan_filename: input.stored.plan_filename,
      confirmed_plan_sha256: input.stored.plan_sha256,
      confirmed_approval_request_sha256: input.prepared.approval_request_sha256,
      decision: input.decision,
      approver: input.approver,
      reason: input.reason,
      valid_for_minutes: input.validForMinutes,
    }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const message = z.object({ error: z.string().max(300) }).safeParse(payload);
    throw new Error(message.success ? message.data.error : "plan approval could not be recorded");
  }
  return recordedPlanApprovalSchema.parse(payload);
}

export async function verifyPlannerApproval(stored: SavedPlannerResult, prepared: PreparedPlanApproval, recorded: RecordedPlanApproval): Promise<VerifiedPlanApproval> {
  const response = await fetch("/api/v1/plans/verify-approval", {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action: "verify_plan_approval", plan_filename: stored.plan_filename, confirmed_plan_sha256: stored.plan_sha256, confirmed_approval_request_sha256: prepared.approval_request_sha256, approval_filename: recorded.approval_filename }),
  });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("plan approval verification failed");
  return verifiedPlanApprovalSchema.parse(payload);
}

export async function previewPlannerExecution(stored: SavedPlannerResult, prepared: PreparedPlanApproval, recorded: RecordedPlanApproval): Promise<PlanExecutionPreview> {
  const response = await fetch("/api/v1/plans/preview-execution", { method: "POST", cache: "no-store", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: "preview_plan_execution", plan_filename: stored.plan_filename, confirmed_plan_sha256: stored.plan_sha256, confirmed_approval_request_sha256: prepared.approval_request_sha256, approval_filename: recorded.approval_filename }) });
  const payload = await boundedJson(response);
  if (!response.ok) { const message = z.object({ error: z.string().max(500) }).safeParse(payload); throw new Error(message.success ? message.data.error : "execution preview failed"); }
  return planExecutionPreviewSchema.parse(payload);
}
export async function compilePlannerRecipe(stored: SavedPlannerResult, prepared: PreparedPlanApproval, recorded: RecordedPlanApproval): Promise<CompiledPlanRecipe> {
  const response = await fetch("/api/v1/plans/compile-recipe", { method: "POST", cache: "no-store", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: "compile_plan_recipe", plan_filename: stored.plan_filename, confirmed_plan_sha256: stored.plan_sha256, confirmed_approval_request_sha256: prepared.approval_request_sha256, approval_filename: recorded.approval_filename }) });
  const payload = await boundedJson(response); if (!response.ok) { const message = z.object({ error: z.string().max(500) }).safeParse(payload); throw new Error(message.success ? message.data.error : "Planner recipe compilation failed"); } return compiledPlanRecipeSchema.parse(payload);
}

const workflowReviewSchema = z.object({
  workflow_kind: z.literal("snakemake_export").optional(),
  conversation_id:z.string().optional(),agent_mode:z.enum(["single","three"]).optional(),
  export_path: z.string().optional(),
  source_attempt_sha256: z.string().optional(),
  schema_version: z.literal("1.0"), plan_filename: z.string(), plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  recipe_filename: z.string(), recipe_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  review_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  steps: z.array(z.object({ step_id: z.string(), skill: z.string(), purpose: z.string(), depends_on: z.array(z.string()).max(20).optional(), arguments: z.record(z.string(), z.unknown()), requires_approval: z.boolean(), validation_required: z.boolean(), database_effects:z.record(z.unknown()).optional(), adapter_configuration:z.record(z.unknown()).optional(), execution_mode: z.enum(["execute", "reuse_completed"]).optional() })).max(20),
  approval_required_step_ids: z.array(z.string()).max(20), write_step_ids: z.array(z.string()).max(20),
  execution_available: z.boolean(), execution_performed: z.literal(false),
});
export type WorkflowReview = z.infer<typeof workflowReviewSchema>;
const inspectionRunSchema = z.object({
  workflow_kind: z.literal("snakemake_export").optional(),
  schema_version: z.literal("1.0"), run_id: z.string().regex(/^[a-f0-9]{32}$/), plan_filename: z.string(), plan_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  started_at: z.string(), finished_at: z.string().nullable(), status: z.enum(["running", "completed", "failed", "cancelled", "interrupted"]),
  step_results: z.array(z.object({ step_id: z.string(), skill_id: z.string(), status: z.string(), validation_performed: z.boolean(), outcome: z.unknown(), validation_outcome: z.unknown() })).max(20),
  approval_recorded: z.boolean(), execution_performed: z.boolean(), finding: z.string().optional(),
});
export type InspectionRun = z.infer<typeof inspectionRunSchema>;
export async function workflowPost(path: string, body: unknown) {
  const response = await fetch(path, { method: "POST", credentials: "same-origin", cache: "no-store", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const payload = await boundedJson(response);
  if (!response.ok) {
    const error = z.object({ error: z.string().max(2000), failure_code: z.string().max(100).optional(), failed_step_id: z.string().max(100).nullable().optional(), recovery_guidance: z.string().max(2000).optional() }).safeParse(payload);
    throw new Error(error.success ? [error.data.failed_step_id ? `${error.data.failed_step_id}: ${error.data.error}` : error.data.error, error.data.recovery_guidance].filter(Boolean).join("\n\n") : "Workflow request blocked");
  }
  return payload;
}
export async function validatePlanEdit(result: InterfacePlannerResult) {
  const { agent_id, model, original_request, context_references, plan, warnings } = result;
  return plannerResultSchema.parse(await workflowPost("/api/v1/plans/validate-edit", { action: "validate_plan_edit", planner_result: { agent_id, model, original_request, context_references, plan, warnings } }));
}
export async function prepareCurrentWorkflow(stored: SavedPlannerResult) {
  return workflowReviewSchema.parse(await workflowPost("/api/v1/workflow/prepare", { action: "prepare_workflow", conversation_id:localStorage.getItem("actioncharter:planner-conversation:v1"), plan_filename: stored.plan_filename, confirmed_plan_sha256: stored.plan_sha256 }));
}
const workflowAuthorizationSchema = z.object({
  schema_version: z.literal("1.0"), review_sha256: z.string().regex(/^[a-f0-9]{64}$/),
  plan_approval_filename: z.string().nullable(), recipe_approval_filename: z.string().nullable(),
  approval_recorded: z.literal(true), execution_performed: z.literal(false),
});
export type WorkflowAuthorization = z.infer<typeof workflowAuthorizationSchema>;
export async function authorizeCurrentWorkflow(review: WorkflowReview, approver: string, reason: string) {
  return workflowAuthorizationSchema.parse(await workflowPost("/api/v1/workflow/authorize", { action: "authorize_workflow", conversation_id:review.conversation_id, plan_filename: review.plan_filename, confirmed_plan_sha256: review.plan_sha256, confirmed_review_sha256: review.review_sha256, approve_required_steps: true, approver, reason }));
}
export async function executeCurrentWorkflow(review: WorkflowReview, authorization: WorkflowAuthorization | null): Promise<InspectionRun | RecipeExecutionResult> {
  const payload = await workflowPost("/api/v1/workflow/execute", { action: "execute_workflow", conversation_id:review.conversation_id, plan_filename: review.plan_filename, confirmed_plan_sha256: review.plan_sha256, confirmed_review_sha256: review.review_sha256, confirm_execution: true, ...(authorization ? { plan_approval_filename: authorization.plan_approval_filename, recipe_approval_filename: authorization.recipe_approval_filename } : {}) });
  const inspection = inspectionRunSchema.safeParse(payload);
  return inspection.success ? inspection.data : recipeExecutionSchema.parse(payload);
}
export function parseWorkflowExecution(payload: unknown): InspectionRun | RecipeExecutionResult {
  const inspection = inspectionRunSchema.safeParse(payload);
  return inspection.success ? inspection.data : recipeExecutionSchema.parse(payload);
}
export async function loadInspectionRuns(): Promise<InspectionRun[]> {
  const response = await fetch("/api/v1/inspection-runs", { credentials: "same-origin", cache: "no-store" });
  const payload = await boundedJson(response);
  if (!response.ok) throw new Error("Inspection history unavailable. Restart the updated API.");
  return z.object({ records: z.array(inspectionRunSchema).max(100), execution_performed: z.literal(false) }).parse(payload).records;
}
