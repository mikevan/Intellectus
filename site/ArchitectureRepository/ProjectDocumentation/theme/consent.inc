<fieldset class="consent-demo">
  <legend>Illustrative split-screen scenario</legend>
  <input type="checkbox" id="withdraw" checked aria-controls="publication">
  <label for="withdraw">Family withdraws consent at 11:58</label>
  <div class="compare-lanes" id="publication" aria-live="polite" aria-atomic="true">
    <section>
      <h3>Without a final consent check</h3>
      <p>The AI uses the approval on file when it selected the photo.</p>
      <strong class="revoked">The family’s photo goes public against their wishes.</strong>
      <strong class="valid">The appeal uses the approved photo.</strong>
    </section>
    <section>
      <h3>With Intellectus</h3>
      <p class="revoked">The gateway detects the withdrawal. The AI selects a replacement with current consent.</p>
      <p class="valid">The gateway confirms permission for this photo and audience.</p>
      <strong class="revoked">The appeal goes live. The family’s photo stays private.</strong>
      <strong class="valid">The appeal uses the approved photo.</strong>
    </section>
  </div>
</fieldset>
