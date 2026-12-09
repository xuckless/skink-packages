# Third-party notices

Every package's NOTICE lists its parts. Summary:

| Part | Source | Licence |
|---|---|---|
| grammar + queries `dart` (dart) | crates.io `tree-sitter-dart` 0.3.0 | MIT |
| grammar + queries `zig` (zig) | crates.io `tree-sitter-zig` 1.1.2 | MIT |
| tool `zls` (zig), downloaded | https://github.com/zigtools/zls | MIT |
| grammar + queries `lua` (lua) | crates.io `tree-sitter-lua` 0.5.0 | MIT |
| tool `lua-language-server` (lua), downloaded | https://github.com/LuaLS/lua-language-server | MIT |
| grammar + queries `css` (css) | crates.io `tree-sitter-css` 0.25.0 | MIT |
| grammar + queries `scss` (css) | crates.io `tree-sitter-scss` 1.0.0 | MIT |
| grammar + queries `less` (css) | crates.io `tree-sitter-less` 1.0.0 | MIT |
| grammar + queries `html` (html) | crates.io `tree-sitter-html` 0.23.2 | MIT |
| grammar + queries `make` (make) | crates.io `tree-sitter-make` 1.1.1 | MIT |
| grammar + queries `ini` (ini) | crates.io `tree-sitter-ini` 1.4.0 | Apache-2.0 |
| grammar + queries `diff` (diff) | crates.io `tree-sitter-diff` 0.1.0 | MIT |
| grammar + queries `xml` (xml) | crates.io `tree-sitter-xml` 0.7.0 | MIT |
| grammar + queries `kotlin` (kotlin) | https://github.com/fwcd/tree-sitter-kotlin @ `d6af96d2e23e` | MIT |
| grammar + queries `java` (java) | crates.io `tree-sitter-java` 0.23.5 | MIT |
| grammar + queries `c` (cpp) | crates.io `tree-sitter-c` 0.24.2 | MIT |
| grammar + queries `cpp` (cpp) | crates.io `tree-sitter-cpp` 0.23.4 | MIT |
| tool `clangd` (cpp), downloaded | https://github.com/clangd/clangd | Apache-2.0 WITH LLVM-exception |
| grammar + queries `c_sharp` (csharp) | crates.io `tree-sitter-c-sharp` 0.23.5 | MIT |
| grammar + queries `ruby` (ruby) | crates.io `tree-sitter-ruby` 0.23.1 | MIT |
| grammar + queries `php` (php) | crates.io `tree-sitter-php` 0.25.1 | MIT |
| grammar + queries `swift` (swift) | crates.io `tree-sitter-swift` 0.7.4 | MIT |
| grammar + queries `elixir` (elixir) | crates.io `tree-sitter-elixir` 0.3.5 | Apache-2.0 |
| tool `elixir-ls` (elixir), downloaded | https://github.com/elixir-lsp/elixir-ls | Apache-2.0 |
| grammar + queries `haskell` (haskell) | crates.io `tree-sitter-haskell` 0.24.1 | MIT |
| grammar + queries `scala` (scala) | crates.io `tree-sitter-scala` 0.26.9 | MIT |
| grammar + queries `nix` (nix) | crates.io `tree-sitter-nix` 0.3.0 | MIT |
| grammar + queries `svelte` (svelte) | crates.io `tree-sitter-svelte-ng` 1.0.2 | MIT |
| grammar + queries `vue` (vue) | https://github.com/tree-sitter-grammars/tree-sitter-vue @ `ce8011a414fd` | MIT |
| grammar + queries `astro` (astro) | https://github.com/virchau13/tree-sitter-astro @ `213f6e6973d9` | MIT |
| grammar + queries `sql` (sql) | crates.io `tree-sitter-sequel` 0.3.11 | MIT |
| tool `biome` (biome), downloaded | https://github.com/biomejs/biome | MIT OR Apache-2.0 |
| font JetBrainsMono Nerd Font Mono (font-pack), downloaded | Nerd Fonts v3.5.1 | OFL-1.1 |
| font FiraCode Nerd Font Mono (font-pack), downloaded | Nerd Fonts v3.5.1 | OFL-1.1 |
| font Hack Nerd Font Mono (font-pack), downloaded | Nerd Fonts v3.5.1 | MIT (Hack) + Bitstream Vera License |
| theme colours (rose-pine) | rose-pine/palette | MIT |
| theme colours (nord) | nordtheme/nord | MIT |
| theme colours (dracula) | dracula/dracula-theme | MIT |
| theme colours (solarized) | Ethan Schoonover's Solarized | MIT |

The Vue injection query ends with two lines of Skink's own (plain `<script>` and `<style>`), MIT OR Apache-2.0.

The Swift grammar's WASM build adds ASCII `towlower`/`towupper` and turns an out-of-memory `exit` into a trap (scripts/build.py); the grammar is otherwise unchanged.
