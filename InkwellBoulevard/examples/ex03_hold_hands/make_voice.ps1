# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
# Example 3's voice-over, made on YOUR PC with Windows' built-in speech (System.Speech): no key, no download, no audio
# shipped in the kit. Writes sample.wav next to this script: raw and unmastered on purpose (about -20 LUFS, peaks near
# 0 dBTP), so the example also proves that the master step brings any voice-over to -14 LUFS / <= -1 dBTP.
#   powershell -ExecutionPolicy Bypass -File examples\ex03_hold_hands\make_voice.ps1
# code\tools\pipeline.py runs it by itself when sample.wav is missing.
$ErrorActionPreference = "Stop"
$Text = "You can hold hands. You can text and call each other when you're apart. But be careful."
$Out = Join-Path $PSScriptRoot "sample.wav"
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$names = $s.GetInstalledVoices() | Where-Object { $_.Enabled } | ForEach-Object { $_.VoiceInfo.Name }
$voice = @("Microsoft David Desktop", "Microsoft Zira Desktop") | Where-Object { $names -contains $_ } | Select-Object -First 1
if (-not $voice) { $voice = $names | Select-Object -First 1 }
if (-not $voice) { throw "No Windows speech voice is installed (Settings > Time & language > Speech > Add voices)." }
if ($voice -ne "Microsoft David Desktop") {
    Write-Warning "Microsoft David is not installed; using '$voice'. The words will fall on other frames than plan.json expects, so the 'cuts on words' QA check may fail: re-plan the cuts from words.json (see README.md)."
}
$s.SelectVoice($voice)
$s.Rate = 3                                      # plan.json's cut (frame 43, on the second "You") and accent (120) come from this voice at rate 3
$s.SetOutputToWaveFile($Out)
$s.Speak($Text)
$s.Dispose()
Write-Host "sample.wav written with $voice (rate 3): $Out"
