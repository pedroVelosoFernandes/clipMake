export type JobStatus =
  | "queued"
  | "ingesting"
  | "transcribing"
  | "analyzing"
  | "awaiting_review"
  | "tracking"
  | "rendering"
  | "publishing"
  | "done"
  | "failed";

export interface TimeRange {
  start_s: number;
  end_s: number;
}

export interface SubtitleStyle {
  enabled: boolean;
  font: string;
  size_px: number;
  color: string;
  stroke_color: string;
  stroke_px: number;
  placement: "top" | "center" | "bottom";
  highlight_color: string | null;
  max_chars_per_line: number;
}

export interface VoiceSettings {
  mode: "none" | "narrator" | "character" | "narrator_plus_character";
  narrator_voice_id: string | null;
  character_voice_id: string | null;
}

export interface ClipPlan {
  clip_id: string;
  title: string;
  hook: string | null;
  source_window: TimeRange;
  crop: "face_track" | "center" | "smart";
  subtitles: SubtitleStyle;
  voice: VoiceSettings;
  face_tracking: boolean;
  use_ai_video: boolean;
  use_dopamine_broll: boolean;
  dopamine_broll_key: string | null;
  score: number | null;
  rationale: string | null;
}

export interface Job {
  id: string;
  created_at: string;
  updated_at: string;
  status: JobStatus;
  input: { kind: "video" | "text"; source_path: string | null; source_url: string | null; text: string | null };
  settings: { output: "local" | "s3"; s3_bucket: string | null; s3_prefix: string | null; max_clips: number; target_duration_s: TimeRange };
  plans: ClipPlan[];
  outputs: string[];
  error: string | null;
}

const base = "/api";

export async function listJobs(): Promise<Job[]> {
  const r = await fetch(`${base}/jobs`);
  if (!r.ok) throw new Error(`listJobs: ${r.status}`);
  return r.json();
}

export async function getJob(id: string): Promise<Job> {
  const r = await fetch(`${base}/jobs/${id}`);
  if (!r.ok) throw new Error(`getJob: ${r.status}`);
  return r.json();
}

export async function createJob(file: File): Promise<Job> {
  const form = new FormData();
  form.append("file", file);
  const r = await fetch(`${base}/jobs`, { method: "POST", body: form });
  if (!r.ok) throw new Error(`createJob: ${r.status}`);
  return r.json();
}

export async function updatePlans(id: string, plans: ClipPlan[]): Promise<Job> {
  const r = await fetch(`${base}/jobs/${id}/plans`, {
    method: "PUT",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(plans),
  });
  if (!r.ok) throw new Error(`updatePlans: ${r.status}`);
  return r.json();
}

export async function startRender(id: string): Promise<Job> {
  const r = await fetch(`${base}/jobs/${id}/render`, { method: "POST" });
  if (!r.ok) throw new Error(`startRender: ${r.status}`);
  return r.json();
}

export function subscribe(id: string, onEvent: (msg: MessageEvent) => void): EventSource {
  const es = new EventSource(`${base}/jobs/${id}/events`);
  es.addEventListener("progress", onEvent);
  es.addEventListener("snapshot", onEvent);
  return es;
}
