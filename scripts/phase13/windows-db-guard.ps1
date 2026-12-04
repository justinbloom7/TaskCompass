# SPDX-License-Identifier: GPL-3.0-or-later
param(
   [Parameter(Mandatory=$true)][ValidateSet('identity','protect','acl','listener','sessions','process')][string]$Action,
   [string]$Path,
   [int]$Port
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$owner = [Security.Principal.WindowsIdentity]::GetCurrent().User
switch ($Action) {
   identity { $owner.Value }
   protect {
      $item = Get-Item -LiteralPath $Path
      $acl = Get-Acl -LiteralPath $Path
      if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
          $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $owner.Value) { throw 'Unsafe directory' }
      $acl.SetAccessRuleProtection($true, $false)
      foreach ($rule in $acl.GetAccessRules($true,$false,[Security.Principal.SecurityIdentifier])) {
         $acl.RemoveAccessRuleSpecific($rule)
      }
      $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
         $owner, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow'))
      Set-Acl -LiteralPath $Path -AclObject $acl
   }
   acl {
      $item = Get-Item -LiteralPath $Path
      $acl = Get-Acl -LiteralPath $Path
      if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
          $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $owner.Value) { throw 'Unsafe directory' }
      $rules = @($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
      if (!$rules.Count -or @($rules | Where-Object { $_.IdentityReference.Value -ne $owner.Value -or
          $_.AccessControlType -ne 'Allow' }).Count) { throw 'Unexpected fixture ACL' }
      'OK'
   }
   { $_ -in 'listener','sessions' } {
      $state = if ($Action -eq 'listener') { 'Listen' } else { 'Established' }
      $rows = @(Get-NetTCPConnection | Where-Object { $_.State -eq $state -and $_.LocalPort -eq $Port } |
         Select-Object LocalAddress,OwningProcess)
      ConvertTo-Json -InputObject $rows -Compress
   }
   process {
      $p = Get-CimInstance Win32_Process -Filter "ProcessId = $Port"
      if (!$p) { throw 'Missing fixture process' }
      $sid = Invoke-CimMethod -InputObject $p -MethodName GetOwnerSid
      if ($sid.ReturnValue -ne 0) { throw 'Cannot determine fixture process owner' }
      @{image=$p.ExecutablePath; commandLine=$p.CommandLine; owner=$sid.Sid} | ConvertTo-Json -Compress
   }
}
