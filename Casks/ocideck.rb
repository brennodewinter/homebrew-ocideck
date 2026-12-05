cask "ocideck" do
  version "0.7.24"
  sha256 "73342981117a240525a40a9102c972959b2d0729c92a420c7653108dd6c4599b"

  url "https://pawprint.vigilis.online/LibreKAT/Ocideck/releases/download/v0.7.24/ocideck-macos-0.7.24.zip"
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
