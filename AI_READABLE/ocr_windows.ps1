param([Parameter(Mandatory=$true)][string]$Manifest)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime] | Out-Null
$asTask=([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethodDefinition -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1)
function Await($Operation,[Type]$ResultType) {
    $task=$asTask.MakeGenericMethod($ResultType).Invoke($null,@($Operation))
    $task.Wait()
    $task.Result
}
$engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) { throw 'No installed Windows OCR recognizer' }
$items=Get-Content -LiteralPath $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
$utf8=New-Object System.Text.UTF8Encoding($false)
$done=0
foreach($item in $items) {
    if (Test-Path -LiteralPath $item.result) { continue }
    $stream=$null; $bitmap=$null
    try {
        $file=Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($item.image)) ([Windows.Storage.StorageFile])
        $stream=Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $decoder=Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $transform=New-Object Windows.Graphics.Imaging.BitmapTransform
        $scale=[Math]::Min(1.0,2300.0/[Math]::Max($decoder.PixelWidth,$decoder.PixelHeight))
        $transform.ScaledWidth=[uint32][Math]::Max(1,[Math]::Round($decoder.PixelWidth*$scale))
        $transform.ScaledHeight=[uint32][Math]::Max(1,[Math]::Round($decoder.PixelHeight*$scale))
        $bitmap=Await ($decoder.GetSoftwareBitmapAsync([Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8,[Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied,$transform,[Windows.Graphics.Imaging.ExifOrientationMode]::IgnoreExifOrientation,[Windows.Graphics.Imaging.ColorManagementMode]::DoNotColorManage)) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $result=Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
        $lines=@($result.Lines | ForEach-Object {
            @{text=$_.Text; words=@($_.Words | ForEach-Object { @{text=$_.Text;x=$_.BoundingRect.X;y=$_.BoundingRect.Y;width=$_.BoundingRect.Width;height=$_.BoundingRect.Height} })}
        })
        $record=@{id=$item.id;status='ok';language=$engine.RecognizerLanguage.LanguageTag;width=$bitmap.PixelWidth;height=$bitmap.PixelHeight;text=$result.Text;lines=$lines;warning='Machine OCR; may contain recognition and reading-order errors; original native text is retained separately.'}
    } catch {
        $record=@{id=$item.id;status='error';error=$_.Exception.Message}
    } finally {
        if($null -ne $bitmap){$bitmap.Dispose()}
        if($null -ne $stream){$stream.Dispose()}
    }
    [System.IO.File]::WriteAllText($item.result,($record | ConvertTo-Json -Depth 12 -Compress),$utf8)
    $done++
    if($done % 20 -eq 0){Write-Output "OCR completed: $done"}
}
Write-Output "OCR batch finished: $done"
