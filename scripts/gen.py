#!/usr/bin/env python3
"""Write packages/<name>/ from the catalogue below: skink-package.toml,
highlight queries copied from each grammar's own sources, theme files,
third-party licence files and a NOTICE.

    scripts/gen.py            # all packages
    scripts/gen.py kotlin     # one

Grammar sources are crates from crates.io (the same versions Skink built in)
or a git repo at a pinned commit; scripts/fetch.py puts them in .cache/src.
Tool and font downloads are pinned by the SHA-256 GitHub publishes for each
release asset (gh api repos/OWNER/REPO/releases/tags/TAG).
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import source_dir  # noqa: E402

TARGETS = ["x86_64-linux", "aarch64-linux", "x86_64-macos", "aarch64-macos", "x86_64-windows"]


def crate(name, version, sub="", license="MIT"):
    return {"crate": name, "version": version, "sub": sub, "license": license}


def git(url, rev, license="MIT"):
    return {"git": url, "rev": rev, "sub": "", "license": license}


# ---- tools (pinned 2026-11-10 from GitHub's release asset digests) ----------

ZLS = {
    "name": "zls", "bin": "zls", "license": "MIT", "home": "https://github.com/zigtools/zls",
    "targets": {
        f"{a}-{o}": (f"https://github.com/zigtools/zls/releases/download/0.17.0/zls-{a}-{o}.{'zip' if o == 'windows' else 'tar.xz'}", h)
        for (a, o, h) in [
            ("x86_64", "linux", "dfa4514e1868803fdf2ae56832c88b9d400094d70ea6bb136b57bcc91af10258"),
            ("aarch64", "linux", "0d314f3cab30da770328e1b8c84ab89bb308e56dbc26a85ac82429ff02b44873"),
            ("x86_64", "macos", "0801481ebf0027620db6729968c069401c7b80f376d35f9f91f480d72c393523"),
            ("aarch64", "macos", "2e451358b4f7e2d4b1fccb65db177dbb321c5a98e95f67e09aa72d6ecfb39d20"),
            ("x86_64", "windows", "b0e557b13032322f530a818ea4eb899a51a2e738808397a8cf3868fd56b73972"),
        ]
    },
}
LUALS_URL = "https://github.com/LuaLS/lua-language-server/releases/download/3.19.2/lua-language-server-3.19.2-"
LUALS = {
    "name": "lua-language-server", "bin": "bin/lua-language-server", "license": "MIT",
    "home": "https://github.com/LuaLS/lua-language-server",
    "targets": {
        "x86_64-linux": (LUALS_URL + "linux-x64.tar.gz", "93ad326b10f6c00911dd8c450fa098332dbd8f9f45d1052f5636a2d54479b947"),
        "aarch64-linux": (LUALS_URL + "linux-arm64.tar.gz", "17b8e401a874440adeb649e5024c364f2bb9d15156c74a40e56d1ae9a1b2e4f2"),
        "x86_64-macos": (LUALS_URL + "darwin-x64.tar.gz", "6f2174ece5ec63bcd9d5b22b2c902445c1cd9045fafe48c62602448ebf4c09cc"),
        "aarch64-macos": (LUALS_URL + "darwin-arm64.tar.gz", "79149584320a23bd5fcd5bc31f47a1975acd8a4560a0e89036bb1016fa61687f"),
        "x86_64-windows": (LUALS_URL + "win32-x64.zip", "4a3dc851b3b31e7b75a23f645d1ba4a2137579a55f5fa4edbb17a3e2a6254044"),
    },
}
CLANGD_URL = "https://github.com/clangd/clangd/releases/download/23.1.0/clangd-"
CLANGD = {
    "name": "clangd", "bin": "clangd_23.1.0/bin/clangd", "license": "Apache-2.0 WITH LLVM-exception",
    "home": "https://github.com/clangd/clangd",
    # clangd publishes x86_64 Linux and Windows builds and one macOS build.
    "targets": {
        "x86_64-linux": (CLANGD_URL + "linux-23.1.0.zip", "e53b1a96196095faedb7642cf64964f7fb9ad4a0c1f00dd2c172a3d9dcbafdfd"),
        "x86_64-macos": (CLANGD_URL + "mac-23.1.0.zip", "1082e6638223b785ca2daf0939f13afcd0bb95c84ee9a4bbaff4745365159253"),
        "aarch64-macos": (CLANGD_URL + "mac-23.1.0.zip", "1082e6638223b785ca2daf0939f13afcd0bb95c84ee9a4bbaff4745365159253"),
        "x86_64-windows": (CLANGD_URL + "windows-23.1.0.zip", "23412a240756a162e7b98a282f36aa2a23a88db5ce16a0cbc4fef7253768c810"),
    },
}
ELIXIR_LS_ZIP = ("https://github.com/elixir-lsp/elixir-ls/releases/download/v0.31.1/elixir-ls-v0.31.1.zip",
                 "bac08322ea3698157eb2373bb5b65e38c15df9dd41e1c06f142f874367fa472f")
ELIXIR_LS = {
    "name": "elixir-ls", "bin": "language_server.sh", "license": "Apache-2.0",
    "home": "https://github.com/elixir-lsp/elixir-ls",
    # Scripts that need Elixir installed; the same zip everywhere.
    "targets": {t: ELIXIR_LS_ZIP for t in TARGETS},
    "bin_windows": "language_server.bat",
}

BIOME_URL = "https://github.com/biomejs/biome/releases/download/%40biomejs%2Fbiome%402.6.10/biome-"
BIOME = {
    # Bare executables, not archives (Skink moves a non-archive in as `bin`).
    # Linux uses the static musl builds: no glibc version to match.
    "name": "biome", "bin": "biome", "license": "MIT OR Apache-2.0", "home": "https://github.com/biomejs/biome",
    "targets": {
        "x86_64-linux": (BIOME_URL + "linux-x64-musl", "560c8abd9d0d3de7f38ec43dc22e34fce94201ff8fc8bde4ba62d6d599afee1c"),
        "aarch64-linux": (BIOME_URL + "linux-arm64-musl", "a68bcddffa701c1ef6f2fb745aff09b4c9a6dfd2147aff22ed0e702c8bf1fedf"),
        "x86_64-macos": (BIOME_URL + "darwin-x64", "9c30ff311ce77153e89357f8149fcdaf8241290269f727250a08a334e94d4fdc"),
        "aarch64-macos": (BIOME_URL + "darwin-arm64", "2021b7210f3c6325b815ad53b2dbc6a51cad3938780968b938e992039abe24a4"),
        "x86_64-windows": (BIOME_URL + "win32-x64.exe", "446814a3b7984c30b6dd97691ce5be77656f1971ca682d3d8c367d0ea09a95ff"),
    },
}

NERD = "https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1/"

def beside(name, cmd, exts, init=None):
    """An [[lsp]] that runs next to each language's own server (no root markers)."""
    return (name, cmd, exts, [], True, init or {})

# Vue and Astro servers refuse to start without a TypeScript to load: the
# project's own (Skink replaces ${root}).
TSDK = {"typescript": {"tsdk": "${root}/node_modules/typescript/lib"}}


# ---- packages ----------------------------------------------------------------
# grammars: (name, source, highlights files (concatenated), injections or None,
#            extensions, file names, aliases)

PACKAGES = {
    # Moved out of the default build in Skink 0.10.
    "dart": {
        "description": "Dart: grammar (the Dart SDK's language server starts when installed)",
        "grammars": [("dart", crate("tree-sitter-dart", "0.3.0"), ["queries/highlights.scm"], None, ["dart"], [], [])],
    },
    "zig": {
        "description": "Zig: grammar and the zls language server",
        "grammars": [("zig", crate("tree-sitter-zig", "1.1.2"), ["queries/highlights.scm"], None, ["zig", "zon"], [], [])],
        "tools": [ZLS],
        "lsp": [("zig", ["zls"], ["zig", "zon"], ["build.zig", "build.zig.zon"])],
    },
    "lua": {
        "description": "Lua: grammar and lua-language-server",
        "grammars": [("lua", crate("tree-sitter-lua", "0.5.0"), ["queries/highlights.scm"], "queries/injections.scm", ["lua"], [".luacheckrc"], [])],
        "tools": [LUALS],
        "lsp": [("lua", ["lua-language-server"], ["lua"], [".luarc.json", ".luarc.jsonc", ".stylua.toml"])],
    },
    "css": {
        "description": "CSS, SCSS and Less: grammars, and vscode-css-language-server (npm i -g vscode-langservers-extracted) when installed",
        "grammars": [
            ("css", crate("tree-sitter-css", "0.25.0"), ["queries/highlights.scm"], None, ["css"], [], []),
            ("scss", crate("tree-sitter-scss", "1.0.0"), ["queries/highlights.scm"], None, ["scss"], [], []),
            ("less", crate("tree-sitter-less", "1.0.0"), ["queries/highlights.scm"], None, ["less"], [], []),
        ],
        # One entry per language: the server parses by languageId, and Skink
        # sends a language's id for every extension it lists.
        "lsp": [(lang, ["vscode-css-language-server", "--stdio"], [lang], ["package.json"]) for lang in ["css", "scss", "less"]],
    },
    "html": {
        "description": "HTML: grammar (with <script> and <style>), and vscode-html-language-server (npm i -g vscode-langservers-extracted) when installed",
        "grammars": [("html", crate("tree-sitter-html", "0.23.2"), ["queries/highlights.scm"], "queries/injections.scm", ["html", "htm", "xhtml"], [], [])],
        "lsp": [("html", ["vscode-html-language-server", "--stdio"], ["html", "htm", "xhtml"], ["package.json"])],
    },
    "make": {
        "description": "Makefiles: grammar",
        "grammars": [("make", crate("tree-sitter-make", "1.1.1"), ["queries/highlights.scm"], None, ["mk", "mak", "make"], ["Makefile", "makefile", "GNUmakefile"], ["makefile"])],
    },
    "ini": {
        "description": "INI and git config files: grammar",
        "grammars": [("ini", crate("tree-sitter-ini", "1.4.0", license="Apache-2.0"), ["queries/highlights.scm"], None, ["ini", "cfg", "editorconfig"], [".editorconfig", ".gitconfig", ".npmrc", ".gitmodules"], [])],
    },
    "diff": {
        "description": "Diffs and patches: grammar",
        "grammars": [("diff", crate("tree-sitter-diff", "0.1.0"), ["queries/highlights.scm"], None, ["diff", "patch"], [], ["patch"])],
    },
    "xml": {
        "description": "XML and SVG: grammar",
        "grammars": [("xml", crate("tree-sitter-xml", "0.7.0", sub="xml"), ["queries/xml/highlights.scm"], None, ["xml", "xsd", "xsl", "xslt", "svg", "plist", "csproj", "fsproj", "vcxproj"], [], ["svg"])],
    },
    # Language kits.
    "kotlin": {
        "description": "Kotlin: grammar, and kotlin-language-server when installed",
        "grammars": [("kotlin", git("https://github.com/fwcd/tree-sitter-kotlin", "d6af96d2e23ef0a8ff5ab512864378cf08fba311"), ["queries/highlights.scm"], None, ["kt", "kts"], [], ["kt"])],
        "lsp": [("kotlin", ["kotlin-language-server"], ["kt", "kts"], ["settings.gradle.kts", "settings.gradle", "build.gradle.kts", "build.gradle", "pom.xml"])],
    },
    "java": {
        "description": "Java: grammar, and Eclipse JDT LS (jdtls) when installed",
        "grammars": [("java", crate("tree-sitter-java", "0.23.5"), ["queries/highlights.scm"], None, ["java"], [], [])],
        "lsp": [("java", ["jdtls"], ["java"], ["pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", ".project"])],
    },
    "cpp": {
        "description": "C and C++: grammars and clangd",
        "grammars": [
            ("c", crate("tree-sitter-c", "0.24.2"), ["queries/highlights.scm"], None, ["c"], [], []),
            # The C++ query adds to the C one, as in Skink. Headers (.h) parse
            # as C++, as clangd reads them.
            ("cpp", crate("tree-sitter-cpp", "0.23.4"), ["@c:queries/highlights.scm", "queries/highlights.scm"], None, ["cpp", "cc", "cxx", "hpp", "hh", "hxx", "ipp", "inl", "tpp", "h"], [], ["c++"]),
        ],
        "tools": [CLANGD],
        # No CMakeLists.txt: every CMake subdirectory has one, and each
        # root starts (and indexes) its own clangd.
        "lsp": [("cpp", ["clangd"], ["c", "h", "cpp", "cc", "cxx", "hpp", "hh", "hxx", "ipp", "inl", "tpp"], ["compile_commands.json", "compile_flags.txt", ".clangd"])],
        "version": "0.2.1",
    },
    "csharp": {
        "description": "C#: grammar, and csharp-ls (dotnet tool install -g csharp-ls) when installed",
        "grammars": [("c_sharp", crate("tree-sitter-c-sharp", "0.23.5"), ["queries/highlights.scm"], None, ["cs", "csx"], [], ["csharp", "cs"])],
        "lsp": [("csharp", ["csharp-ls"], ["cs", "csx"], [])],
    },
    "ruby": {
        "description": "Ruby: grammar, and ruby-lsp when installed",
        "grammars": [("ruby", crate("tree-sitter-ruby", "0.23.1"), ["queries/highlights.scm"], None, ["rb", "rake", "gemspec", "ru"], ["Rakefile", "Gemfile", "Guardfile", "Vagrantfile"], ["rb"])],
        "lsp": [("ruby", ["ruby-lsp"], ["rb", "rake", "gemspec", "ru"], ["Gemfile"])],
    },
    "php": {
        "description": "PHP: grammar, and phpactor when installed",
        "grammars": [("php", crate("tree-sitter-php", "0.25.1", sub="php"), ["queries/highlights.scm"], "queries/injections.scm", ["php", "phtml"], [], [])],
        "lsp": [("php", ["phpactor", "language-server"], ["php", "phtml"], ["composer.json"])],
    },
    "swift": {
        "description": "Swift: grammar, and sourcekit-lsp (ships with Swift)",
        "grammars": [("swift", crate("tree-sitter-swift", "0.7.4"), ["queries/highlights.scm"], None, ["swift"], [], [])],
        "lsp": [("swift", ["sourcekit-lsp"], ["swift"], ["Package.swift"])],
    },
    "elixir": {
        "description": "Elixir: grammar and elixir-ls (needs Elixir installed)",
        "grammars": [("elixir", crate("tree-sitter-elixir", "0.3.5", license="Apache-2.0"), ["queries/highlights.scm"], None, ["ex", "exs"], ["mix.lock"], ["ex"])],
        "tools": [ELIXIR_LS],
        "lsp": [("elixir", ["elixir-ls"], ["ex", "exs"], ["mix.exs"])],
    },
    "haskell": {
        "description": "Haskell: grammar, and haskell-language-server when installed",
        "grammars": [("haskell", crate("tree-sitter-haskell", "0.24.1"), ["queries/highlights.scm"], None, ["hs"], [], ["hs"])],
        "lsp": [("haskell", ["haskell-language-server-wrapper", "--lsp"], ["hs"], ["stack.yaml", "cabal.project", "hie.yaml"])],
    },
    "scala": {
        "description": "Scala: grammar, and Metals when installed",
        "grammars": [("scala", crate("tree-sitter-scala", "0.26.9"), ["queries/highlights.scm"], None, ["scala", "sc", "sbt"], [], [])],
        "lsp": [("scala", ["metals"], ["scala", "sc", "sbt"], ["build.sbt", "build.sc", "build.mill"])],
    },
    "nix": {
        "description": "Nix: grammar, and nil when installed",
        "grammars": [("nix", crate("tree-sitter-nix", "0.3.0"), ["queries/highlights.scm"], None, ["nix"], [], [])],
        "lsp": [("nix", ["nil"], ["nix"], ["flake.nix"])],
    },
    "svelte": {
        "description": "Svelte: grammar, and svelte-language-server when installed",
        "grammars": [("svelte", crate("tree-sitter-svelte-ng", "1.0.2"), ["queries/highlights.scm"], "queries/injections.scm", ["svelte"], [], [])],
        "lsp": [("svelte", ["svelteserver", "--stdio"], ["svelte"], ["svelte.config.js", "package.json"])],
    },
    "vue": {
        "description": "Vue: grammar, @vue/language-server and typescript-language-server for types (npm i -g @vue/language-server typescript-language-server typescript) when installed",
        # The upstream vue queries inherit html_tags (concatenated here). Its
        # html_tags injections are left out: they lean on Neovim-only
        # predicates (#lua-match?, #offset!) that would inject JavaScript
        # into every attribute; ADDITIONS covers plain <script> and <style>.
        "grammars": [("vue", git("https://github.com/tree-sitter-grammars/tree-sitter-vue", "ce8011a414fdf8091f4e4071752efc376f4afb08"),
                      ["queries/html_tags/highlights.scm", "queries/vue/highlights.scm"], ["queries/vue/injections.scm"], ["vue"], [], [])],
        "lsp": [("vue", ["vue-language-server", "--stdio"], ["vue"], ["package.json"], False, TSDK),
                # Type checking: Vue's server leaves it to TypeScript with the
                # Vue plugin, which Skink (1.3.0+) runs beside it and connects
                # to it (tsserver requests). ${package:...} is the npm package
                # folder of a command, where the plugin is installed.
                beside("vue-typescript", ["typescript-language-server", "--stdio"], ["vue"],
                       {"plugins": [{"name": "@vue/typescript-plugin",
                                     "location": "${package:vue-language-server}",
                                     "languages": ["vue"]}]})],
        "version": "0.2.1",
    },
    "astro": {
        "description": "Astro: grammar, and @astrojs/language-server (npm i -g @astrojs/language-server) when installed",
        "grammars": [("astro", git("https://github.com/virchau13/tree-sitter-astro", "213f6e6973d9b456c6e50e86f19f66877e7ef0ee"),
                      ["queries/highlights.scm"], "queries/injections.scm", ["astro"], [], [])],
        "lsp": [("astro", ["astro-ls", "--stdio"], ["astro"], ["astro.config.mjs", "astro.config.ts", "astro.config.js", "package.json"], False, TSDK)],
        "version": "0.2.1",
    },
    # Servers beside the language's own (beside = true): one process per
    # root, joined to every language that owns one of the extensions.
    "tailwind": {
        "description": "Tailwind CSS: tailwindcss-language-server (npm i -g @tailwindcss/language-server) when installed",
        "lsp": [beside("tailwind", ["tailwindcss-language-server", "--stdio"],
                       ["html", "htm", "css", "scss", "less", "js", "jsx", "ts", "tsx", "vue", "svelte", "astro", "mdx"])],
    },
    "emmet": {
        "description": "Emmet abbreviations: emmet-language-server (npm i -g @olrtg/emmet-language-server) when installed",
        "lsp": [beside("emmet", ["emmet-language-server", "--stdio"],
                       ["html", "htm", "css", "scss", "less", "jsx", "tsx", "vue", "svelte", "astro"])],
    },
    "biome": {
        "description": "Biome: formatter and linter for JavaScript, TypeScript, JSON and CSS",
        "tools": [BIOME],
        "lsp": [beside("biome", ["biome", "lsp-proxy"], ["js", "jsx", "mjs", "cjs", "ts", "tsx", "mts", "cts", "json", "jsonc", "css"])],
    },
    "sql": {
        "description": "SQL: grammar",
        "grammars": [("sql", crate("tree-sitter-sequel", "0.3.11"), ["queries/highlights.scm"], None, ["sql"], [], [])],
    },
    # Fonts: downloaded from the Nerd Fonts release (not stored here).
    "font-pack": {
        "description": "JetBrainsMono, FiraCode and Hack Nerd Fonts (Mono variants)",
        "fonts": [
            ("JetBrainsMono Nerd Font Mono", NERD + "JetBrainsMono.tar.xz", "04d5e8f903693f9dd13e16f867e994834e681eb3c72c0d337a770dcda09010cf",
             ["JetBrainsMonoNerdFontMono-Regular.ttf", "JetBrainsMonoNerdFontMono-Bold.ttf", "JetBrainsMonoNerdFontMono-Italic.ttf", "JetBrainsMonoNerdFontMono-BoldItalic.ttf"], "OFL-1.1"),
            ("FiraCode Nerd Font Mono", NERD + "FiraCode.tar.xz", "68e3bd6164864b8b514605bc34e3a87ac401c8c48682fcce6478c70263340207",
             ["FiraCodeNerdFontMono-Regular.ttf", "FiraCodeNerdFontMono-Bold.ttf"], "OFL-1.1"),
            ("Hack Nerd Font Mono", NERD + "Hack.tar.xz", "cdd389472e10e2261520140ff1b382b4f8a226af5fd0b2735b975d31151d9c3c",
             ["HackNerdFontMono-Regular.ttf", "HackNerdFontMono-Bold.ttf", "HackNerdFontMono-Italic.ttf", "HackNerdFontMono-BoldItalic.ttf"], "MIT (Hack) + Bitstream Vera License"),
        ],
    },
    # Themes: colour values only, from MIT-licensed palettes.
    "rose-pine": {"description": "Rosé Pine themes (main, moon, dawn)", "themes": "rose-pine"},
    "nord": {"description": "Nord theme", "themes": "nord"},
    "dracula": {"description": "Dracula theme", "themes": "dracula"},
    "solarized": {"description": "Solarized dark and light themes", "themes": "solarized"},
}

VERSION = "0.2.0"

# Query lines of our own (MIT OR Apache-2.0), appended to a grammar's copied
# query: (grammar, query file) -> text.
ADDITIONS = {
    ("vue", "injections.scm"): """
; Skink addition: <script> and <style> without lang (html_tags in upstream).
((script_element (raw_text) @injection.content) (#set! injection.language "javascript"))
((style_element (raw_text) @injection.content) (#set! injection.language "css"))
""",
}


def theme(name, appearance, c, source):
    """A Skink theme file from a palette: c maps Skink colour keys to hex."""
    body = {"name": name, "appearance": appearance, "colors": c}
    return f"// Palette: {source}; colour values only.\n" + json.dumps(body, indent=2, ensure_ascii=False) + "\n"


def rose_pine(base, surface, overlay, muted, subtle, text, love, gold, rose, pine, foam, iris, hl_low, hl_med, hl_high):
    return {"bg": base, "bg_dark": surface, "bg_hl": hl_low, "bg_sel": hl_med, "bg_popup": surface,
            "fg": text, "fg_dim": subtle, "comment": muted, "line_nr": hl_high, "guide": overlay,
            "blue": pine, "cyan": foam, "green": pine, "orange": rose, "purple": iris, "red": love,
            "yellow": gold, "teal": foam, "type": foam, "operator": subtle, "punct": subtle}


THEMES = {
    "rose-pine": [
        ("rose-pine", "Rosé Pine", "dark", rose_pine("#191724", "#1f1d2e", "#26233a", "#6e6a86", "#908caa", "#e0def4", "#eb6f92", "#f6c177", "#ebbcba", "#31748f", "#9ccfd8", "#c4a7e7", "#21202e", "#403d52", "#524f67")),
        ("rose-pine-moon", "Rosé Pine Moon", "dark", rose_pine("#232136", "#2a273f", "#393552", "#6e6a86", "#908caa", "#e0def4", "#eb6f92", "#f6c177", "#ea9a97", "#3e8fb0", "#9ccfd8", "#c4a7e7", "#2a283e", "#44415a", "#56526e")),
        ("rose-pine-dawn", "Rosé Pine Dawn", "light", rose_pine("#faf4ed", "#fffaf3", "#f2e9e1", "#9893a5", "#797593", "#575279", "#b4637a", "#ea9d34", "#d7827e", "#286983", "#56949f", "#907aa9", "#f4ede8", "#dfdad9", "#cecacd")),
    ],
    "nord": [
        ("nord", "Nord", "dark", {"bg": "#2e3440", "bg_dark": "#272c36", "bg_hl": "#3b4252", "bg_sel": "#434c5e", "bg_popup": "#3b4252",
                                  "fg": "#d8dee9", "fg_dim": "#e5e9f0", "comment": "#616e88", "line_nr": "#4c566a", "guide": "#3b4252",
                                  "blue": "#81a1c1", "cyan": "#88c0d0", "green": "#a3be8c", "orange": "#d08770", "purple": "#b48ead",
                                  "red": "#bf616a", "yellow": "#ebcb8b", "teal": "#8fbcbb", "type": "#8fbcbb", "operator": "#81a1c1", "punct": "#eceff4"}),
    ],
    "dracula": [
        ("dracula", "Dracula", "dark", {"bg": "#282a36", "bg_dark": "#21222c", "bg_hl": "#343746", "bg_sel": "#44475a", "bg_popup": "#21222c",
                                        "fg": "#f8f8f2", "fg_dim": "#e0e0da", "comment": "#6272a4", "line_nr": "#6272a4", "guide": "#343746",
                                        "blue": "#bd93f9", "cyan": "#8be9fd", "green": "#50fa7b", "orange": "#ffb86c", "purple": "#ff79c6",
                                        "red": "#ff5555", "yellow": "#f1fa8c", "teal": "#8be9fd", "type": "#8be9fd", "operator": "#ff79c6", "punct": "#f8f8f2"}),
    ],
    "solarized": [
        ("solarized-dark", "Solarized Dark", "dark", {"bg": "#002b36", "bg_dark": "#00212b", "bg_hl": "#073642", "bg_sel": "#094352", "bg_popup": "#073642",
                                                      "fg": "#839496", "fg_dim": "#93a1a1", "comment": "#586e75", "line_nr": "#586e75", "guide": "#073642",
                                                      "blue": "#268bd2", "cyan": "#2aa198", "green": "#859900", "orange": "#cb4b16", "purple": "#6c71c4",
                                                      "red": "#dc322f", "yellow": "#b58900", "teal": "#2aa198", "type": "#b58900", "operator": "#859900", "punct": "#93a1a1"}),
        ("solarized-light", "Solarized Light", "light", {"bg": "#fdf6e3", "bg_dark": "#eee8d5", "bg_hl": "#eee8d5", "bg_sel": "#e4ddc8", "bg_popup": "#eee8d5",
                                                         "fg": "#657b83", "fg_dim": "#586e75", "comment": "#93a1a1", "line_nr": "#93a1a1", "guide": "#eee8d5",
                                                         "blue": "#268bd2", "cyan": "#2aa198", "green": "#859900", "orange": "#cb4b16", "purple": "#6c71c4",
                                                         "red": "#dc322f", "yellow": "#b58900", "teal": "#2aa198", "type": "#b58900", "operator": "#859900", "punct": "#586e75"}),
    ],
}
THEME_SOURCES = {
    "rose-pine": "rose-pine/palette (MIT)",
    "nord": "nordtheme/nord (MIT)",
    "dracula": "dracula/dracula-theme (MIT)",
    "solarized": "Ethan Schoonover's Solarized (MIT)",
}


def q(s):
    return json.dumps(s, ensure_ascii=False)


def tv(v):
    """A TOML value: inline tables, arrays, strings and booleans."""
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {tv(x)}" for k, x in v.items()) + " }"
    if isinstance(v, list):
        return "[" + ", ".join(tv(x) for x in v) + "]"
    if isinstance(v, bool):
        return "true" if v else "false"
    return q(v)

def arr(xs):
    return "[" + ", ".join(q(x) for x in xs) + "]"


def gen(name):
    spec = PACKAGES[name]
    out = ROOT / "packages" / name
    if out.exists():
        # Keep built grammars; everything else is regenerated.
        for p in out.iterdir():
            if p.name != "grammars":
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    licenses = set()
    notice = [f"{name}: third-party parts", ""]
    toml = [
        "[package]",
        f"name = {q(name)}",
        f"version = {q(spec.get('version', VERSION))}",
        f"description = {q(spec['description'])}",
        'license = "MIT OR Apache-2.0"',
        "",
    ]
    for (g, src, highs, inj, exts, files, aliases) in spec.get("grammars", []):
        sdir = source_dir(src)
        qdir = out / "queries" / g
        qdir.mkdir(parents=True, exist_ok=True)
        def concat(files):
            parts = []
            for h in [files] if isinstance(files, str) else files:
                base = sdir
                if h.startswith("@"):
                    # Another grammar of this package: @c:queries/highlights.scm
                    other, h = h[1:].split(":", 1)
                    other_src = next(s for (n, s, *_rest) in spec["grammars"] if n == other)
                    base = source_dir(other_src)
                parts.append((base / h).read_text())
            return "\n".join(parts)

        for (query, sources) in [("highlights.scm", highs), ("injections.scm", inj)]:
            if sources:
                (qdir / query).write_text(concat(sources) + ADDITIONS.get((g, query), ""))
        where = src.get("crate") and f"crates.io {src['crate']} {src['version']}" or f"{src['git']} @ {src['rev'][:12]}"
        notice.append(f"- grammar {g} (grammars/{g}.wasm, built from source) and queries/{g}/: {where}, {src['license']}")
        third = out / "third_party"
        third.mkdir(exist_ok=True)
        for lic in sorted(sdir.glob("LICENSE*")) + sorted(sdir.glob("COPYING*")):
            shutil.copy(lic, third / f"{g}-{lic.name}")
        if any(k[0] == g for k in ADDITIONS):
            notice.append(f"  queries/{g}/ ends with a few lines of Skink's own (marked; MIT OR Apache-2.0).")
        if g == "swift":
            notice.append("  The WASM build adds ASCII towlower/towupper to scanner.c and turns its out-of-memory exit into a trap (tree-sitter's WASM libc lacks them); see scripts/build.py.")
        licenses.add(src["license"])
        toml += [
            "[[grammar]]",
            f"name = {q(g)}",
            f'wasm = "grammars/{g}.wasm"',
            f'highlights = "queries/{g}/highlights.scm"',
        ]
        if inj:
            toml.append(f'injections = "queries/{g}/injections.scm"')
        toml.append(f"extensions = {arr(exts)}")
        if files:
            toml.append(f"file-names = {arr(files)}")
        if aliases:
            toml.append(f"aliases = {arr(aliases)}")
        toml.append("")
        # Where the grammar comes from, for scripts/build.py.
        (out / "grammars").mkdir(exist_ok=True)
    if spec.get("grammars"):
        (out / "sources.json").write_text(json.dumps({g: s for (g, s, *_r) in spec["grammars"]}, indent=2) + "\n")
    for (lang, cmd, exts, roots, *rest) in spec.get("lsp", []):
        is_beside = bool(rest and rest[0])
        init = rest[1] if len(rest) > 1 else {}
        toml += ["[[lsp]]", f"language = {q(lang)}", f"command = {arr(cmd)}", f"extensions = {arr(exts)}"]
        if is_beside:
            toml.append("beside = true")
        if roots:
            toml.append(f"root-markers = {arr(roots)}")
        if init:
            toml.append("[lsp.init]")
            toml += [f"{k} = {tv(v)}" for k, v in init.items()]
        toml.append("")
    for t in spec.get("tools", []):
        notice.append(f"- tool {t['name']}: downloaded at install time from {t['home']} ({t['license']}), not stored here")
        toml += ["[[tool]]", f"name = {q(t['name'])}", f"bin = {q(t['bin'])}", "[tool.targets]"]
        for target, (url, sha) in t["targets"].items():
            extra = ""
            if target.endswith("windows") and t.get("bin_windows"):
                extra = f", bin = {q(t['bin_windows'])}"
            toml.append(f'{q(target)} = {{ url = {q(url)}, sha256 = {q(sha)}{extra} }}')
        toml.append("")
    for (fname, url, sha, files, lic) in spec.get("fonts", []):
        notice.append(f"- font {fname}: downloaded at install time from the Nerd Fonts release ({lic}; Nerd Fonts patcher MIT), not stored here")
        toml += ["[[font]]", f"name = {q(fname)}", f"url = {q(url)}", f"sha256 = {q(sha)}", f"files = {arr(files)}", ""]
    if "themes" in spec:
        key = spec["themes"]
        (out / "themes").mkdir()
        for (file, title, appearance, colors) in THEMES[key]:
            (out / "themes" / f"{file}.json").write_text(theme(title, appearance, colors, THEME_SOURCES[key]))
            toml += ["[[theme]]", f'path = "themes/{file}.json"', ""]
        notice.append(f"- themes/: colour values from {THEME_SOURCES[key]}")
    (out / "skink-package.toml").write_text("\n".join(toml).rstrip() + "\n")
    notice += ["", "The package itself (manifest, scripts, theme files) is MIT OR Apache-2.0."]
    (out / "NOTICE").write_text("\n".join(notice) + "\n")


def main():
    names = sys.argv[1:] or list(PACKAGES)
    for n in names:
        gen(n)
        print("generated", n)


if __name__ == "__main__":
    main()
