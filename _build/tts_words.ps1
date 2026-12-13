param([string]$ListFile, [string]$OutFile)
# The word timings of each clip, for the read-along highlight.
# ListFile: UTF-8 lines "id<TAB>text" (the same text tts.ps1 voiced). Writes $OutFile, UTF-8 lines
#   id<TAB>startMs,charPos,charLen;startMs,charPos,charLen;...
# It re-synthesises the line with the same voice and rate as tts.ps1 and reads the voice's own word
# boundaries (IncludeWordBoundaryMetadata). gen_vo.py only resamples (no trim), so the times hold for the .ogg.
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t){ $m = $asTask.MakeGenericMethod($t); $task = $m.Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }
$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like '*Kalpana*' } | Select-Object -First 1
if(-not $v){ throw "Kalpana not found" }
$synth.Voice = $v
$synth.Options.SpeakingRate = 1.0
$synth.Options.IncludeWordBoundaryMetadata = $true
$out = New-Object System.Collections.Generic.List[string]
foreach($line in [System.IO.File]::ReadAllLines($ListFile, [System.Text.Encoding]::UTF8)){
  if(-not $line.Trim()){ continue }
  $p = $line.Split("`t", 2); $id = $p[0]; $text = $p[1]
  $stream = Await ($synth.SynthesizeTextToStreamAsync($text)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
  $parts = New-Object System.Collections.Generic.List[string]
  foreach($track in $stream.TimedMetadataTracks){
    if($track.Id -ne "SpeechWord"){ continue }
    foreach($cue in $track.Cues){
      $parts.Add(([int]$cue.StartTime.TotalMilliseconds).ToString() + "," + $cue.StartPositionInInput + "," + $cue.Text.Length)
    }
  }
  $out.Add($id + "`t" + ($parts -join ";"))
  $stream.Dispose()
}
[System.IO.File]::WriteAllLines($OutFile, $out, (New-Object System.Text.UTF8Encoding($false)))
Write-Output ("wrote " + $out.Count)
