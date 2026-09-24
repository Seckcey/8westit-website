# Central family audience and Bitdefender messaging

The owner redirected Central's marketing to individuals and families using personal computers. Business visitors belong with 8 West IT managed services. This supersedes the earlier website positioning that included solo businesses; it does not change product access or enrollment.

## Public changes

- Central hero, page description, social description and structured data now address individuals and families.
- A visible Bitdefender section explains planned malware, ransomware, malicious-site and phishing defenses and their relevance to personal information. The supplied logo has a transparent-background derivative; the original Downloads source is unchanged.
- The homepage feature uses the same audience and protection message.
- Business links lead to the existing managed IT services. Central stays in private preview with AI-only care and no public signup. Family account sharing, additional platforms and included features are not presented as available today.

## Vendor research and claim boundaries

Reviewed September 24, 2026 UTC, using Bitdefender's own documentation:

| Source | Finding used in the copy |
| --- | --- |
| [GravityZone MSP FAQ](https://www.bitdefender.com/business/support/en/faq--cloud-security-for-msp.html) | GravityZone provides endpoint threat protection; exact coverage depends on the selected offering. |
| [Security feature matrix](https://www.bitdefender.com/business/support/en/77209-1441675-security-features.html) | Editions, licenses and add-ons determine available protections. Vendor availability is not evidence of Central activation. |
| [GravityZone Business Security](https://www.bitdefender.com/en-us/business/smb-products/business-security) | Describes malware defenses, ransomware mitigation, web filtering and phishing prevention. The public copy describes these as planned capabilities, not verified live Central protection. |
| [GravityZone ITDR](https://www.bitdefender.com/en-us/business/products/identity-threat-detection-and-response) | Identity security concerns local/business accounts, Active Directory and Entra ID, with business identity integrations. This does not establish household identity monitoring. |
| [Digital Identity Protection dashboard](https://www.bitdefender.com/consumer/support/answer/116156/) | Separate consumer identity-monitoring service. |
| [Identity Theft Protection](https://www.bitdefender.com/en-us/consumer/identity-theft-protection) | Separate consumer product with plan-dependent monitoring and recovery features. These benefits are not claimed for Central. |

The owner selected whatever is available through GravityZone and is willing to add applicable coverage. No consumer identity-monitoring entitlement was established by that direction. Public wording explains the defense against theft of personal information through device/web security; at the owner’s request, the public page omits comparisons with separate identity-monitoring products and does not advertise those unconfirmed benefits. No provider subscriptions, policies, licenses or purchases are changed by this website release.

## Validation and release

All 39 existing website tests, the 21-page metadata/internal-link validator, asset-stamping check and deterministic generation passed. Chromium checked Central, the homepage and 365 at 390, 768 and 1440px: images decoded, no horizontal overflow or application page errors, FAQ and mobile navigation worked, and existing service tabs and the 365 example still responded. The business-services link was checked. The owner subsequently requested removing the identity-monitoring comparison; the public copy omits it. Desktop Central and phone homepage screenshots were reviewed visually. The generated logo retains the supplied icon/wordmark arrangement on a transparent background.

Public deployment must contain only `central/index.html`, `index.html`, `central.css` and `assets/brand/central/bitdefender-transparent-20260924.png`. Copy the current production release first to preserve server-only content and the inquiry implementation. Record the exact merged source, archive hash, previous/current release paths and production checks in the release pull request and the task's output release record after deployment.
