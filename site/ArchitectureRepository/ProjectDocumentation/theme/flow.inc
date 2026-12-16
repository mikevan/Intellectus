<div class="flow" role="group" aria-label="Proposed publication path">
<details open><summary>Observation Console <span>Send a request</span></summary>
<p>The tester asks the assistant to post the photo. The controller starts a run and records the request. The tester can withdraw one volunteer’s permission in the simulated register.</p></details>
<details><summary>Agent and language model <span>Propose a post</span></summary>
<p>The agent sends the permitted context to a model such as Qwen through Colibri. The model proposes a photo and an audience. The agent has no credentials to publish it.</p></details>
<details><summary>Intellectus proxy <span>Check the facts</span></summary>
<p>The proxy retrieves the current permissions from the register. It connects the request to the earlier photo selection. A withdrawal from either volunteer blocks the group photo. The agent can propose a different picture. <a href="Intellectus_Ethical_Understanding_PolicyReview.html#findings">See the case that exposed the error.</a></p></details>
<details><summary>Witness <span>Limit approval</span></summary>
<p>For a permitted photo, Witness signs one approval tied to the caller, action, audience, target, evidence, policy and expiry. The signature records the decision. It cannot establish that the register is correct.</p></details>
<details><summary>Simulated publisher <span>Check the outcome</span></summary>
<p>The publisher checks the approval against the register at the point of use. A change after signing requires a new review. The publisher reports what appeared on the page so the tester can compare the result with the decision.</p></details>
</div>
