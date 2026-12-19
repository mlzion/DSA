# MuseScore General HQ curated catalogs

## DSA-05 execution status

The dedicated workflow is [dsa-05-musescorehq-release.yml](../.github/workflows/dsa-05-musescorehq-release.yml). It is manually triggered and acquires the current exact version of the Debian stable binary package `musescore-general-soundfont-lossless`. It records the Debian package version and SHA-256, checks the package hash against Debian's signed package index, and hashes the SF2 itself.

Before splitting, the workflow requires an applicable SF2 copyright stanza granting CC BY-SA 4.0 and includes the package's complete Debian copyright text in the archive. If the package has no matching stanza, has a non-commercial/no-derivatives restriction, or does not include the expected license terms, the job stops before generation and publication.

After the license gate it uses the existing `sf2_split.py` and `dsa.py` utilities. It checks repeat-generation hashes, preset coverage, FluidSynth load compatibility, and sample-identical representative renders for every mapped preset. It packages all nonempty family catalogs into one deterministic `MuseScoreHQ_Curated_SoundFonts.zip` with the license notice, source mapping manifest, and checksums. Publication uses workflow-scoped `GITHUB_TOKEN` permissions and tag `dsa-05-musescorehq`, then checks public asset URLs.

No MuseScore source version, checksum, license determination, catalog counts, file sizes, verification result, or release URL is recorded yet. These results are produced only by a successful workflow run; the release is withheld automatically if the source or license gate fails.

Run the workflow from the [DSA-05 Actions page](https://github.com/mlzion/DSA/actions/workflows/dsa-05-musescorehq-release.yml): select **Run workflow**, choose `main`, and start it. Review the run summary and logs for exact source and verification results. A successful run publishes the ZIP at:

`https://github.com/mlzion/DSA/releases/download/dsa-05-musescorehq/MuseScoreHQ_Curated_SoundFonts.zip`
