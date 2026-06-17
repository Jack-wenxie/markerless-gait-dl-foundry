param(
  [int]$TimeoutSec = 30
)

$ErrorActionPreference = "Continue"
$urls = @(
  "https://simtk.org/frs/download_confirm.php/file/6688/LabValidation_withoutVideos.zip?group_id=2385",
  "https://simtk.org/frs/download_confirm.php/file/6667/FieldStudy.zip?group_id=2385",
  "https://simtk.org/frs/download_confirm.php/file/6689/LabValidation_withVideos.zip?group_id=2385"
)

foreach ($url in $urls) {
  Write-Output "URL=$url"
  try {
    $response = Invoke-WebRequest -Uri $url -Method Head -UseBasicParsing -MaximumRedirection 5 -TimeoutSec $TimeoutSec
    Write-Output "Status=$($response.StatusCode) Length=$($response.Headers['Content-Length']) Type=$($response.Headers['Content-Type']) Final=$($response.BaseResponse.ResponseUri)"
  } catch {
    Write-Output "ERROR=$($_.Exception.Message)"
    if ($_.Exception.Response) {
      Write-Output "Status=$([int]$_.Exception.Response.StatusCode) Length=$($_.Exception.Response.Headers['Content-Length']) Type=$($_.Exception.Response.Headers['Content-Type'])"
    }
  }
}
