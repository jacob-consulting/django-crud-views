export CV_BREADCRUMB_MAIN_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_START_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_STAGE1_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_STAGE2_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_STAGE3A_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_STAGE3B_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_STAGE3C_SHA=e95459fbb9e41d83b74bce94eb0381dad2a48d5c
export CV_BREADCRUMB_FIX418_SHA=d4ba485f1f22130647170b1b782b108384a0a08d
bash -eu -o pipefail -c '
git cat-file -e main:src/crud_views/lib/link_access.py
for name in CV_BREADCRUMB_MAIN_SHA CV_BREADCRUMB_START_SHA CV_BREADCRUMB_STAGE1_SHA CV_BREADCRUMB_STAGE2_SHA CV_BREADCRUMB_STAGE3A_SHA CV_BREADCRUMB_STAGE3B_SHA CV_BREADCRUMB_STAGE3C_SHA CV_BREADCRUMB_FIX418_SHA; do
  sha=${!name:?Missing recorded integration or execution-start SHA}
  [[ "$sha" =~ ^[0-9a-f]{40}$ ]]
  test "$(git rev-parse --verify "$sha^{commit}")" = "$sha"
done
git merge-base --is-ancestor "$CV_BREADCRUMB_MAIN_SHA" main
for path in src/crud_views/lib/link_access.py src/crud_views_guardian/lib/permissions.py tests/test1/test_public_link_access.py; do
  git cat-file -e "$CV_BREADCRUMB_MAIN_SHA:$path"
done
for name in CV_BREADCRUMB_STAGE1_SHA CV_BREADCRUMB_STAGE2_SHA CV_BREADCRUMB_STAGE3A_SHA CV_BREADCRUMB_STAGE3B_SHA CV_BREADCRUMB_STAGE3C_SHA CV_BREADCRUMB_FIX418_SHA; do
  git merge-base --is-ancestor "${!name}" "$CV_BREADCRUMB_MAIN_SHA"
done
test "$CV_BREADCRUMB_START_SHA" = "$CV_BREADCRUMB_MAIN_SHA"
git merge-base --is-ancestor "$CV_BREADCRUMB_START_SHA" HEAD
'
