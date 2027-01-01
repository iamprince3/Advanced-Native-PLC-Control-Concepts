# APFC and RTC-LDR native virtual validation — 1 January 2027, 22:06 IST

Two additional projects from the previously staged 18 were imported and executed in **CODESYS V3.5 SP22 Patch 5 (3.5.22.50)** in isolated educational simulation. Actual source imports, Ladder round trips, final 0-error / 0-warning compiler messages, and fixture comparisons are recorded. No field hardware, physical controllers, real power equipment, or commissioning were involved.

| Pilot | Native LD networks | Contacts | Coils | Observed fixtures including cold baseline | Compared Boolean values |
|---|---:|---:|---:|---:|---:|
| [APFC Virtual Panel](04_APFC_Virtual_Panel/Native_Result.json) | 14 | 40 | 14 | 9/9 PASS | 216/216 |
| [RTC/LDR Virtual Streetlight](08_RTC_LDR_Virtual_Streetlight/Native_Result.json) | 15 | 41 | 15 | 9/9 PASS | 234/234 |
| Total | 29 | 81 | 29 | 18/18 PASS | 450/450 |

Both simulations stopped and logged out successfully. The stale template reference to IoStandard 3.1.3.1 and a project save warning appeared in raw diagnostics; the batch removed the stale reference and the final native compiler messages were clean. No native GUI screenshot or HMI validation was produced; this was a headless, scoped native run. The RTC log contains cumulative messages from the prior APFC run; the separate JSON retains each project's own actual comparisons.

Compared with the earlier handover, **5 of 21 projects now have scoped native virtual evidence** (96 LD networks, 33/33 native scenario/fixture checks across the five). The remaining **16 projects are still source-preflight candidates**, not native successes. The full 389-network source-derived diagram gallery remains unchanged.

## Evidence contents

- `Native_RoundTrip.xml`: byte-exact native CODESYS LD export.
- `Native_Result.log`: byte-exact native run log.
- `Native_Result.json`: actual expected/observed values, result flags and cleanup, reserialized with private machine paths removed.
- Native project binaries and private local paths are not included.

| File | SHA-256 |
|---|---|
| `04_APFC_Virtual_Panel/Native_Result.log` | `940d471b80dd5e44cff6da032c02003950e0ffb79c3a4cf49a26f34f9263b2ff` |
| `04_APFC_Virtual_Panel/Native_Result.json` | `8e6e5784f176cb07b27351d113dd9b20ce50730a8afb549703dc0baef236f385` |
| `04_APFC_Virtual_Panel/Native_RoundTrip.xml` | `137b0f2c4d4f693cc374ce97fb4f3257b79783bbf241be84ec309571f484d518` |
| `08_RTC_LDR_Virtual_Streetlight/Native_Result.log` | `dace76ecb4a0a55e81e9a73c8d8c8b91c0c2650c19907a2e858cbcb627fe78cb` |
| `08_RTC_LDR_Virtual_Streetlight/Native_Result.json` | `bc1c72886c365f2ce116b9daeae1bfbf534399050576241afaef0eed8be97f73` |
| `08_RTC_LDR_Virtual_Streetlight/Native_RoundTrip.xml` | `6793fb55f3c0547489a291bcf180e072f10ca77b66841cadc4fc71fb5214e5a9` |

These are virtual educational studies, not verified controller deployments or certified protection/control systems.
