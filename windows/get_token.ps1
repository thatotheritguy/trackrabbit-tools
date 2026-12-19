<#
.SYNOPSIS
Log in to Track Rabbit and save a personal API token for pull.py and the
trackrabbit skill. Windows version of ../mac/get_token.sh and
../reports/get_token.py, with no Python needed.

.DESCRIPTION
Prompts for email and password, logs in (session cookie), calls
POST /User/tokens, and saves the new token in Windows Credential Manager
(generic credential, target "trackrabbit"), or with -File to
%USERPROFILE%\.config\trackrabbit\token (UTF-8, no BOM). The token is never
printed. Runs on stock Windows PowerShell 5.1 and on PowerShell 7.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1 -Env dev2 -Name "My laptop"
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1 -File
#>
param(
    [ValidateSet('prod', 'dev2')][string]$Env = 'prod',
    [string]$Name = "Track Rabbit tools ($env:COMPUTERNAME)",
    [switch]$File
)
$ErrorActionPreference = 'Stop'
# Old Windows 10 builds default to TLS 1.0/1.1 in PowerShell 5.1.
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$base = @{ prod = 'https://www.trackrabbit.com/api'; dev2 = 'https://www.dev2.trackrabbit.com/api' }[$Env]
$tokenFile = Join-Path $HOME '.config\trackrabbit\token'
$credTarget = 'trackrabbit'  # pull.KEYCHAIN_SERVICE

function Invoke-TrPost($path, $body, $session) {
    # Send UTF-8 bytes: 5.1 does not reliably encode a string body as UTF-8.
    $bytes = [Text.Encoding]::UTF8.GetBytes(($body | ConvertTo-Json -Compress))
    try {
        Invoke-RestMethod -Method Post -Uri ($base + $path) -WebSession $session `
            -ContentType 'application/json; charset=utf-8' -Headers @{ Accept = 'application/json' } -Body $bytes
    } catch {
        $msg = if ($_.ErrorDetails.Message) { $_.ErrorDetails.Message } else { $_.Exception.Message }
        if ($msg.Length -gt 300) { $msg = $msg.Substring(0, 300) }
        Write-Error "POST $path -> $msg" -ErrorAction Continue
        exit 1
    }
}

$email = (Read-Host 'Track Rabbit email').Trim()
$secure = Read-Host 'Password' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try { $password = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }

$session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
$login = Invoke-TrPost '/User/login' @{ email = $email; password = $password; rememberMe = $false } $session
Remove-Variable password
if ($login.errors -or -not $login.response) {
    Write-Error "Login failed: $(if ($login.errors) { $login.errors -join '; ' } else { 'no response' })" -ErrorAction Continue
    exit 1
}

$gen = Invoke-TrPost '/User/tokens' @{ name = $Name } $session
$token = $gen.response.token
if (-not $token) {
    Write-Error "Token not returned: $($gen.errors -join '; ')" -ErrorAction Continue
    exit 1
}

$prefix = $gen.response.tokenPrefix
if ($File) {
    New-Item -ItemType Directory -Force -Path (Split-Path $tokenFile) | Out-Null
    # No BOM: pull.py reads the file with Python's default encoding and a BOM would corrupt the token.
    [IO.File]::WriteAllText($tokenFile, $token + "`n", (New-Object Text.UTF8Encoding $false))
    Write-Host "Saved token '$Name' (prefix $prefix) to $tokenFile"
    exit 0
}

# CredWrite via P/Invoke (cmdkey would put the token on a command line).
# Blob is UTF-16LE, as pull.read_wincred() expects.
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class TrCred {
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    struct CREDENTIAL {
        public int Flags; public int Type; public string TargetName; public string Comment;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
        public int CredentialBlobSize; public IntPtr CredentialBlob; public int Persist;
        public int AttributeCount; public IntPtr Attributes; public string TargetAlias; public string UserName;
    }
    [DllImport("advapi32.dll", EntryPoint = "CredWriteW", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern bool CredWrite(ref CREDENTIAL c, int flags);
    public static void Write(string target, string user, string secret) {
        byte[] b = System.Text.Encoding.Unicode.GetBytes(secret);
        CREDENTIAL c = new CREDENTIAL();
        c.Type = 1;      // CRED_TYPE_GENERIC
        c.Persist = 2;   // CRED_PERSIST_LOCAL_MACHINE: survives logoff, this PC only
        c.TargetName = target; c.UserName = user; c.Comment = "Track Rabbit API token";
        c.CredentialBlobSize = b.Length;
        c.CredentialBlob = Marshal.AllocHGlobal(b.Length);
        try {
            Marshal.Copy(b, 0, c.CredentialBlob, b.Length);
            if (!CredWrite(ref c, 0)) throw new System.ComponentModel.Win32Exception();
        } finally { Marshal.FreeHGlobal(c.CredentialBlob); }
    }
}
'@
[TrCred]::Write($credTarget, $env:USERNAME, $token)
Write-Host "Saved token '$Name' (prefix $prefix) to Windows Credential Manager (target $credTarget)"
if (Test-Path $tokenFile) {
    Write-Host "Note: $tokenFile also exists and is read first; delete it to use the Credential Manager token."
}
