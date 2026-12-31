# infra/: what has to exist in Google Cloud

Written down once, in Terraform, so it can be reviewed in a PR and built the same way again. Think of opening a small shop:

| What | In the shop | Why it is there |
|---|---|---|
| **Cloud Run service** (`cdi-audit-dev`) | The shop | Runs our container. Opens when somebody comes, closes when nobody does, so an idle day costs nothing. At most one copy runs |
| **Artifact Registry** (`cdi-audit`) | The storeroom | Keeps every image, tagged with the commit it was built from. Going back means picking an older one |
| **Run identity** | The shop assistant's badge | The program asks Gemini with it, so there is no API key. It opens nothing else |
| **Deploy identity** | The delivery driver's badge | GitHub uses it to bring a new image to this one service. It can't touch anything else in the project, production included |
| **BigQuery table**, filled by a **log sink** | The ledger | Google keeps the log for about 30 days. The sink copies every audit and ruling into a table that doesn't forget and can be counted |
| **Loop identity** | The bookkeeper's badge | The weekly count reads this one table with it, and may open this one service. It can't change either |
| **Workload Identity Federation** | The check at the door | GitHub shows a pass that lasts minutes, and Google accepts it only from this repo's `main`. There is no key to leak |

**Not here, on purpose:** no storage bucket, and no database for the page. The nurse's queue lives in memory. A database comes when it has to survive a restart.

**Who can open the page?** Only the owner of the project. The service is private. A sign-in page for others comes later: the ready-made one
(Identity-Aware Proxy) admits only people from the same Google Cloud organization, unless more is set up.

**Dev and production** are the same set twice in one project, each with its own identities. A company would use two projects. Only the
storeroom is shared: production runs the very image dev has tested.

## Use it
In [Cloud Shell](https://shell.cloud.google.com), signed in as the owner. CD never runs this: it only ships images.

```bash
bash infra/tf.sh plan      # what would change
bash infra/tf.sh apply     # do it, after you typed yes

# open the page: then Web Preview, port 8080
gcloud run services proxy cdi-audit-dev --region us-central1
```

Production-minded pieces borrowed from the [scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard/tree/main/infra). One thing is
stricter here: there, the deploy identity can change every Cloud Run service in the project.
