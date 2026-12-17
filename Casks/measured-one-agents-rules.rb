cask "measured-one-agents-rules" do
  version "0.2.1"
  sha256 "9e89c2bcdb5011675dc783fb69f87bcf48e4be9ba8fa1cd1f2f76c224533cbb7"

  url "https://github.com/goldberg-consulting/measured.one.agents-rules/releases/download/v#{version}/measured-one-agents-rules-#{version}.vsix"
  name "measured.one Agents & Rules"
  container type: :naked
  desc "Cursor extension that installs shared agents, rules, and skills into any workspace"
  homepage "https://github.com/goldberg-consulting/measured.one.agents-rules"

  depends_on formula: "goldberg-consulting/tap/measured-one-agents-rules"

  artifact "measured-one-agents-rules-#{version}.vsix", target: "#{HOMEBREW_PREFIX}/share/measured-one-agents-rules/measured-one-agents-rules-#{version}.vsix"

  # Evaluate paths at install time, including when loading a cached cask.
  editors = [
    ["/opt/homebrew/bin/cursor", nil, ".cursor/extensions"],
    ["/usr/local/bin/cursor", nil, ".cursor/extensions"],
    [".local/bin/cursor", :home, ".cursor/extensions"],
    ["/opt/homebrew/bin/code", nil, ".vscode/extensions"],
    ["/usr/local/bin/code", nil, ".vscode/extensions"],
  ]

  editor_steps = lambda do |dsl, args, choices|
    path, base, extensions = choices.first
    dsl.if_path_exists(path, base:) do
      dsl.run path, base:, args:, writable_paths: [extensions], writable_base: :home, must_succeed: false
    end
    if choices.length > 1
      dsl.unless_path_exists(path, base:) { editor_steps.call(dsl, args, choices.drop(1)) }
    end
  end

  postflight_steps do
    vsix = "{{HOMEBREW_PREFIX}}/share/measured-one-agents-rules/measured-one-agents-rules-{{version}}.vsix"
    editor_steps.call(self, ["--install-extension", vsix, "--force"], editors)
  end

  uninstall_postflight_steps do
    editor_steps.call(self, ["--uninstall-extension", "measured-one.cursor-agents-installer"], editors)
  end

  caveats <<~EOS
    Check for measured.one Agents & Rules in Cursor or VS Code.
    If the editor CLI was unavailable or installation failed, use Extensions: Install from VSIX and select
      #{HOMEBREW_PREFIX}/share/measured-one-agents-rules/measured-one-agents-rules-#{version}.vsix

    CLI tools are also available:
      measured-one-agents-rules-install /path/to/project
      measured-one-agents-rules-install-all

    To complete setup:
      1. Reload Cursor (Cmd+Shift+P > Developer: Reload Window)
      2. Run "Cursor Agents: Install from Repository" from the command palette
  EOS
end
