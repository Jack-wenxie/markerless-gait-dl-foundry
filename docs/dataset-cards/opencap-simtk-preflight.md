# OpenCap/SimTK Preflight

As of 2026-06-16, the public SimTK OpenCap page lists three release packages:

- `FieldStudy.zip`
- `LabValidation_withoutVideos.zip`
- `LabValidation_withVideos.zip`

Shell HEAD checks against confirmation URLs returned HTML without package
`Content-Length`. Anonymous GET of a confirmation URL returned a login redirect
script. Direct `download.php` endpoints returned 404.

Result: no package downloaded. The next real-data step requires authenticated
access or an alternative official no-auth processed subset. This is an `auth`
boundary under the global user-stop list.
