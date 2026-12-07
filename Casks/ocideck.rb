cask "ocideck" do
  version "0.7.26"
  sha256 "fbdeaf65f700872e8b363c48f5b2f7874ec6f0524767388b8ba4658955620181"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.26/ocideck-macos-0.7.26.zip"
  name "OciDeck"
  desc "Open-source presentation app for decks, notes, and collaborative sessions"
  homepage "https://ocideck.librekat.nl"

  depends_on arch: :arm64

  app "OciDeck.app"

  # Zonder deze regel vervangt `brew upgrade` de bundel terwijl de app
  # draait. Dat levert half vervangen frameworks op en een app die pas bij
  # de volgende start met een dyld-fout stukloopt.
  uninstall quit: "com.dewinter.ocideck"
end
