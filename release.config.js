// release.config.js - configuration for semantic-release.
// semantic-release reads the commit messages since the last release tag,
// decides the next version (MAJOR.MINOR.PATCH), writes the changelog,
// bumps the VERSION file, commits those files back and creates a git tag.

module.exports = {
  // Only commits on the "main" branch create releases.
  branches: ["main"],

  // Tag name for each release, e.g. v1.2.3
  tagFormat: "v${version}",

  plugins: [
    // 1) ANALYZE: read commit messages and decide the release type.
    //    Uses the standard Conventional Commits rules:
    //      fix: ...              -> PATCH  (1.0.0 -> 1.0.1)
    //      feat: ...             -> MINOR  (1.0.0 -> 1.1.0)
    //      BREAKING CHANGE ...   -> MAJOR  (1.0.0 -> 2.0.0)
    [
      "@semantic-release/commit-analyzer",
      {
        preset: "conventionalcommits",
        // The standard parser only reads "BREAKING CHANGE:" in the commit
        // footer. This pattern also accepts it as the commit TYPE on the
        // first line, e.g. "BREAKING CHANGE: Readme file changed major."
        parserOpts: {
          headerPattern: /^(\w*(?: CHANGE)?)(?:\((.*)\))?!?: (.*)$/,
          noteKeywords: ["BREAKING CHANGE", "BREAKING CHANGES"],
        },
        releaseRules: [{ type: "BREAKING CHANGE", release: "major" }],
      },
    ],

    // 2) NOTES: generate the release notes text from the same commits.
    [
      "@semantic-release/release-notes-generator",
      {
        preset: "conventionalcommits",
        parserOpts: {
          headerPattern: /^(\w*(?: CHANGE)?)(?:\((.*)\))?!?: (.*)$/,
          noteKeywords: ["BREAKING CHANGE", "BREAKING CHANGES"],
        },
        // Section headings in the changelog for each commit type.
        presetConfig: {
          types: [
            { type: "BREAKING CHANGE", section: "Breaking Changes" },
            { type: "feat", section: "Features" },
            { type: "fix", section: "Bug Fixes" },
          ],
        },
      },
    ],

    // 3) CHANGELOG: prepend the release notes to CHANGELOG.md.
    [
      "@semantic-release/changelog",
      {
        changelogFile: "CHANGELOG.md",
        changelogTitle: "# Changelog",
      },
    ],

    // 4) EXEC: in the "prepare" step (after the new version is known),
    //    run our Python script to write the version into the VERSION file.
    [
      "@semantic-release/exec",
      {
        prepareCmd: "python publish/bump_version.py ${nextRelease.version}",
      },
    ],

    // 5) GIT: commit the updated CHANGELOG.md and VERSION back to the repo.
    //    "[skip ci]" stops this commit from starting the pipeline again
    //    (otherwise it would loop forever).
    [
      "@semantic-release/git",
      {
        assets: ["CHANGELOG.md", "VERSION"],
        message:
          "chore(release): ${nextRelease.version} [skip ci]\n\n${nextRelease.notes}",
      },
    ],

    // 6) GITHUB: create a GitHub Release page for the new tag.
    "@semantic-release/github",
  ],
};
