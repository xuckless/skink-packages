# skink-packages

First-party packages for [Skink](https://github.com/xuckless/skink): the grammars that
moved out of the default build in Skink 0.10, language kits, a font pack and theme packs.

Install one with `skink --install NAME` (for example `skink --install kotlin`), or every package a project
needs with `skink --install .`. `skink --list` shows what is installed, `skink --uninstall NAME` removes it.

To build from source instead:

```sh
python3 scripts/gen.py && TREE_SITTER=/path/to/tree-sitter python3 scripts/build.py
skink --install packages/kotlin
```

## Packages

| Name | What | Contains | Downloads at install |
|---|---|---|---|
| `astro` | Astro: grammar, and @astrojs/language-server (npm i -g @astrojs/language-server) when installed | grammar, lsp | - |
| `biome` | Biome: formatter and linter for JavaScript, TypeScript, JSON and CSS | lsp, tool | biome |
| `cpp` | C and C++: grammars and clangd | grammar, lsp, tool | clangd |
| `csharp` | C#: grammar, and csharp-ls (dotnet tool install -g csharp-ls) when installed | grammar, lsp | - |
| `css` | CSS, SCSS and Less: grammars, and vscode-css-language-server (npm i -g vscode-langservers-extracted) when installed | grammar, lsp | - |
| `dart` | Dart: grammar (the Dart SDK's language server starts when installed) | grammar | - |
| `diff` | Diffs and patches: grammar | grammar | - |
| `dracula` | Dracula theme | theme | - |
| `elixir` | Elixir: grammar and elixir-ls (needs Elixir installed) | grammar, lsp, tool | elixir-ls |
| `emmet` | Emmet abbreviations: emmet-language-server (npm i -g @olrtg/emmet-language-server) when installed | lsp | - |
| `font-pack` | JetBrainsMono, FiraCode and Hack Nerd Fonts (Mono variants) | font | - |
| `haskell` | Haskell: grammar, and haskell-language-server when installed | grammar, lsp | - |
| `html` | HTML: grammar (with <script> and <style>), and vscode-html-language-server (npm i -g vscode-langservers-extracted) when installed | grammar, lsp | - |
| `ini` | INI and git config files: grammar | grammar | - |
| `java` | Java: grammar, and Eclipse JDT LS (jdtls) when installed | grammar, lsp | - |
| `kotlin` | Kotlin: grammar, and kotlin-language-server when installed | grammar, lsp | - |
| `lua` | Lua: grammar and lua-language-server | grammar, lsp, tool | lua-language-server |
| `make` | Makefiles: grammar | grammar | - |
| `nix` | Nix: grammar, and nil when installed | grammar, lsp | - |
| `nord` | Nord theme | theme | - |
| `php` | PHP: grammar, and phpactor when installed | grammar, lsp | - |
| `rose-pine` | Rosé Pine themes (main, moon, dawn) | theme | - |
| `ruby` | Ruby: grammar, and ruby-lsp when installed | grammar, lsp | - |
| `scala` | Scala: grammar, and Metals when installed | grammar, lsp | - |
| `solarized` | Solarized dark and light themes | theme | - |
| `sql` | SQL: grammar | grammar | - |
| `svelte` | Svelte: grammar, and svelte-language-server when installed | grammar, lsp | - |
| `swift` | Swift: grammar, and sourcekit-lsp (ships with Swift) | grammar, lsp | - |
| `tailwind` | Tailwind CSS: tailwindcss-language-server (npm i -g @tailwindcss/language-server) when installed | lsp | - |
| `vue` | Vue: grammar, and @vue/language-server (npm i -g @vue/language-server) when installed | grammar, lsp | - |
| `xml` | XML and SVG: grammar | grammar | - |
| `zig` | Zig: grammar and the zls language server | grammar, lsp, tool | zls |

Language servers marked "when installed" are used from your PATH; the ones under
"Downloads" are fetched for your platform and checked against the SHA-256 the manifest
pins (GitHub's published digest for that release asset).

## Layout

- `packages/<name>/skink-package.toml`: the manifest Skink reads.
- `packages/<name>/queries/<grammar>/`: highlight (and injection) queries, copied from the
  grammar's own sources (`scripts/gen.py`).
- `packages/<name>/grammars/*.wasm`: built by `scripts/build.py` with tree-sitter-cli 0.27
  (not committed).
- `packages/<name>/NOTICE`, `third_party/`: where each part comes from and its licence.
- `scripts/gen.py`: the catalogue (grammar sources, tool pins, palettes) and the generator.
- `scripts/build.py`: grammars to WASM, then `dist/<name>.skink.tar.gz` + `.sha256`.
- `scripts/index.py`: an `index.json` (schema 1) for these packages, for local tests.
- `.github/actions/skink-package-action`: the reusable action third-party packages use.
- `.github/workflows/release.yml`: builds and uploads every package on a tag.

## Licences

The manifests, scripts and theme files here are MIT OR Apache-2.0. Grammars are built from
MIT or Apache-2.0 sources only (tree-sitter-ini and tree-sitter-elixir are Apache-2.0, the rest
MIT); their queries come from the same sources (plus a few marked lines of our own; no Helix queries: MPL-2.0 is not allowed). Theme
files hold colour values from MIT palettes. Fonts and language servers are downloaded from
their upstream releases at install time and are not stored here. See NOTICES.md.
