Set-Location -Path 'C:\Users\Ander\Desktop\FLIGHTHUB'
"# DVISYSTEM-AlXJC" | Out-File -FilePath README.md -Encoding utf8 -Append
git init
git add README.md
git commit -m 'first commit'
git branch -M main
git remote add origin https://github.com/AlexanderJuarez18/DVISYSTEM-AlXJC.git
git push -u origin main
