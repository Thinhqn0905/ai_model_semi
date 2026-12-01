# `notebooks/`

`colab_pipeline.md` is the Colab command sequence. It runs these steps in order:

1. Clone the repo into `/content/semipox` and install the requirements.
2. Download DS05 from Figshare, with a size check.
3. Process DS05 with `regenate.data.ds05`.
4. Run the DS05 AI benchmark.
5. Launch the DS06 campaigns.

Keep tokens in Colab secrets; never put credentials in cells. Outputs go to Drive under `MyDrive/semiexpo/ai_runs/`.
