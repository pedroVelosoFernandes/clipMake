from __future__ import annotations

from pipeline.models import ClipPlan, Job, Transcript


def run(job: Job, transcript: Transcript) -> list[ClipPlan]:
    """Call Bedrock with the transcript to get highlight windows + ClipPlan[].

    Stub: returns empty list. Real impl will:
      - build a prompt from transcript (chunked if long)
      - call bedrock-runtime with a Claude model
      - parse structured output into ClipPlan list
      - cap to job.settings.max_clips
    """
    return []
