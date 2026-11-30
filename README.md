# Kasanova Ecosystem dApps

Community listings for the [Kasanova dapp browser](https://kasanova.app/dapps).
Submit your project through a pull request, just like the
[ecosystem faucet](https://github.com/kasanova-io/kasanova-ecosystem-faucet).

## Connect your dapp to Kasanova

Use the [Kasanova dApp SDK](https://github.com/kasanova-io/dapp-sdk#quick-start)
for TypeScript types, wallet detection and connection helpers:

```sh
npm install @kasanovaio/dapp-sdk
```

Call this from your **Connect wallet** button inside Kasanova's dapp browser:

```ts
import { waitForKasware } from '@kasanovaio/dapp-sdk';

export async function connectKasanova() {
  const wallet = await waitForKasware();
  const [address] = await wallet.requestAccounts();
  if (!address) throw new Error('Wallet connection was declined.');
  return { address, network: await wallet.getNetwork(), wallet };
}
```

Handle rejected requests in your UI. The provider is injected in Kasanova's
browser; opening your site in an ordinary mobile browser does not inject it.
The SDK is optional if you already use the supported `window.kasware` methods.
Read-only projects can be listed without requesting wallet access.

- [SDK package](https://www.npmjs.com/package/@kasanovaio/dapp-sdk)
- [Supported methods and limitations](https://github.com/kasanova-io/dapp-sdk#api-reference-windowkasware)
- [Vanilla JavaScript example](https://github.com/kasanova-io/dapp-sdk/blob/main/examples/vanilla/index.html)
- [React example](https://github.com/kasanova-io/dapp-sdk/blob/main/examples/react/KasanovaWallet.tsx)

### Test before publishing

1. Include a public HTTPS test deployment in `dev_url` in a draft PR and ask
   maintainers to enable that origin for DEV review. Provider access and deep links require
   an approved origin; SDK installation alone does not enable them.
2. Open the project from Kasanova's DEV browser with a TN10 wallet. Check
   `getNetwork()` before building any network-specific request. The site cannot
   switch the wallet's network through the SDK.
3. Test connection approval and rejection, account/network changes, and any
   signing flow your project uses. Keep the wallet's approval controls in the
   journey. Include the expected result and reproduction steps in your PR.
4. Use your public mainnet URL in `url`. Explain additional redirect or signing
   origins in the PR so maintainers can review them.

For integration help, use the [SDK issue tracker](https://github.com/kasanova-io/dapp-sdk/issues).

## Add your dapp

1. Fork this repository.
2. Copy `TEMPLATE.json` to `dapps/your-dapp.json`.
3. Replace the example metadata. Use your public mainnet URL in `url`; optionally
   provide a separate testnet deployment in `dev_url`.
4. Install the validator: `python -m pip install -r requirements.txt`.
5. Run `python scripts/catalog.py` and include the resulting `catalog.json`.
6. Open a pull request targeting `dev`. Explain what your dapp does and how to test it in Kasanova.

The filename must match the stable `id`. Use a brief plain-text description,
a lowercase category such as `defi`, `games`, `nft`, `social`, `education`,
`marketplace`, `tools`, or `infrastructure`, and declare the chain layer.
The current native browser supports `l1`; other layers appear only when the
Open Dap service's supported-layer configuration enables them.
URLs must use public HTTPS origins without embedded credentials. `icon_url`
and `dev_url` may be omitted or empty. Your project must own or have permission
to use its name, artwork, and destinations.

## Review and publication

Maintainers review project ownership, destinations, mobile usability, wallet
connection, and any signing flow. Passing automated validation alone is not
approval. Listings are discovery entries, not a security endorsement.

Reviewed changes follow `feature → dev → release/<version> → main` with regular
merge commits. The independent Open Dap service refreshes the published
`main/catalog.json` every five minutes; the website and wallet read its
environment-filtered catalog directly.
This integration must be deployed before a registry change can reach users.

Kasanova controls featured placement, ordering, environment availability, and
iOS release restrictions. Those controls cannot be set in a submitted listing.
Existing listings keep their current availability when imported. Newly approved
projects use Open Dap's normal environment and release policies.

## Update or remove a listing

Edit the existing JSON file and rebuild the catalog. To request removal, delete
the file and rebuild. Keep the same ID for metadata updates. Explain domain or
ownership changes in the PR so maintainers can review the new origin.

If GitHub is unavailable or a catalog is invalid, Open Dap keeps its last valid
catalog in durable storage, including removals across restarts. A packaged
snapshot is used only before the service has saved its first valid catalog.

## Checks

```sh
python scripts/catalog.py --check
python -m unittest discover -s tests
```

The catalog contains data only. Never add scripts, wallet secrets, credentials,
transaction payloads, or environment and feature controls to a listing.
