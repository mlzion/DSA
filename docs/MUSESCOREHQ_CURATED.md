# MuseScore General HQ curated catalogs

## DSA-05 execution status

The dedicated workflow is [dsa-05-musescorehq-release.yml](../.github/workflows/dsa-05-musescorehq-release.yml). It acquires Debian binary package `musescore-general-soundfont-lossless` and its matching source package at exact version `0.2.1-1`, verifying the package/source metadata through Debian's signed stable repository. The failed run confirmed the installed binary is named `MuseScore_General_Full.sf2`; Debian copyright `Files:` patterns refer to paths in the source tree, where the upstream asset is `MuseScore_General_HQ.sf2`.

The correction checks the source package's `debian/copyright` patterns against that original source-tree file. It also verifies the exact upstream 0.2.1 license document, its included MIT/COPYING grant and required acknowledgements, and the sample-source CSV. The resulting archive license file retains both Debian copyright notices, the upstream license text and the complete sample-source attribution CSV. This recognizes the upstream MIT grant while preserving its contributor and per-sample provenance; the gate still stops if those source files, matching Debian copyright stanza, version, or license text do not verify.

After the license gate it uses the existing `sf2_split.py` and `dsa.py` utilities. It checks repeat-generation hashes, preset coverage, FluidSynth load compatibility, and sample-identical representative renders for every mapped preset. It packages all nonempty family catalogs into one deterministic `MuseScoreHQ_Curated_SoundFonts.zip` with the license notice, source mapping manifest, and checksums. Publication uses workflow-scoped `GITHUB_TOKEN` permissions and tag `dsa-05-musescorehq`, then checks public asset URLs.

The source and license correction is committed, but the corrected workflow has not yet been run. No newly verified source checksum, catalog counts, file sizes, build verification result, or release URL is recorded yet. These results are produced only by a successful workflow run; the release is withheld automatically if the source or license gate fails.

Run the workflow from the [DSA-05 Actions page](https://github.com/mlzion/DSA/actions/workflows/dsa-05-musescorehq-release.yml): select **Run workflow**, choose `main`, and start it. Review the run summary and logs for exact source and verification results. A successful run publishes the ZIP at:

`https://github.com/mlzion/DSA/releases/download/dsa-05-musescorehq/MuseScoreHQ_Curated_SoundFonts.zip`
