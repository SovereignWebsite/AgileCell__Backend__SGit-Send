# Send's server

The server of [send.sgit.ai](https://send.sgit.ai): sending files, encrypted in the browser before they leave. It was one
half of the server at `the-cyber-boardroom/SGraph-AI__App__Send`, which also keeps vaults. This folder holds Send's half
only, moved as it was ([Issues__Send #287](https://github.com/SovereignWebsite/Issues__Send/issues/287)), from commit
`522192c` (v0.34.6). The vault half stays out of it.

## The 24 addresses

| Family | Addresses |
|---|---|
| `/api/transfers/` | create, upload, complete, info, download, download-base64, delete, check-token, validate-token (9) |
| `/api/presigned/` | capabilities, initiate, complete, cancel, upload-url, download-url (6): large files, S3 only |
| `/api/info/` | health, server, status, version, versions (5) |
| `/api/public-preview/` | og, og-image, info (3) |
| `/api/early-access/` | signup (1) |

`tests/unit/test_the_24_addresses.py` fails if there is one more or one fewer.

## Run the tests

```
pip install -r requirements.txt
python3 -m pytest -q tests          # in memory; conftest.py hides AWS credentials, so no test reaches a bucket
python3 -I tools/compare_with_older.py <checkout of SGraph-AI__App__Send>   # the same requests against both servers
```

## Not here yet

- **The admin service** that looks up access tokens. Send's server still asks it, as before (Issues__Send #33, #43). Its
  three tests that start the admin app in memory stay in the older repository for now.
- **Deploy.** Nothing here deploys. The Lambda, container and CloudFront set-up come in a later step.
- **A real key check.** send.sgit.ai checks a key by calling `POST /api/transfers/complete/access-key-check` (401: wrong key, 404: the key works), because `check-token` would put the key in the address. That rests on the order inside `complete`: key, then transfer, then count; `tests/unit/lambda__user/fast_api/routes/test_Routes__Transfers__key_check_order.py` keeps it. Planned: a check that takes the key in a header and counts nothing; then the site moves to it.
- **Clean-up** (step 2 of #287): vault leftovers in the config, the storage paths and the CORS headers, and the findings
  of #248. Moved as they were, on purpose.

Licence: Apache-2.0, see `LICENSE` and `NOTICE` in this folder.
