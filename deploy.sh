#!/bin/sh
set -eu

git checkout gh-pages
git rebase main
git push --force-with-lease origin gh-pages
git checkout main
