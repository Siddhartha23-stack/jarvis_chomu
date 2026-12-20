param([ValidateSet("ptt", "wake")][string]$Mode = "ptt")
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$recognizer = New-Object System.Speech.Recognition.SpeechRecognitionEngine
try {
    $recognizer.SetInputToDefaultAudioDevice()
    if ($Mode -eq "wake") {
        $grammar = New-Object System.Speech.Recognition.GrammarBuilder
        $grammar.Append("Jarvis")
        $recognizer.LoadGrammar((New-Object System.Speech.Recognition.Grammar($grammar)))
        $wake = $recognizer.Recognize([TimeSpan]::FromSeconds(60))
        if ($null -eq $wake -or $wake.Confidence -lt 0.65) { exit 2 }
        $recognizer.UnloadAllGrammars()
    }
    $recognizer.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
    $result = $recognizer.Recognize([TimeSpan]::FromSeconds(15))
    if ($null -eq $result) { exit 2 }
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
    [Console]::Write($result.Text)
} finally {
    $recognizer.Dispose()
}
