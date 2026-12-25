cask "find-yoshi-it" do
  version "0.1.5"
  sha256 "e85a064e31b06b0b6e5e3ff4ed5692c5d53ca4b7c3a3f63e76368c9472563e69"

  url "https://github.com/goldberg-consulting/measured.one.trove/releases/download/v#{version}/Find-Yoshi-IT-v#{version}-macOS-arm64.zip"
  name "Find Yoshi IT"
  desc "Local document search and app launcher with offline NAS indexing"
  homepage "https://github.com/goldberg-consulting/measured.one.trove"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Find Yoshi IT.app"

  uninstall quit: "local.findanything.mac"

  # Deliberately preserve the expensive index, change journal, and preferences.
  # No zap stanza: uninstalling the app must not discard the library.
  caveats <<~EOS
    This app is ad-hoc signed and not notarized. If macOS blocks the first launch,
    review and approve it in System Settings > Privacy & Security.
    Your existing index in ~/Library/Application Support/FindAnything is retained.
  EOS
end
