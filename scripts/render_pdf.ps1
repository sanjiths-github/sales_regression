# Windows-native PDF rasterization for visual review, without additional packages.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime] | Out-Null
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1)
function Await-Result($operation, $type) {
    $task = $asTask.MakeGenericMethod($type).Invoke($null, @($operation))
    $task.Wait()
    return $task.Result
}
function Await-Action($action) {
    $actionMethod = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and -not $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' } | Select-Object -First 1
    $task = $actionMethod.Invoke($null, @($action))
    $task.Wait()
}
$projectRoot = Split-Path -Parent $PSScriptRoot
$pdfPath = Join-Path $projectRoot 'report\technical_report.pdf'
$renderDir = Join-Path $projectRoot 'tmp\report_render'
New-Item -ItemType Directory -Path $renderDir -Force | Out-Null
$file = Await-Result ([Windows.Storage.StorageFile]::GetFileFromPathAsync($pdfPath)) ([Windows.Storage.StorageFile])
$pdf = Await-Result ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
Get-ChildItem -LiteralPath $renderDir -Filter 'page-*.png' -File | ForEach-Object { Remove-Item -LiteralPath $_.FullName }
for ($i = 0; $i -lt $pdf.PageCount; $i++) {
    $page = $pdf.GetPage($i)
    $stream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
    $options = New-Object Windows.Data.Pdf.PdfPageRenderOptions
    $options.DestinationWidth = 1275
    Await-Action ($page.RenderToStreamAsync($stream, $options))
    $inputStream = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream)
    $outputStream = [System.IO.File]::Create((Join-Path $renderDir ('page-{0}.png' -f ($i+1))))
    $inputStream.CopyTo($outputStream)
    $outputStream.Dispose(); $inputStream.Dispose(); $stream.Dispose(); $page.Dispose()
}
Write-Output "Rendered $($pdf.PageCount) pages to tmp/report_render"
