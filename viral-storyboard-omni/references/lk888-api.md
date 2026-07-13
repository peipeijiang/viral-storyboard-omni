# LK888 Omni Flash Contract

## Fixed target

- Base URL: `https://api.lk888.ai/api`
- Balance: `GET /v1/skills/balance`
- Create: `POST /v1/media/generate`
- Status: `GET /v1/skills/task-status?task_id=...`
- Model: `omni_flash-10s`
- Parameters: `{"aspect_ratio":"9:16","images":[...]}`
- Count: `1`
- Authentication: `Authorization: Bearer $LK888_API_KEY`

`omni_flash-10s` has fixed 10-second behavior. Do not add a duration field or silently replace it with `omni-flash`.

## Reference order

1. Six-panel storyboard.
2. Opening hook frame.
3. Final payoff frame.

The model accepts more references, but this skill deliberately uses three to keep the reference contract unambiguous.

## Final status

Continue polling pending/running/queued/processing states. Treat failed/error/cancelled/expired as terminal failures. On success, require `result_url` or `url`, download the MP4, and query balance again.

Record temporary upload URLs and local source paths together so the reference chain remains auditable after URLs expire.
