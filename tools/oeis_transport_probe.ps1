$u='https://oeis.org/search?q=recurrence&fmt=json'; Resolve-DnsName oeis.org -ErrorAction Continue; Test-NetConnection oeis.org -Port 443; curl.exe -I $u
