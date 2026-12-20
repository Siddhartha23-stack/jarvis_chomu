param([Parameter(Mandatory=$true)][string]$Executable,
      [Parameter(Mandatory=$true)][string]$CertificateThumbprint,
      [Parameter(Mandatory=$true)][string]$TimestampUrl)
$ErrorActionPreference = "Stop"
$Certificate = Get-Item "Cert:\CurrentUser\My\$CertificateThumbprint"
if (-not $Certificate.HasPrivateKey) { throw "Certificate has no private key" }
$Result = Set-AuthenticodeSignature -LiteralPath $Executable -Certificate $Certificate -TimestampServer $TimestampUrl -HashAlgorithm SHA256
if ($Result.Status -ne "Valid") { throw "Signature verification failed: $($Result.Status)" }
$Result
