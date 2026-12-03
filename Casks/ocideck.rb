cask "ocideck" do
  version "0.7.22"
  sha256 "a1d6c539fee6fc2fca684534a080eb0a931c1d523f2367c3ff1317c7181d33ec"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.22/ocideck-macos-0.7.22.zip"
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
