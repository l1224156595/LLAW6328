$ErrorActionPreference = 'Stop'
$deckRoot = 'D:\Desktop\6328'
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class DeckFontLoader {
  [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] public static extern int AddFontResourceW(string p);
  [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] public static extern bool RemoveFontResourceW(string p);
  [DllImport("user32.dll", SetLastError=true)] public static extern IntPtr SendMessageTimeout(IntPtr hWnd,uint msg,UIntPtr wParam,IntPtr lParam,uint flags,uint timeout,out UIntPtr result);
}
'@
$deckFonts = @('Urbanist-ExtraBold.ttf','OpenSans-Regular.ttf','OpenSans-Bold.ttf')
foreach ($deckFont in $deckFonts) {
    $fontPath = Join-Path $deckRoot ('_build\fonts\' + $deckFont)
    $loaded = [DeckFontLoader]::AddFontResourceW($fontPath)
    if ($loaded -lt 1) { throw "Could not load font: $fontPath" }
}
$fontResult = [UIntPtr]::Zero
[DeckFontLoader]::SendMessageTimeout([IntPtr]0xffff,0x001D,[UIntPtr]::Zero,[IntPtr]::Zero,2,1000,[ref]$fontResult) | Out-Null
$pptApp = $null
$deck = $null
try {
    $pptApp = New-Object -ComObject PowerPoint.Application
    $pptApp.DisplayAlerts = 1
    $deckPath = Join-Path $deckRoot 'Group16_CSH_Enforcement_Process.pptx'
    $deck = $pptApp.Presentations.Open($deckPath,0,0,0)
    $fontDetails = @()
    foreach ($deckFontObject in $deck.Fonts) {
        $fontDetails += [PSCustomObject]@{Name=$deckFontObject.Name; Embeddable=$deckFontObject.Embeddable; Embedded=$deckFontObject.Embedded}
    }
    $fontDetails | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $deckRoot '_build\font_status.json') -Encoding utf8
    $deck.SaveAs($deckPath,24,-1)
    $pdfPath = Join-Path $deckRoot 'Group16_CSH_Slides_Review.pdf'
    $deck.SaveAs($pdfPath,32,0)
    $renderPath = Join-Path $deckRoot '_build\rendered'
    New-Item -ItemType Directory -Force -Path $renderPath | Out-Null
    foreach ($deckSlide in $deck.Slides) {
        $slideName = 'slide_{0:D2}.png' -f $deckSlide.SlideIndex
        $deckSlide.Export((Join-Path $renderPath $slideName),'PNG',1600,900)
    }
    $findings = @()
    foreach ($deckSlide in $deck.Slides) {
        foreach ($deckShape in $deckSlide.Shapes) {
            if ($deckShape.HasTextFrame -eq -1 -and $deckShape.TextFrame.HasText -eq -1) {
                $frame = $deckShape.TextFrame2
                $findings += [PSCustomObject]@{
                    Slide = $deckSlide.SlideIndex
                    Name = $deckShape.Name
                    Text = $frame.TextRange.Text
                    Height = [math]::Round($deckShape.Height,2)
                    BoundHeight = [math]::Round($frame.TextRange.BoundHeight,2)
                    Width = [math]::Round($deckShape.Width,2)
                    BoundWidth = [math]::Round($frame.TextRange.BoundWidth,2)
                }
            }
        }
    }
    $findings | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $deckRoot '_build\powerpoint_bounds.json') -Encoding utf8
    'PowerPoint: saved with embedded fonts; exported 8-page PDF and PNGs.'
} finally {
    if ($null -ne $deck) { $deck.Close() }
    if ($null -ne $pptApp) { $pptApp.Quit() }
    foreach ($deckFont in $deckFonts) {
        [DeckFontLoader]::RemoveFontResourceW((Join-Path $deckRoot ('_build\fonts\' + $deckFont))) | Out-Null
    }
}
