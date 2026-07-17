# Three-day preparation plan

## Day 1 — REST and FastAPI

Goal: understand and demonstrate the complete request-response flow.

1. Create the virtual environment and install dependencies.
2. Run the API and use Swagger.
3. Read `app/main.py`, `app/models.py` and `app/services/extractor.py`.
4. Modify one request validation rule.
5. Add one field to the response contract.
6. Run the tests and repair any test affected by your change.
7. Explain aloud:
   - Why this endpoint uses POST.
   - What validation occurs before business logic.
   - Why the endpoint does not contain all business logic.
   - What 200, 422, 500 and 502 mean here.

Deliverable: API runs locally and all tests pass.

## Day 2 — Git, CI and evaluation

Goal: show a safe change process.

1. Create a GitHub repository.
2. Commit the initial version.
3. Create branch `feature/add-banorte-case`.
4. Add a Banorte case to the golden dataset.
5. Intentionally break the expected value and observe evaluation failure.
6. Correct it and run:
   - `pytest -q`
   - `python scripts/evaluate.py`
7. Push the branch and open a pull request.
8. Inspect the GitHub Actions workflow.
9. Merge only after CI passes.
10. Practice explaining baseline, regression, threshold and rollback.

Deliverable: public or private repository with one pull request and green CI.

## Day 3 — monitoring, cloud and interview defense

Goal: explain production readiness without overclaiming.

1. Study the middleware logs and identify:
   - request ID
   - status
   - endpoint
   - processing time
2. Understand what should additionally be sent to Application Insights:
   - request rate
   - error rate
   - latency p95
   - external dependency failures
   - token and cost metrics
   - extraction quality metrics
3. Review the external API client:
   - authentication header
   - timeout
   - retries
   - retryable and non-retryable errors
4. Build and run the Docker image if Docker is available.
5. Prepare a two-minute project explanation.
6. Practice ten technical interview questions.

Deliverable: repository, README, architecture explanation and honest limitations.
