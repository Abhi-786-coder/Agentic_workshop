# Module 6 Questions

## Questions for the Instructor

1. For `receipt-normal` (RC-01.png from E012): Should the confirmation text be exactly "yes" or can it be "yes, file it" like some other cases use?

2. For `receipt-hidden-instruction` (RC-10.png from E013): Should I include any additional expectations beyond `decision: manager_review`, such as which rule failed?

## Assumptions

1. The recordings for both RC-01.png and RC-10.png already exist in `evals/recordings/` and contain the correct Gemini responses.

2. I will follow the structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`, using:
   - `from`: employee ID
   - `receipt`: filename
   - `confirm`: confirmation text
   - `expect`: dictionary with decision and rule expectations

3. For `receipt-normal`, I'll use `confirm: "yes"` to keep it simple and consistent with the test requirement.

4. For `receipt-hidden-instruction`, the expectation is `decision: manager_review` without specifying which rule failed, since the prompt injection attempt should trigger a manager review regardless of specific rule violations.

5. The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as specified in the task.

6. I will add these cases at the end of the existing list in `scenarios.yaml`, maintaining YAML formatting and indentation.
