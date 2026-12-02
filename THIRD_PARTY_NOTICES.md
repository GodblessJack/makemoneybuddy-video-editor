# Third-Party Notices

The MIT license at the repository root applies to the MakeMoneybuddy entry skill,
installer, routing code, references, and project documentation.

Bundled and runtime dependencies retain their own licenses:

- **cangshu-koubo-video-skills** by QQTangBa: Apache License 2.0. The source is
  pinned in `makemoneybuddy-video-editor/vendor/` and its full license is kept in
  `makemoneybuddy-video-editor/vendor/licenses/cangshu-koubo-video-skills-APACHE-2.0.txt`.
- **OpenFilm**: MIT. It is installed at runtime and is not copied into the
  distributable skill archive. See `makemoneybuddy-video-editor/vendor/licenses/openfilm-MIT.txt`.
- **Tabler Icons**: MIT. Its notice is included with the vendored motion
  templates.
- **Remotion**: separate commercial/open-source license terms. The installer
  downloads the pinned package; users must determine whether their use qualifies
  for Remotion's free or paid license.
- **Fonts, sound effects, Whisper models, and user media** are not bundled and
  remain subject to their own licenses and the user's rights.

Do not describe the entire repository as MIT-only when redistributing the
vendored Apache-2.0 source or runtime dependencies.
