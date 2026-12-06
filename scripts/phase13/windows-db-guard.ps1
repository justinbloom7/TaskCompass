# SPDX-License-Identifier: GPL-3.0-or-later
param(
   [Parameter(Mandatory=$true)][ValidateSet('identity','protect','protect-initialized-data','acl','owned','listener','sessions','process','process-status','fixture-processes','restart-workers')][string]$Action,
   [string]$Path,
   [int]$Port
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$owner = [Security.Principal.WindowsIdentity]::GetCurrent().User
function Set-PrivateAcl($item) {
   $acl = Get-Acl -LiteralPath $item.FullName
   if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
       $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $owner.Value) { throw 'Unsafe fixture item' }
   $acl.SetAccessRuleProtection($true, $false)
   foreach ($rule in $acl.GetAccessRules($true,$false,[Security.Principal.SecurityIdentifier])) {
      $acl.RemoveAccessRuleSpecific($rule)
   }
   $inherit = if ($item.PSIsContainer) { 'ContainerInherit,ObjectInherit' } else { 'None' }
   $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
      $owner, 'FullControl', $inherit, 'None', 'Allow'))
   Set-Acl -LiteralPath $item.FullName -AclObject $acl
   Assert-PrivateAcl $item
}
function Assert-PrivateAcl($item) {
   $acl = Get-Acl -LiteralPath $item.FullName
   $rules = @($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
   if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
       $acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $owner.Value -or
       !$rules.Count -or @($rules | Where-Object { $_.IdentityReference.Value -ne $owner.Value -or
       $_.AccessControlType -ne 'Allow' }).Count) { throw 'Unexpected fixture ACL' }
}
switch ($Action) {
   identity { $owner.Value }
   protect {
      $item = Get-Item -LiteralPath $Path
      if (!$item.PSIsContainer) { throw 'Unsafe directory' }
      Set-PrivateAcl $item
   }
   'protect-initialized-data' {
      $item = Get-Item -LiteralPath $Path
      if (!$item.PSIsContainer -or $item.FullName -notmatch
          '(?:\\build-ucrt64-stage-f-db\\fixture\\(3313|3314)|\\build-phase14-native-windows\\(?:f|g02|g03(?:\\replacements\\[0-9]+-attempt-[0-9]+)?|g06|g08)\\(?:3414[0-9]|3415[0-4]))\\data$') {
         throw 'Unexpected initialized data path'
      }
      Assert-PrivateAcl $item.Parent
      $pending = [Collections.Generic.Queue[IO.FileSystemInfo]]::new()
      $checked = [Collections.Generic.List[IO.FileSystemInfo]]::new()
      $pending.Enqueue($item)
      while ($pending.Count) {
         $entry = $pending.Dequeue()
         if (($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
             (Get-Acl -LiteralPath $entry.FullName).GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $owner.Value) {
            throw 'Unexpected owner or reparse point in newly initialized data'
         }
         $checked.Add($entry)
         if ($entry.PSIsContainer) {
            foreach ($child in Get-ChildItem -LiteralPath $entry.FullName -Force) { $pending.Enqueue($child) }
         }
      }
      foreach ($entry in $checked) { Set-PrivateAcl $entry }
      'OK'
   }
   acl {
      $item = Get-Item -LiteralPath $Path
      if (!$item.PSIsContainer) { throw 'Unsafe directory' }
      Assert-PrivateAcl $item
      'OK'
   }
   owned {
      $item = Get-Item -LiteralPath $Path
      if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
          (Get-Acl -LiteralPath $Path).GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $owner.Value) {
         throw 'Unexpected fixture directory owner or reparse point'
      }
      'OK'
   }
   fixture-processes {
      $directory = (Get-Item -LiteralPath $Path).FullName.Replace('/', '\')
      $rows = @(Get-CimInstance Win32_Process | Where-Object {
         $_.Name -in 'mysqld.exe','mariadbd.exe','mariadb-install-db.exe','mysql_install_db.exe' -and
         $_.CommandLine -and $_.CommandLine.Replace('/', '\').IndexOf($directory, [StringComparison]::OrdinalIgnoreCase) -ge 0
      } | Select-Object ProcessId)
      ConvertTo-Json -InputObject $rows -Compress
   }
   'restart-workers' {
      $rows = @(Get-CimInstance Win32_Process | Where-Object {
         $_.ProcessId -ne $Port -and $_.Name -in 'python.exe','python3.exe' -and
         $_.CommandLine -match 'windows-db-validation\.py"?\s+23\b'
      } | Select-Object ProcessId)
      ConvertTo-Json -InputObject $rows -Compress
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
   'process-status' {
      $p = Get-CimInstance Win32_Process -Filter "ProcessId = $Port"
      if (!$p) {
         @{exists=$false; processId=$Port} | ConvertTo-Json -Compress
      } else {
         @{exists=$true; processId=$p.ProcessId; name=$p.Name; commandLine=$p.CommandLine} | ConvertTo-Json -Compress
      }
   }
}
