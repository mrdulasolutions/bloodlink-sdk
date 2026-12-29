# Security and privacy

Report issues through [GitHub private vulnerability reporting](https://github.com/mrdulasolutions/bloodlink-sdk/security/advisories/new). Include a commit and minimal sanitized reproduction. Never attach credentials, device addresses, raw recordings or personal logs.

Use a trusted checkout. Build scripts and Blood sources are executable. The SDK evaluates bounded declarative transformations without loading external drivers. It does not automatically fetch research links, grant device access or publish drafts. Any process with your filesystem permissions can alter local drafts and review notes. Do not use local attestations to establish authorship or device identity.

Review manifest values before sharing. A fixed request can change hardware state. Check the output of `encode` before handing an adapter to the runtime owner. Avoid credentials and personal information in labels, fixtures, URLs and notes. Keep the ignored `.local` directory private. Verify live permission handling in the runtime before adding a physical integration.
