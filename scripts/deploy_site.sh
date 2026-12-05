#!/bin/sh
# Publish web/ to the gh-pages branch (GitHub Pages serves that branch). Run from the project root.
set -e
git subtree split --prefix web -b gh-pages-tmp
git push -f origin gh-pages-tmp:gh-pages
git branch -D gh-pages-tmp
