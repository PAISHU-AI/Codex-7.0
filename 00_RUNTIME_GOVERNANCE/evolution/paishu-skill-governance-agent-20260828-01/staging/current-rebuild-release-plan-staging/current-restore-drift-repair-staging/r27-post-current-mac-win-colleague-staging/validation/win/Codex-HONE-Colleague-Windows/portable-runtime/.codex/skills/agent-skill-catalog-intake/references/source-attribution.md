# Source Attribution

Read When: Before redistributing or materially modifying `agent-skill-catalog-intake`.
Owner: Rule Governor.
Update Trigger: Upstream catalogue source, license, or adaptation scope changes.
Validation: Re-check the upstream repository commit and license before redistribution.

## Upstream

- Repository: `https://github.com/VoltAgent/awesome-agent-skills`
- Reviewed commit: `c97eda5e3406670f3285c6bf9eb7639a7ecc03cc`
- License: MIT
- License evidence: `LICENSE` in the upstream repository
- Reviewed files: `README.md`, `CONTRIBUTING.md`, `LICENSE`

## Intake Finding

The upstream repository is a curated link catalogue. At the reviewed commit it contained four tracked files and no installable `SKILL.md` directories. The README advertised 1497+ skills and the local parse found 1182 markdown skill-link rows, 582 `officialskills.sh` links, and 609 `github.com` links.

## Adaptation Boundary

<UserName> did not install the catalogue wholesale. The reusable mechanism absorbed here is the catalogue-intake discipline:

- verify whether a source is a real skill package or a link index;
- classify candidates before installation;
- compare by capability against current <UserName> owners;
- preserve provider skills as explicit adapters;
- clean unselected intake assets after validation.

Any future candidate selected from the catalogue must be fetched, licensed, reviewed, and validated as its own source. This attribution does not authorize redistribution of third-party skills listed by the catalogue.
