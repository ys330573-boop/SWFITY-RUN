param([string]$ListFile, [string]$OutDir)
# ListFile: UTF-8 lines "id<TAB>text". Writes $OutDir\id.wav with Microsoft Kalpana (hi-IN, OneCore).
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.DataReader,Windows.Storage.Streams,ContentType=WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t){ $m = $asTask.MakeGenericMethod($t); $task = $m.Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }
$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like '*Kalpana*' } | Select-Object -First 1
if(-not $v){ throw "Kalpana not found" }
$synth.Voice = $v
$synth.Options.SpeakingRate = 1.0
foreach($line in [System.IO.File]::ReadAllLines($ListFile, [System.Text.Encoding]::UTF8)){
  if(-not $line.Trim()){ continue }
  $p = $line.Split("`t", 2); $id = $p[0]; $text = $p[1]
  $stream = Await ($synth.SynthesizeTextToStreamAsync($text)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
  $size = [uint32]$stream.Size
  $reader = New-Object Windows.Storage.Streams.DataReader($stream.GetInputStreamAt(0))
  $null = Await ($reader.LoadAsync($size)) ([uint32])
  $bytes = New-Object byte[] $size
  $reader.ReadBytes($bytes)
  [System.IO.File]::WriteAllBytes((Join-Path $OutDir ($id + ".wav")), $bytes)
  Write-Output ("ok " + $id + " " + $size)
}
