# Protecting private work

## Supported versions

Only the latest stable release receives fixes. Use its installable ZIP and compare its SHA-256 digest with the published checksum. Older releases remain available for historical use. Report issues against the current release where possible.

## Before committing

Keep working scripts, personal research, client material, exports, and unredacted images outside the clone. Use fictional or explicitly cleared material in public examples. Review the entire staged diff privately, including filenames and metadata.

1. Copy the noreply address shown under [GitHub email settings](https://github.com/settings/emails). Enable email privacy and blocking of pushes that expose your address if appropriate for your account.
2. In this clone, run `git config --local user.email "YOUR_GITHUB_NOREPLY_ADDRESS"` with that address. Review your Git display name separately.
3. Run `python3 scripts/check_privacy.py --identity`. It checks both effective Git identities for the GitHub noreply domain, including environment overrides. It does not verify ownership of the address.
4. Check `git config --get core.hooksPath` and existing hooks. If unused, enable `git config --local core.hooksPath .githooks`. Otherwise call the command from step 3 from your own pre-commit hook and propagate failures.

The hook runs locally only. GitHub editors, integrations and other clones may use different identities. Review their settings separately. The staged check inspects paths, ignored files, symlinks, submodules, and recognized credentials, contact details, local paths, workspace links and signed URLs. It may miss unfamiliar formats and cannot judge whether a story or image is confidential. It has no effect on past commits.

GitHub Actions checks the pushed snapshot and pull requests. A push may already be visible when a check fails. Review secret scanning, push protection and required checks in repository settings where available. Neither the hook nor the workflow changes those settings.

## Sharing a preview

Use the [client preview instructions](README.md#client-preview). Review the actual HTML, its embedded data, shot IDs, visible text and every image. Rebuilt images can still show faces, labels, screen content and watermarks. Keep full HTML, review JSON, CSV files, frame plans and reports internal. Sharing a preview does not restrict copying.

## Packaging

Review changes to `release-files.txt` as carefully as source changes. From a Git clone, run `python3 scripts/build_release.py preview.zip` with a new destination. The builder checks an indexed snapshot and prints a SHA-256 checksum. Files outside the manifest block packaging except for the verification workflow and six historical module references listed in `scripts/build_release.py`. None of these seven files goes into the installable ZIP. Never add versioned copies of the entry point to the manifest. GitHub's automatic source archives reflect the tag and include repository configuration.

## If something leaks

Revoke or rotate exposed credentials first. Check past revisions, forks, logs, release downloads and shared previews. Removing a file from the current branch cannot recall existing copies. Coordinate any history rewrite separately with maintainers and collaborators.

Use GitHub's private vulnerability reporting option if available. Otherwise ask for a private contact channel without posting sensitive details. Send a minimal reproduction using synthetic data and the affected version. Never include live secrets, private client material or personal information in a public issue.
