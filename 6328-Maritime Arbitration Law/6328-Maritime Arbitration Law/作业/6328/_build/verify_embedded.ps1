$ErrorActionPreference='Stop'
$deckRoot='D:\Desktop\6328'
$pptApp=$null
$deck=$null
try {
    $pptApp=New-Object -ComObject PowerPoint.Application
    $pptApp.DisplayAlerts=1
    $deck=$pptApp.Presentations.Open((Join-Path $deckRoot 'Group16_CSH_Enforcement_Process.pptx'),-1,0,0)
    $fonts=@()
    foreach($f in $deck.Fonts) { $fonts += [PSCustomObject]@{Name=$f.Name;Embedded=$f.Embedded;Embeddable=$f.Embeddable} }
    $fonts | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $deckRoot '_build\verified_embedded_fonts.json') -Encoding utf8
    # Do not register any external fonts: render from the PPTX's own resources.
    $deck.SaveAs((Join-Path $deckRoot 'Group16_CSH_Slides_Review.pdf'),32,0)
    foreach($s in $deck.Slides) {
        $s.Export((Join-Path $deckRoot ('_build\rendered\slide_{0:D2}.png' -f $s.SlideIndex)),'PNG',1600,900)
    }
    'Embedded-font verification and PDF export complete.'
} finally {
    if($null -ne $deck) { $deck.Close() }
    if($null -ne $pptApp) { $pptApp.Quit() }
}
